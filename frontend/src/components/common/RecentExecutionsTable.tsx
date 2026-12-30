import { ArrowUpRight, MoreHorizontal } from 'lucide-react'
import { Link } from 'react-router-dom'
import { demoRecentExecutions } from '../../services/dashboardDemoData'
import { PanelHeader } from './PanelHeader'

export function RecentExecutionsTable() {
  return (
    <section className="panel table-panel" aria-labelledby="recent-executions-title">
      <PanelHeader
        title="Recent Test Executions"
        description="Latest runs across your workspace · Demo data"
        action={
          <Link className="table-link" to="/history">
            View history <ArrowUpRight size={13} aria-hidden="true" />
          </Link>
        }
      />
      <div className="table-scroll">
        <table className="execution-table">
          <thead>
            <tr>
              <th scope="col">Execution ID</th>
              <th scope="col">Project Name</th>
              <th scope="col">Test Suite</th>
              <th scope="col">Total</th>
              <th scope="col">Passed / Failed</th>
              <th scope="col">Status</th>
              <th scope="col">Execution Date</th>
              <th scope="col"><span className="sr-only">Action</span></th>
            </tr>
          </thead>
          <tbody>
            {demoRecentExecutions.map((execution) => (
              <tr key={execution.id}>
                <td><span className="execution-id">{execution.id}</span></td>
                <td><span className="table-primary">{execution.projectName}</span></td>
                <td>{execution.suiteName}</td>
                <td>{execution.total}</td>
                <td className="result-pair">
                  <span className="passed-number">{execution.passed}</span>
                  {' / '}
                  <span className="failed-number">{execution.failed}</span>
                </td>
                <td>
                  <span className={`status-pill ${execution.status === 'Completed' ? 'success' : 'warning'}`}>
                    {execution.status === 'Completed' ? '●' : '●'}
                    {execution.status}
                  </span>
                </td>
                <td>{execution.executedAt}</td>
                <td>
                  <Link
                    className="table-action"
                    to="/history"
                    aria-label={`View ${execution.id} in execution history`}
                    title="View execution"
                  >
                    <MoreHorizontal size={17} aria-hidden="true" />
                  </Link>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  )
}
