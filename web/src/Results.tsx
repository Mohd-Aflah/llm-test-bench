import type { Run } from './types';
import { cost, modelName, percent, runName } from './words';

export function Results({ runs }: { runs: Run[] }) {
  const groups = [...new Set(runs.flatMap((run) => Object.keys(run.summary.groups)))];
  return (
    <div className="stack">
      <section className="panel stack" aria-labelledby="quality-title">
        <h2 id="quality-title">Quality, speed and cost</h2>
        <div className="scroll" tabIndex={0} role="region" aria-label="Quality, speed and cost">
          <table className="quality">
            <thead>
              <tr>
                <th scope="col">Model and prompt</th>
                <th scope="col">Passed</th>
                <th scope="col">Likely range</th>
                <th scope="col">
                  <span className="scale">
                    <span>0%</span>
                    <span>100%</span>
                  </span>
                </th>
                <th scope="col">Typical time</th>
                <th scope="col">Slow time</th>
                <th scope="col">Cost of the test</th>
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => {
                const { passed, total, range, seconds_middle, seconds_slow } = run.summary;
                const [low, high] = range;
                return (
                  <tr key={run.name}>
                    <Name run={run} />
                    <td>
                      {passed} of {total}
                    </td>
                    <td>
                      {percent(low)} to {percent(high)}
                    </td>
                    <td>
                      <span className="gauge" aria-hidden="true">
                        <i style={{ left: `${low * 100}%`, width: `${(high - low) * 100}%` }} />
                        <b style={{ left: `${(passed / total) * 100}%` }} />
                      </span>
                    </td>
                    <td>{seconds_middle.toFixed(1)} s</td>
                    <td>{seconds_slow.toFixed(1)} s</td>
                    <td>{cost(run)}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
        <p className="quiet small">
          The dot is the pass rate and the bar its likely range (95%), which is where the rate would usually fall on
          similar tasks. Slow time means 95% of replies were faster. Times depend on the computer.
        </p>
      </section>

      <section className="panel stack" aria-labelledby="groups-title">
        <h2 id="groups-title">Tasks passed by kind</h2>
        <div className="scroll" tabIndex={0} role="region" aria-label="Tasks passed by kind">
          <table className="kinds">
            <thead>
              <tr>
                <th scope="col">Model and prompt</th>
                {groups.map((group) => (
                  <th scope="col" key={group}>
                    {group}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {runs.map((run) => (
                <tr key={run.name}>
                  <Name run={run} />
                  {groups.map((group) => {
                    const [passed, total] = run.summary.groups[group] ?? [0, 0];
                    return (
                      <td key={group}>
                        {total ? `${passed} of ${total}` : 'Not tested'}
                        <span className="bar" aria-hidden="true">
                          <span style={{ width: `${total && (passed / total) * 100}%` }} />
                        </span>
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <p className="note">
        A higher number can still be luck. <a href="#compare">Compare two runs</a> to see whether their difference is
        real, or read <a href="./documentation/results/">what these results show</a>.
      </p>
    </div>
  );
}

export const Name = ({ run }: { run: Run }) => (
  <th scope="row" title={runName(run)}>
    {modelName(run)}
    <span className="quiet small prompt">{run.prompt} prompt</span>
  </th>
);
