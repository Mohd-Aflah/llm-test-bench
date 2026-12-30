import { useState } from 'react';
import type { Choice } from './Cases';
import { Name } from './Results';
import type { Comparison, Report, Run } from './types';
import { luck, runName, verdict } from './words';

interface Props {
  report: Report;
  runs: Run[];
  open: (choice: Choice) => void;
}

const TONE = { better: 'good', worse: 'bad', 'no clear difference': '' } as const;

export function Compare({ report, runs, open }: Props) {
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
    <div className="stack">
      <section className="panel stack" aria-labelledby="pair-title">
        <h2 id="pair-title">Two runs</h2>
        <div className="filters">
          {pick('Compare', before, setBefore)}
          {pick('With', after, setAfter)}
        </div>
        {change ? (
          <>
            <p className={`note ${TONE[change.verdict]}`} role="status">
              {verdict(change, find(before), find(after))}
            </p>
            <dl className="facts">
              <div>
                <dt>Now right</dt>
                <dd>
                  {change.fixed.length} <small>tasks</small>
                </dd>
              </div>
              <div>
                <dt>Now wrong</dt>
                <dd>
                  {change.broken.length} <small>tasks</small>
                </dd>
              </div>
              <div>
                <dt>Chance that luck alone does this</dt>
                <dd>{luck(change.chance_of_luck)}</dd>
              </div>
            </dl>
            <div className="cols">
              <Tasks title="Now right" tasks={change.fixed} open={(task) => open({ run: after, task })} />
              <Tasks title="Now wrong" tasks={change.broken} open={(task) => open({ run: after, task })} />
            </div>
          </>
        ) : (
          <p className="note" role="status">
            {before === after
              ? 'Choose two different runs.'
              : 'These runs used different tasks, so they cannot be compared.'}
          </p>
        )}
      </section>
      <Pairs report={report} runs={runs} />
    </div>
  );
}

function Tasks({ title, tasks, open }: { title: string; tasks: string[]; open: (task: string) => void }) {
  return (
    <div>
      <h3>{title}</h3>
      {tasks.length === 0 ? (
        <p className="quiet">None</p>
      ) : (
        <ul className="tasks">
          {tasks.map((task) => (
            <li key={task}>
              <button type="button" className="plain" onClick={() => open(task)}>
                {task}
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function Pairs({ report, runs }: { report: Report; runs: Run[] }) {
  return (
    <section className="panel stack" aria-labelledby="pairs-title">
      <h2 id="pairs-title">Every pair</h2>
      <p>
        Read a row from left to right: is this run better or worse than the one in the column? Below it stand the tasks
        that only this run passed and those that only the other one passed. Comparing many pairs raises the chance that
        one looks better by luck.
      </p>
      <div className="scroll" tabIndex={0} role="region" aria-label="Every pair of runs">
        <table className="pairs">
          <thead>
            <tr>
              <th scope="col">Run</th>
              {runs.map((run) => (
                <Name key={run.name} run={run} />
              ))}
            </tr>
          </thead>
          <tbody>
            {runs.map((row) => (
              <tr key={row.name}>
                <Name run={row} />
                {runs.map((column) => (
                  <td key={column.name}>
                    <Pair change={report.comparisons[`${column.name}|${row.name}`]} same={row === column} />
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

const WORD = { better: 'Better', worse: 'Worse', 'no clear difference': 'Not clear' } as const;

function Pair({ change, same }: { change?: Comparison; same: boolean }) {
  if (!change) return <span className="quiet">{same ? 'Same run' : 'Other tasks'}</span>;
  return (
    <>
      <span className={change.verdict === 'no clear difference' ? 'quiet' : `status ${TONE[change.verdict]}`}>
        {WORD[change.verdict]}
      </span>
      <span className="quiet small prompt">
        {change.fixed.length} and {change.broken.length}
      </span>
    </>
  );
}
