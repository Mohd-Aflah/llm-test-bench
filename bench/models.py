"""Where replies come from. Copyright (c) 2026 Mohammed Aflah. MIT Licence.

A model name is written as kind:name, such as local:Qwen/Qwen2.5-0.5B-Instruct or claude:claude-opus-5-6.
"""

import time
from dataclasses import dataclass
from typing import Protocol

# US dollars for a million tokens, read and written. Check current prices before relying on these.
PRICES = {
    "claude-opus-5-6": (4.00, 20.00),
    "claude-sonnet-5-6": (2.00, 10.00),
    "claude-haiku-5-5": (0.10, 0.50),
}


@dataclass(frozen=True)
class Reply:
    text: str
    seconds: float
    tokens_in: int
    tokens_out: int
    cost: float | None = 0.0  # None when the price is unknown


class Model(Protocol):
    def ask(self, prompt: str, text: str, max_tokens: int) -> Reply: ...


class LocalModel:
    """An open model from Hugging Face, run on this computer. Always picks the likeliest word, so runs repeat."""

    def __init__(self, name: str):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        self.torch = torch
        self.words = AutoTokenizer.from_pretrained(name)
        self.model = AutoModelForCausalLM.from_pretrained(name, dtype=torch.float32).eval()

    def ask(self, prompt: str, text: str, max_tokens: int) -> Reply:
        chat = [{"role": "system", "content": prompt}, {"role": "user", "content": text}]
        inputs = self.words.apply_chat_template(
            chat, add_generation_prompt=True, return_tensors="pt", return_dict=True
        )
        size = inputs["input_ids"].shape[1]
        started = time.perf_counter()
        with self.torch.inference_mode():
            output = self.model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                do_sample=False,
                temperature=None,
                top_p=None,
                top_k=None,
                repetition_penalty=1.0,
                pad_token_id=self.words.eos_token_id,
            )[0, size:]
        seconds = time.perf_counter() - started
        return Reply(self.words.decode(output, skip_special_tokens=True).strip(), seconds, size, len(output))


class ClaudeModel:
    """A Claude model through the official SDK. Costs money."""

    def __init__(self, name: str, client=None):
        if client is None:
            import anthropic

            client = anthropic.Anthropic()
        self.name = name
        self.client = client

    def ask(self, prompt: str, text: str, max_tokens: int) -> Reply:
        started = time.perf_counter()
        # Thinking counts towards the limit, so leave room for it.
        message = self.client.messages.create(
            model=self.name,
            max_tokens=max_tokens + 4000,
            system=prompt,
            messages=[{"role": "user", "content": text}],
            output_config={"effort": "low"},
        )
        seconds = time.perf_counter() - started
        said = "".join(block.text for block in message.content if block.type == "text")
        if message.stop_reason == "refusal":
            said = "[declined to answer]"
        used = message.usage
        price = PRICES.get(self.name)
        cost = price and (used.input_tokens * price[0] + used.output_tokens * price[1]) / 1e6
        return Reply(said.strip(), seconds, used.input_tokens, used.output_tokens, cost)


def open_model(name: str) -> Model:
    kind, _, rest = name.partition(":")
    kinds = {"local": LocalModel, "claude": ClaudeModel}
    if kind not in kinds or not rest:
        raise ValueError(f"Write the model as local:NAME or claude:NAME, not {name}")
    return kinds[kind](rest)
