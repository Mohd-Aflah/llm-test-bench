import { useState } from 'react';
import type { Report, Run } from './types';
import { runName, verdict } from './words';

export function Compare({ report, runs }: { report: Report; runs: Run[] }) {
  const [before, setBefore] = useState(runs[runs.length - 1].name);
  const [after, setAfter] = useState(runs[0].name);
  const change = report.comparisons[`${before}|${after}`];
  const find = (name: string) => runs.find((r) => r.name === name)!;

  const pick = (label: string, value: string, set: (name: string) => void) => (
    <label>
      {label}
      <select value={value} onChange={(event) => set(event.target.value)}>
        {runs.map((run) => (
          <option key={run.name} value={run.name}>
            {runName(run)}
          </option>
        ))}
      </select>
    </label>
  );

  return (
    <section>
      <h2>Is the difference real?</h2>
      <div className="picks">
        {pick('Compare', before, setBefore)}
        {pick('with', after, setAfter)}
      </div>
      {change ? (
        <>
          <p className="verdict">{verdict(change, find(before), find(after))}</p>
          <dl>
            <dt>Now right</dt>
            <dd>{change.fixed.join(', ') || 'None'}</dd>
            <dt>Now wrong</dt>
            <dd>{change.broken.join(', ') || 'None'}</dd>
          </dl>
        </>
      ) : (
        <p className="verdict">
          {before === after
            ? 'Choose two different runs.'
            : 'These runs used different tasks, so they cannot be compared.'}
        </p>
      )}
    </section>
  );
}
