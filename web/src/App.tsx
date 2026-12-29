import { useEffect, useState } from 'react';
import { Compare } from './Compare';
import { Sheet, type Mark } from './Sheet';
import type { Report } from './types';
import { cost, percent, ranked, runName } from './words';

/** The local server answers first. A published copy has no server and uses the exported file. */
async function getReport(): Promise<Report> {
  for (const url of ['./api/report', './report.json']) {
    const response = await fetch(url).catch(() => null);
    if (response?.ok && response.headers.get('content-type')?.includes('json')) return response.json();
  }
  throw new Error('No results found. Run "bench run suites/office-tasks.yaml --model local:NAME" first.');
}

export function App() {
  const [report, setReport] = useState<Report>();
  const [problem, setProblem] = useState('');
  const [mark, setMark] = useState<Mark>();

  useEffect(() => {
    getReport().then(setReport, (error: Error) => setProblem(error.message));
  }, []);

  if (problem) return <p className="notice">{problem}</p>;
  if (!report) return <p className="notice">Loading results</p>;
  if (!report.runs.length) return <p className="notice">No runs yet. Run a suite, then reload this page.</p>;

  const runs = ranked(report.runs);
  const best = runs[0];
  const answer = mark?.answer ?? best.results.find((r) => !r.passed) ?? best.results[0];
  const run = mark?.run ?? best;

  return (
    <>
      <header>
        <h1>LLM Test Bench</h1>
        <p>
          The same {best.summary.total} office tasks, given to each model and prompt, then marked by fixed rules. A
          filled bubble is a pass.
        </p>
      </header>
      <main>
        <Sheet runs={runs} chosen={{ run, answer }} choose={setMark} />

        <section className="answer" aria-live="polite">
          <h2>{runName(run)}</h2>
          <div className="exchange">
            <div>
              <h3>Task</h3>
              <pre>{answer.input}</pre>
            </div>
            <div>
              <h3>Reply</h3>
              <pre>{answer.reply || 'No reply'}</pre>
            </div>
          </div>
          <p className={answer.passed ? 'pass' : 'fail'}>
            {answer.passed ? 'Passed' : `Failed: ${answer.problems.join('; ')}`}
          </p>
        </section>

        <Compare report={report} runs={runs} />

        <section>
          <h2>Quality, speed and cost</h2>
          <div className="scroll">
            <table>
              <thead>
                <tr>
                  <th>Model and prompt</th>
                  <th>Passed</th>
                  <th>Likely range</th>
                  <th>Typical time</th>
                  <th>Slow time</th>
                  <th>Cost of the test</th>
                </tr>
              </thead>
              <tbody>
                {runs.map((r) => (
                  <tr key={r.name}>
                    <th scope="row">{runName(r)}</th>
                    <td>
                      {r.summary.passed} of {r.summary.total}
                    </td>
                    <td>
                      {percent(r.summary.range[0])} to {percent(r.summary.range[1])}
                    </td>
                    <td>{r.summary.seconds_middle.toFixed(1)} s</td>
                    <td>{r.summary.seconds_slow.toFixed(1)} s</td>
                    <td>{cost(r)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="note">
            The likely range is where the pass rate would usually fall on similar tasks. Slow time means 95% of replies
            were faster. Times depend on the computer.
          </p>
        </section>
      </main>
      <footer>
        © 2026 Mohammed Aflah. <a href="mailto:support@aflah.xyz">support@aflah.xyz</a>{' '}
        <a href="https://github.com/Mohd-Aflah/llm-test-bench">Code and method</a>
      </footer>
    </>
  );
}
