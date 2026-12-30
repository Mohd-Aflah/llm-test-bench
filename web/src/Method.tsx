import type { Run } from './types';
import { runName } from './words';

const day = (iso: string) =>
  new Date(iso).toLocaleString('en-GB', { dateStyle: 'long', timeStyle: 'short', timeZone: 'UTC' });

export function Method({ runs }: { runs: Run[] }) {
  const prompts = [...new Map(runs.map((run) => [`${run.prompt} ${run.prompt_text}`, run])).values()];
  return (
    <div className="stack">
      <section className="panel stack" aria-labelledby="steps-title">
        <h2 id="steps-title">How it works</h2>
        <ol className="steps">
          <li>A suite is a file with prompts, tasks and the rules each reply must meet.</li>
          <li>Every model gets every task. Local models always pick the likeliest word, so a run can be repeated.</li>
          <li>
            Each reply is checked by rules such as exact text, the final number, JSON fields or a word limit. It passes
            only when it meets every rule.
          </li>
          <li>
            Two runs are compared on the tasks where they differ, with McNemar&rsquo;s exact test. Below a 5% chance of
            luck, the change is called better or worse. Otherwise there is no clear difference.
          </li>
        </ol>
        <p>
          Read more about <a href="./documentation/suite/">the marking rules</a>,{' '}
          <a href="./documentation/comparing/">the paired test</a> and <a href="./documentation/limits/">the limits</a>.
        </p>
      </section>

      <section className="panel stack" aria-labelledby="prompts-title">
        <h2 id="prompts-title">Prompts tested</h2>
        {prompts.map((run) => (
          <div key={run.name}>
            <h3>{run.prompt}</h3>
            <pre>{run.prompt_text.trim()}</pre>
          </div>
        ))}
      </section>

      <section className="panel stack" aria-labelledby="runs-title">
        <h2 id="runs-title">Runs shown here</h2>
        <p>Runs can be compared only when their fingerprint is the same, which means the same tasks and rules.</p>
        <div className="scroll">
          <table className="kinds">
            <thead>
              <tr>
                <th scope="col">Run</th>
                <th scope="col">Suite</th>
                <th scope="col">Finished, UTC</th>
                <th scope="col">Fingerprint</th>
                <th scope="col">Calls that failed</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => (
                <tr key={run.name}>
                  <th scope="row">{runName(run)}</th>
                  <td>{run.suite}</td>
                  <td>{day(run.when)}</td>
                  <td>
                    <code>{run.fingerprint}</code>
                  </td>
                  <td>{run.summary.errors}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
