import { useRef, useState } from 'react';
import type { Answer, Run } from './types';
import { modelName, runName } from './words';

/** One reply: the name of its run and the task it answers. */
export interface Choice {
  run: string;
  task: string;
}

interface Props {
  runs: Run[];
  choice?: Choice;
  choose: (choice: Choice) => void;
}

const ALL = 'All tasks';
const DIFFER = 'Tasks where the runs differ';
const NOBODY = 'Tasks that no run passed';

const find = (run: Run, task: string) => run.results.find((answer) => answer.id === task);

export function Cases({ runs, choice, choose }: Props) {
  const [group, setGroup] = useState('');
  const [which, setWhich] = useState(ALL);
  const reply = useRef<HTMLDivElement>(null);

  const tasks = [...new Map(runs.flatMap((run) => run.results.map((answer) => [answer.id, answer]))).values()];
  const groups = [...new Set(tasks.map((task) => task.group))];
  const shown = tasks.filter((task) => {
    const marks = runs.map((run) => find(run, task.id)?.passed).filter((mark) => mark !== undefined);
    if (group && task.group !== group) return false;
    if (which === DIFFER) return new Set(marks).size > 1;
    return which === ALL || !marks.includes(true);
  });

  const run = runs.find((one) => one.name === choice?.run) ?? runs[0];
  const answer = (choice && find(run, choice.task)) ?? run.results.find((result) => !result.passed) ?? run.results[0];

  /** On a narrow screen the reply stands above the table, so it is brought into view. */
  const read = (next: Choice) => {
    choose(next);
    if (matchMedia('(max-width: 75rem)').matches) reply.current?.scrollIntoView();
  };

  return (
    <div className="desk">
      <section className="panel stack" aria-labelledby="marks-title">
        <h2 id="marks-title">Marks</h2>
        <div className="filters">
          <label>
            Kind of task
            <select value={group} onChange={(event) => setGroup(event.target.value)}>
              <option value="">All kinds</option>
              {groups.map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </label>
          <label>
            Show
            <select value={which} onChange={(event) => setWhich(event.target.value)}>
              {[ALL, DIFFER, NOBODY].map((name) => (
                <option key={name}>{name}</option>
              ))}
            </select>
          </label>
        </div>
        <ul className="legend small">
          <li>
            <Mark passed /> Passed
          </li>
          <li>
            <Mark passed={false} /> Failed
          </li>
          <li className="quiet">
            {shown.length} of {tasks.length} tasks
          </li>
        </ul>
        <div className="scroll">
          <table className="marks">
            <thead>
              <tr>
                <th scope="col">Task</th>
                {runs.map((one) => (
                  <th scope="col" key={one.name}>
                    {modelName(one).replace(/-Instruct$/, '')}
                    <span className="prompt">{one.prompt}</span>
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {shown.map((task) => (
                <tr key={task.id}>
                  <th scope="row">
                    {task.id}
                    <span className="quiet small prompt">{task.group}</span>
                  </th>
                  {runs.map((one) => {
                    const mark = find(one, task.id);
                    return (
                      <td key={one.name}>
                        {mark ? (
                          <button
                            type="button"
                            className={mark.passed ? 'mark pass' : 'mark fail'}
                            aria-pressed={one === run && task.id === answer.id}
                            aria-label={`${runName(one)}, ${task.id}: ${mark.passed ? 'passed' : 'failed'}`}
                            onClick={() => read({ run: one.name, task: task.id })}
                          >
                            <Mark passed={mark.passed} />
                          </button>
                        ) : (
                          'Not run'
                        )}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
      <div className="reply" ref={reply}>
        <Reply run={run} answer={answer} />
      </div>
    </div>
  );
}

function Reply({ run, answer }: { run: Run; answer: Answer }) {
  return (
    <section className="panel stack" aria-live="polite" aria-labelledby="reply-title">
      <div>
        <h2 id="reply-title">{answer.id}</h2>
        <p className="quiet small">{runName(run)}</p>
      </div>
      <p className={answer.passed ? 'note good' : 'note bad'}>
        <strong>{answer.passed ? 'Passed' : 'Failed'}</strong>
        {!answer.passed && `: ${answer.problems.join('; ')}`}
      </p>
      <div>
        <h3>Task</h3>
        <pre>{answer.input}</pre>
      </div>
      <div>
        <h3>Reply</h3>
        <pre>{answer.reply || 'No reply'}</pre>
      </div>
      <p className="quiet small">
        {answer.seconds.toFixed(1)} s, {answer.tokens_out} tokens written
      </p>
    </section>
  );
}

const Mark = ({ passed }: { passed: boolean }) => (
  <svg viewBox="0 0 16 16" width="16" height="16" className={passed ? 'icon pass' : 'icon fail'} aria-hidden="true">
    <path d={passed ? 'm3 8.5 3.500 3.500L13 4.500' : 'm4 4 8 8M12 4l-8 8'} />
  </svg>
);
