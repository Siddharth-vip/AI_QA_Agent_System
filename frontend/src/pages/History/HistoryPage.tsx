import { useEffect, useState } from 'react'
import { ArrowUpRight, Clock3, FolderArchive } from 'lucide-react'
import { Link } from 'react-router-dom'
import { PageIntro } from '../../components/common/PageIntro'
import { api, artifactUrl } from '../../services/api'
import type { WorkflowRunSummary } from '../../types'

export function HistoryPage() {
  const [runs, setRuns] = useState<WorkflowRunSummary[]>([])
  const [archives, setArchives] = useState<string[]>([])
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.listWorkflows(), api.getExistingArtifacts()])
      .then(([runList, artifacts]) => {
        setRuns(runList)
        setArchives(artifacts.execution_archives)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load execution history.'))
  }, [])

  return (
    <>
      <PageIntro
        title="Execution History"
        description="PostgreSQL-persisted QA workflow runs and preserved Playwright execution archives."
        action={<Link className="project-primary-button" to="/workflow">New QA Workflow</Link>}
      />

      {error && <div className="workflow-error-box" role="alert"><p>{error}</p></div>}

      <section className="panel table-panel">
        <div className="panel-header">
          <div>
            <h3>Workflow Runs ({runs.length})</h3>
            <p>Click any run to inspect its live stages, logs, test cases, scripts, and reports.</p>
          </div>
        </div>
        <div className="table-scroll">
          <table className="execution-table">
            <thead>
              <tr>
                <th>Run Code</th>
                <th>Title</th>
                <th>Mode</th>
                <th>Target URL / Document</th>
                <th>Execution ID</th>
                <th>Status</th>
                <th>Created</th>
                <th>Open</th>
              </tr>
            </thead>
            <tbody>
              {runs.length === 0 ? (
                <tr>
                  <td colSpan={8}>No workflow runs recorded in PostgreSQL yet. Launch one from the QA Workflow screen.</td>
                </tr>
              ) : (
                runs.map((run) => (
                  <tr key={run.id}>
                    <td><span className="execution-id">{run.run_code}</span></td>
                    <td><span className="table-primary">{run.title}</span></td>
                    <td><span className="workflow-chip">{run.testing_mode}</span></td>
                    <td>{run.application_url || run.requirements_filename || '-'}</td>
                    <td>{run.qa_execution_id || '-'}</td>
                    <td>
                      <span className={`status-pill ${run.status === 'completed' ? 'success' : 'warning'}`}>
                        {run.status}
                      </span>
                    </td>
                    <td>{new Date(run.created_at).toLocaleString()}</td>
                    <td>
                      <Link className="table-link" to={`/workflow?runId=${run.id}`}>
                        Inspect <ArrowUpRight size={13} />
                      </Link>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </section>

      <section className="panel" style={{ marginTop: 18 }}>
        <div className="workflow-logs-title" style={{ marginBottom: 12 }}>
          <FolderArchive size={16} />
          <h3>Preserved Playwright Execution Archives (test-results/)</h3>
        </div>
        <div className="workflow-chip-row">
          {archives.map((execId) => {
            const reportHref = artifactUrl(`test-results/${execId}/playwright-report/index.html`)
            return (
              <a
                key={execId}
                href={reportHref ?? '#'}
                target="_blank"
                rel="noreferrer"
                className="workflow-evidence-link"
              >
                <Clock3 size={12} /> {execId} <ArrowUpRight size={12} />
              </a>
            )
          })}
        </div>
      </section>
    </>
  )
}
