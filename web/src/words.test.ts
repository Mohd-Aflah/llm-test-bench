import { expect, test } from 'vitest';
import type { Comparison, Run } from './types';
import { cost, luck, modelName, ranked, verdict } from './words';

const run = (name: string, passed: number, price: number | null = 0, model = 'local:Qwen/Qwen2.5-0.5B') =>
  ({ name, model, prompt: 'short', summary: { passed, cost: price } }) as unknown as Run;
const change = (fixed: number, broken: number, result: Comparison['verdict']) =>
  ({
    fixed: Array(fixed).fill('x'),
    broken: Array(broken).fill('x'),
    chance_of_luck: 1,
    verdict: result,
  }) as Comparison;

test('names and costs are readable', () => {
  expect(modelName(run('a', 1))).toBe('Qwen2.5-0.5B');
  expect(cost(run('a', 1))).toBe('Free, runs locally');
  expect(cost(run('a', 1, null))).toBe('Unknown');
  expect(cost(run('a', 1, 0.01234, 'claude:claude-opus-5-6'))).toBe('$0.0123');
});

test('a small gap is never called a win', () => {
  expect(verdict(change(3, 1, 'no clear difference'), run('a', 1), run('b', 3))).toMatch(/^No clear difference/);
  expect(verdict(change(12, 1, 'better'), run('a', 1), run('b', 12))).toContain('is better than');
});

test('runs are ordered by how many they got right', () => {
  expect(ranked([run('a', 3), run('b', 9), run('c', 5)]).map((r) => r.name)).toEqual(['b', 'c', 'a']);
});

test('a clear change names both runs and both counts', () => {
  const said = verdict(change(1, 12, 'worse'), run('a', 12), run('b', 1, 0, 'claude:claude-opus-5-6'));
  expect(said).toBe(
    'claude-opus-5-6, short prompt is worse than Qwen2.5-0.5B, short prompt. ' +
      'It got 1 more right and 12 more wrong. Luck alone would rarely do that.',
  );
});

test('runs with the same number right keep a fixed order, by name', () => {
  expect(ranked([run('c', 5), run('a', 5), run('b', 9)]).map((r) => r.name)).toEqual(['b', 'a', 'c']);
});

test('a chance of luck is never rounded down to nothing', () => {
  expect(luck(1)).toBe('100%');
  expect(luck(0.7905)).toBe('79%');
  expect(luck(0.0127)).toBe('1.3%');
  expect(luck(0.0009765625)).toBe('0.098%');
  expect(luck(0.000003)).toBe('below 0.01%');
});
