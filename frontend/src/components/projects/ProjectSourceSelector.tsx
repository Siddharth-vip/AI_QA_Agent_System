import { FileText, Link2, Layers3 } from 'lucide-react'
import type { ProjectInputSource } from '../../types'

interface ProjectSourceSelectorProps {
  value: ProjectInputSource
  onChange: (source: ProjectInputSource) => void
}

const sources: {
  value: ProjectInputSource
  title: string
  description: string
  icon: typeof Link2
}[] = [
  { value: 'url', title: 'Application URL', description: 'Start with a live application', icon: Link2 },
  { value: 'document', title: 'Requirements document', description: 'Use a requirements file', icon: FileText },
  { value: 'both', title: 'Both', description: 'Add a URL and requirements', icon: Layers3 },
]

export function ProjectSourceSelector({ value, onChange }: ProjectSourceSelectorProps) {
  return (
    <fieldset className="project-fieldset">
      <legend className="project-label">Input source <span className="project-required">*</span></legend>
      <div className="project-source-options">
        {sources.map(({ value: source, title, description, icon: Icon }) => (
          <label
            className={`project-source-option${value === source ? ' selected' : ''}`}
            key={source}
          >
            <input
              type="radio"
              name="inputSource"
              value={source}
              checked={value === source}
              onChange={() => onChange(source)}
            />
            <span className="project-source-icon"><Icon size={17} aria-hidden="true" /></span>
            <span className="project-source-copy">
              <span className="project-source-title">{title}</span>
              <span className="project-source-description">{description}</span>
            </span>
            <span className="project-radio-indicator" aria-hidden="true" />
          </label>
        ))}
      </div>
    </fieldset>
  )
}
