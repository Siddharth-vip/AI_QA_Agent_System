import { ArrowRight, FileText, FolderPlus, Link2 } from 'lucide-react'
import { Link } from 'react-router-dom'
import { PageIntro } from '../../components/common/PageIntro'
import { formatFileSize } from '../../services/projectUtils'
import { demoProjects } from '../../services/projectDemoData'
import { useProjects } from '../../services/useProjects'
import type { QAProject } from '../../types'

function ProjectCard({ project }: { project: QAProject }) {
  return (
    <Link className="project-card" to={`/projects/${project.id}`}>
      <span className="project-card-icon"><FolderPlus size={19} aria-hidden="true" /></span>
      <span className="project-card-content">
        <span className="project-card-title">{project.name}</span>
        <span className="project-card-description">
          {project.description || 'No description provided.'}
        </span>
        <span className="project-card-meta">
          {project.inputSource !== 'document' && (
            <span><Link2 size={13} aria-hidden="true" /> {project.applicationUrl || 'Application URL'}</span>
          )}
          {project.inputSource !== 'url' && (
            <span><FileText size={13} aria-hidden="true" />
              {project.document ? `${project.document.name} · ${formatFileSize(project.document.size)}` : 'Requirements document'}
            </span>
          )}
        </span>
      </span>
      <ArrowRight className="project-card-arrow" size={17} aria-hidden="true" />
    </Link>
  )
}

export function ProjectsPage() {
  const { projects } = useProjects()

  return (
    <>
      <PageIntro
        title="Projects"
        description="Create and organize the applications and requirements you want to test."
        action={<Link className="project-primary-button" to="/projects/new"><FolderPlus size={16} />Create New Project</Link>}
      />

      <section className="project-list-section" aria-labelledby="your-projects-heading">
        <div className="project-list-heading">
          <div>
            <h3 id="your-projects-heading">Your projects</h3>
            <p>Persisted in PostgreSQL</p>
          </div>
          <span className="project-count">{projects.length}</span>
        </div>
        {projects.length > 0 ? (
          <div className="project-card-list">
            {projects.map((project) => <ProjectCard key={project.id} project={project} />)}
          </div>
        ) : (
          <div className="project-empty-state">
            <span className="project-empty-icon"><FolderPlus size={22} aria-hidden="true" /></span>
            <h4>No projects created yet</h4>
            <p>Set up a QA project with an application URL, a requirements document, or both.</p>
            <Link className="project-secondary-button" to="/projects/new">Create your first project</Link>
          </div>
        )}
      </section>

      <section className="project-list-section demo-project-section" aria-labelledby="demo-projects-heading">
        <div className="project-list-heading">
          <div>
            <h3 id="demo-projects-heading">Example projects</h3>
            <p>Reference demonstration templates</p>
          </div>
          <span className="project-demo-tag">DEMO</span>
        </div>
        <div className="project-card-list">
          {demoProjects.map((project) => <ProjectCard key={project.id} project={project} />)}
        </div>
      </section>
    </>
  )
}
