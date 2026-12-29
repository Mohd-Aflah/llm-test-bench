export interface Answer {
  id: string;
  group: string;
  input: string;
  reply: string;
  passed: boolean;
  problems: string[];
  error: boolean;
  seconds: number;
  tokens_out: number;
}
export interface Run {
  name: string;
  suite: string;
  fingerprint: string;
  model: string;
  prompt: string;
  prompt_text: string;
  when: string;
  results: Answer[];
  summary: {
    passed: number;
    total: number;
    range: [number, number];
    errors: number;
    groups: Record<string, [number, number]>;
    seconds_middle: number;
    seconds_slow: number;
    cost: number | null;
  };
}
export interface Comparison {
  fixed: string[];
  broken: string[];
  chance_of_luck: number;
  verdict: 'better' | 'worse' | 'no clear difference';
}
export interface Report {
  runs: Run[];
  comparisons: Record<string, Comparison>;
}
