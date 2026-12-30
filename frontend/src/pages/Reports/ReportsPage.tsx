import { useEffect, useState } from 'react'
import { ArrowUpRight, FileText } from 'lucide-react'
import { Link } from 'react-router-dom'
import { PageIntro } from '../../components/common/PageIntro'
import { api, artifactUrl } from '../../services/api'
import type { WorkflowRunSummary } from '../../types'

export function ReportsPage() {
  const [runs, setRuns] = useState<WorkflowRunSummary[]>([])
  const [reportFiles, setReportFiles] = useState<string[]>([])

  useEffect(() => {
    Promise.all([api.listWorkflows(), api.getExistingArtifacts()])
      .then(([runList, artifacts]) => {
        setRuns(runList.filter((r) => r.status === 'completed' || r.qa_execution_id))
        setReportFiles(artifacts.reports)
      })
      .catch(() => {})
  }, [])

  return (
    <>
      <PageIntro
        title="Reports & Analytics"
        description="Consolidated QA reports from automated runs and preserved historical reports."
        action={<Link className="project-primary-button" to="/workflow">Open QA Workflow</Link>}
      />

      <section className="panel" style={{ marginBottom: 18 }}>
        <h3 className="panel-section-title">Completed Workflow Reports</h3>
        {runs.length === 0 ? (
          <p className="workflow-empty-hint">Run an automated QA workflow to generate consolidated reports.</p>
        ) : (
          <div className="project-card-list">
            {runs.map((run) => (
              <Link key={run.id} className="project-card" to={`/workflow?runId=${run.id}`}>
                <span className="project-card-icon"><FileText size={18} /></span>
                <span className="project-card-content">
                  <span className="project-card-title">{run.title}</span>
                  <span className="project-card-description">
                    {run.run_code} · Execution: {run.qa_execution_id || 'Pending'}
                  </span>
                </span>
                <ArrowUpRight className="project-card-arrow" size={16} />
              </Link>
            ))}
          </div>
        )}
      </section>

      <section className="panel">
        <h3 className="panel-section-title">Report Files on Disk (reports/)</h3>
        <div className="workflow-chip-row">
          {reportFiles.map((file) => (
            <a
              key={file}
              href={artifactUrl(file) ?? '#'}
              target="_blank"
              rel="noreferrer"
              className="workflow-evidence-link"
            >
              {file} <ArrowUpRight size={12} />
            </a>
          ))}
        </div>
      </section>
    </>
  )
}
