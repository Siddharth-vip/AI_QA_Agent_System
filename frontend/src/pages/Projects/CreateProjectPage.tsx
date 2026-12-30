import { useState, type FormEvent } from 'react'
import { ArrowLeft, FolderPlus } from 'lucide-react'
import { Link, useNavigate } from 'react-router-dom'
import { ProjectSourceSelector } from '../../components/projects/ProjectSourceSelector'
import { RequirementsUpload } from '../../components/projects/RequirementsUpload'
import { api } from '../../services/api'
import { useProjects } from '../../services/useProjects'
import type { ProjectInputSource } from '../../types'

interface FormErrors {
  name?: string
  url?: string
  document?: string
  submit?: string
}

function isValidApplicationUrl(value: string) {
  try {
    const url = new URL(value)
    return (url.protocol === 'http:' || url.protocol === 'https:') && Boolean(url.hostname)
  } catch {
    return false
  }
}

export function CreateProjectPage() {
  const navigate = useNavigate()
  const { addProject } = useProjects()
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [source, setSource] = useState<ProjectInputSource>('url')
  const [applicationUrl, setApplicationUrl] = useState('')
  const [document, setDocument] = useState<File | null>(null)
  const [errors, setErrors] = useState<FormErrors>({})
  const [submitting, setSubmitting] = useState(false)

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    const nextErrors: FormErrors = {}
    const trimmedName = name.trim()
    const trimmedUrl = applicationUrl.trim()
    const needsUrl = source === 'url' || source === 'both'
    const needsDocument = source === 'document' || source === 'both'

    if (!trimmedName) nextErrors.name = 'Enter a project name.'
    if (needsUrl && !trimmedUrl) {
      nextErrors.url = 'Enter the application URL.'
    } else if (needsUrl && !isValidApplicationUrl(trimmedUrl)) {
      nextErrors.url = 'Enter a valid URL starting with http:// or https://.'
    }
    if (needsDocument && !document) {
      nextErrors.document = 'Choose a requirements document.'
    }

    setErrors(nextErrors)
    if (Object.keys(nextErrors).length > 0) return

    const formData = new FormData()
    formData.append('name', trimmedName)
    formData.append('description', description.trim())
    formData.append('input_source', source)
    if (needsUrl) formData.append('application_url', trimmedUrl)
    if (needsDocument && document) formData.append('requirements_file', document)

    setSubmitting(true)
    try {
      const created = await api.createProject(formData)
      addProject(created)
      navigate(`/projects/${created.id}`)
    } catch (err) {
      setErrors({ submit: err instanceof Error ? err.message : 'Unable to save project.' })
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <>
      <div className="project-back-row">
        <Link to="/projects" className="project-back-link"><ArrowLeft size={15} />Back to projects</Link>
      </div>
      <div className="project-form-heading">
        <span className="project-form-heading-icon"><FolderPlus size={19} aria-hidden="true" /></span>
        <div>
          <h2>Create a QA project</h2>
          <p>Choose how you want to provide the application and its requirements.</p>
        </div>
      </div>

      <form className="project-form-card" onSubmit={handleSubmit} noValidate>
        <div className="project-field">
          <label className="project-label" htmlFor="project-name">Project name <span className="project-required">*</span></label>
          <input
            id="project-name"
            className={`project-text-input${errors.name ? ' has-error' : ''}`}
            type="text"
            value={name}
            maxLength={120}
            placeholder="e.g. Customer Portal"
            aria-invalid={Boolean(errors.name)}
            aria-describedby={errors.name ? 'project-name-error' : undefined}
            onChange={(event) => {
              setName(event.target.value)
              setErrors((current) => ({ ...current, name: undefined }))
            }}
          />
          {errors.name && <p className="project-field-error" id="project-name-error" role="alert">{errors.name}</p>}
        </div>

        <div className="project-field">
          <label className="project-label" htmlFor="project-description">Project description <span className="project-optional">Optional</span></label>
          <textarea
            id="project-description"
            className="project-text-input project-description-input"
            value={description}
            maxLength={500}
            placeholder="What should your team know about this project?"
            rows={3}
            onChange={(event) => setDescription(event.target.value)}
          />
        </div>

        <ProjectSourceSelector value={source} onChange={setSource} />

        {(source === 'url' || source === 'both') && (
          <div className="project-field">
            <label className="project-label" htmlFor="application-url">Application URL <span className="project-required">*</span></label>
            <input
              id="application-url"
              className={`project-text-input${errors.url ? ' has-error' : ''}`}
              type="url"
              value={applicationUrl}
              placeholder="https://app.example.com"
              aria-invalid={Boolean(errors.url)}
              aria-describedby={errors.url ? 'application-url-error' : undefined}
              onChange={(event) => {
                setApplicationUrl(event.target.value)
                setErrors((current) => ({ ...current, url: undefined }))
              }}
            />
            {errors.url && <p className="project-field-error" id="application-url-error" role="alert">{errors.url}</p>}
            <p className="project-field-help">Include http:// or https://.</p>
          </div>
        )}

        {(source === 'document' || source === 'both') && (
          <RequirementsUpload
            file={document}
            error={errors.document}
            onFileChange={(file) => {
              setDocument(file)
              setErrors((current) => ({ ...current, document: undefined }))
            }}
          />
        )}

        {errors.submit && <p className="project-field-error" role="alert">{errors.submit}</p>}

        <div className="project-form-footer">
          <p><span className="project-required">*</span> Required fields</p>
          <div className="project-form-actions">
            <Link className="project-cancel-button" to="/projects">Cancel</Link>
            <button className="project-primary-button" type="submit" disabled={submitting}>
              {submitting ? 'Saving...' : 'Create project'}
            </button>
          </div>
        </div>
      </form>
    </>
  )
}
