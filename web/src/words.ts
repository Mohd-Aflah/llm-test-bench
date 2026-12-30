import type { Comparison, Run } from './types';

export const modelName = (run: Run) => run.model.replace(/^\w+:/, '').replace(/^.*\//, '');
export const runName = (run: Run) => `${modelName(run)}, ${run.prompt} prompt`;
export const percent = (share: number) => `${Math.round(share * 100)}%`;

export function cost(run: Run): string {
  if (run.summary.cost === null) return 'Unknown';
  if (run.model.startsWith('local:')) return 'Free, runs locally';
  return `$${run.summary.cost.toFixed(4)}`;
}

/** One sentence a person can act on, and never stronger than the evidence. */
export function verdict(change: Comparison, before: Run, after: Run): string {
  const count = `It got ${change.fixed.length} more right and ${change.broken.length} more wrong.`;
  if (change.verdict === 'no clear difference')
    return `No clear difference. ${count} A gap this size often comes from luck.`;
  return `${runName(after)} is ${change.verdict} than ${runName(before)}. ${count} Luck alone would rarely do that.`;
}

/** Best pass rate first. */
export const ranked = (runs: Run[]) =>
  [...runs].sort((a, b) => b.summary.passed - a.summary.passed || a.name.localeCompare(b.name));

/** Two digits are enough, and a very small chance is never written as 0. */
export const luck = (chance: number) => (chance < 0.0001 ? 'below 0.01%' : `${Number((chance * 100).toPrecision(2))}%`);
