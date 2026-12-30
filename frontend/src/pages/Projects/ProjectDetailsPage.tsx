import { useState } from 'react'
import { ArrowLeft, ExternalLink, FileText, Link2, Loader2, Play } from 'lucide-react'
import { Link, useNavigate, useParams } from 'react-router-dom'
import { api } from '../../services/api'
import { formatFileSize } from '../../services/projectUtils'
import { demoProjects } from '../../services/projectDemoData'
import { useProjects } from '../../services/useProjects'

const sourceNames = {
  url: 'Application URL',
  document: 'Requirements document',
  both: 'Application URL and requirements document',
}

export function ProjectDetailsPage() {
  const { projectId } = useParams()
  const navigate = useNavigate()
  const { projects } = useProjects()
  const project = [...projects, ...demoProjects].find(({ id }) => id === projectId)
  const [launching, setLaunching] = useState(false)
  const [launchError, setLaunchError] = useState('')

  async function handleLaunchWorkflow() {
    if (!project || project.demo) return
    setLaunching(true)
    setLaunchError('')
    try {
      const formData = new FormData()
      formData.append('title', `${project.name} QA Workflow`)
      formData.append('project_id', project.id)
      const created = await api.startWorkflow(formData)
      navigate(`/workflow?runId=${created.id}`)
    } catch (err) {
      setLaunchError(err instanceof Error ? err.message : 'Unable to start workflow.')
    } finally {
      setLaunching(false)
    }
  }

  return (
    <>
      <div className="project-back-row">
        <Link to="/projects" className="project-back-link"><ArrowLeft size={15} />Back to projects</Link>
      </div>
      {!project ? (
        <div className="project-empty-state project-not-found">
          <h2>Project not found</h2>
          <p>This project may not exist in the database.</p>
          <Link className="project-secondary-button" to="/projects">Return to projects</Link>
        </div>
      ) : (
        <>
          <div className="project-details-heading">
            <span className="project-details-icon"><FileText size={20} aria-hidden="true" /></span>
            <div>
              <div className="project-details-title-row">
                <h2>{project.name}</h2>
                {project.demo && <span className="project-demo-tag">DEMO</span>}
              </div>
              <p>{project.description || 'No description provided.'}</p>
            </div>
            {!project.demo && (
              <button
                type="button"
                className="project-primary-button"
                onClick={() => void handleLaunchWorkflow()}
                disabled={launching}
              >
                {launching ? <Loader2 size={15} className="spin" /> : <Play size={15} />}
                Run Automated QA Workflow
              </button>
            )}
          </div>
          {launchError && <p className="project-field-error" role="alert">{launchError}</p>}
          <section className="project-details-card" aria-labelledby="project-details-label">
            <div className="project-details-card-heading">
              <h3 id="project-details-label">Project details</h3>
              <span className="project-session-tag">{project.demo ? 'Example project' : 'Persisted in PostgreSQL'}</span>
            </div>
            <dl className="project-details-list">
              <div><dt>Input source</dt><dd>{sourceNames[project.inputSource]}</dd></div>
              {project.applicationUrl && (
                <div>
                  <dt>Application URL</dt>
                  <dd>
                    <a href={project.applicationUrl} target="_blank" rel="noreferrer">
                      <Link2 size={14} aria-hidden="true" />{project.applicationUrl}<ExternalLink size={13} aria-hidden="true" />
                    </a>
                  </dd>
                </div>
              )}
              {project.document && (
                <div>
                  <dt>Requirements document</dt>
                  <dd><FileText size={14} aria-hidden="true" />{project.document.name}<span className="project-detail-file-size">{formatFileSize(project.document.size)}</span></dd>
                </div>
              )}
              <div><dt>Created</dt><dd>{new Date(project.createdAt).toLocaleString()}</dd></div>
            </dl>
          </section>
        </>
      )}
    </>
  )
}
