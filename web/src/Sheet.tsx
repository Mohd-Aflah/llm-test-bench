import type { Answer, Run } from './types';
import { modelName, runName } from './words';

export interface Mark {
  run: Run;
  answer: Answer;
}
interface Props {
  runs: Run[];
  chosen: Mark;
  choose: (mark: Mark) => void;
}

/** The answer sheet: one row for each run, one bubble for each task. */
export function Sheet({ runs, chosen, choose }: Props) {
  const groups = Object.keys(runs[0].summary.groups);
  return (
    <section className="sheet" aria-label="Answer sheet">
      {groups.map((group) => (
        <div className="block" key={group}>
          <h2>{group}</h2>
          {runs.map((run) => (
            <div className="row" key={run.name}>
              <span className="who">
                {modelName(run)} <em>{run.prompt}</em>
              </span>
              <span className="bubbles">
                {run.results
                  .filter((answer) => answer.group === group)
                  .map((answer) => (
                    <button
                      key={answer.id}
                      type="button"
                      className={answer.passed ? 'filled' : 'empty'}
                      aria-pressed={chosen.run.name === run.name && chosen.answer.id === answer.id}
                      aria-label={`${runName(run)}, ${answer.id}: ${answer.passed ? 'passed' : 'failed'}`}
                      title={answer.id}
                      onClick={() => choose({ run, answer })}
                    />
                  ))}
              </span>
              <span className="score">{run.summary.groups[group].join('/')}</span>
            </div>
          ))}
        </div>
      ))}
    </section>
  );
}
