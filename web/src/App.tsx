// LLM Test Bench. Copyright (c) 2026 Mohammed Aflah. MIT Licence.
import { type ReactNode, useEffect, useState } from 'react';
import { Cases, type Choice } from './Cases';
import { Compare } from './Compare';
import { Head } from './Head';
import { Method } from './Method';
import { Results } from './Results';
import type { Report, Run } from './types';
import { ranked } from './words';

/** A published copy has no server, so it reads the file that was exported when it was built. */
const source = import.meta.env.VITE_PUBLISHED ? './report.json' : './api/report';

async function getReport(): Promise<Report> {
  const response = await fetch(source);
  if (!response.ok)
    throw new Error('The results could not be loaded. Start the server with "bench serve", then reload.');
  return response.json();
}

export function App() {
  const [report, setReport] = useState<Report>();
  const [problem, setProblem] = useState('');
  const [choice, setChoice] = useState<Choice>();

  useEffect(() => {
    getReport().then(setReport, (error: Error) => setProblem(error.message));
  }, []);

  const runs = ranked(report?.runs ?? []);
  const whenReady = (content: (report: Report, runs: Run[]) => ReactNode) => {
    if (report && runs.length) return content(report, runs);
    return (
      <p className={problem ? 'note bad' : 'note'} role="status">
        {problem || (report ? 'No runs yet. Run a suite, then reload this page.' : 'Loading the results')}
      </p>
    );
  };

  const open = (next: Choice) => {
    setChoice(next);
    location.hash = 'cases';
  };

  return (
    <>
      <section data-view="results">
        <Head title="Results">
          Each model and prompt gets the same office tasks. Fixed rules mark every reply, so the same reply always gets
          the same mark.
        </Head>
        {whenReady((report, runs) => (
          <Results runs={runs} />
        ))}
      </section>
      <section data-view="cases">
        <Head title="Cases">
          Every task, every reply and the reason for each failure. Choose a mark in the table to read the reply behind
          it.
        </Head>
        {whenReady((report, runs) => (
          <Cases runs={runs} choice={choice} choose={setChoice} />
        ))}
      </section>
      <section data-view="compare">
        <Head title="Compare runs">
          Two runs are compared on the tasks where they differ. The test then says whether the difference is real or
          could easily be luck.
        </Head>
        {whenReady((report, runs) => (
          <Compare report={report} runs={runs} open={open} />
        ))}
      </section>
      <section data-view="method">
        <Head title="Method">How a run is made, how a reply is marked, and which prompts were tested.</Head>
        {whenReady((report, runs) => (
          <Method runs={runs} />
        ))}
      </section>
    </>
  );
}
