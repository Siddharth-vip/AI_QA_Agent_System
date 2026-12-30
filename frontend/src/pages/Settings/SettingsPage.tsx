import { useEffect, useState, type FormEvent } from 'react'
import { Globe, Plus, Trash2 } from 'lucide-react'
import { PageIntro } from '../../components/common/PageIntro'
import { api } from '../../services/api'
import type { SystemHealth, TargetEnvironment } from '../../types'

export function SettingsPage() {
  const [environments, setEnvironments] = useState<TargetEnvironment[]>([])
  const [health, setHealth] = useState<SystemHealth | null>(null)
  const [name, setName] = useState('')
  const [baseUrl, setBaseUrl] = useState('')
  const [description, setDescription] = useState('')
  const [isDefault, setIsDefault] = useState(false)
  const [error, setError] = useState('')

  async function loadAll() {
    const [envs, h] = await Promise.all([api.listEnvironments(), api.getHealth()])
    setEnvironments(envs)
    setHealth(h)
  }

  useEffect(() => {
    let active = true
    Promise.all([api.listEnvironments(), api.getHealth()])
      .then(([envs, h]) => {
        if (!active) return
        setEnvironments(envs)
        setHealth(h)
      })
      .catch((err) => {
        if (!active) return
        setError(err instanceof Error ? err.message : 'Unable to load settings.')
      })
    return () => {
      active = false
    }
  }, [])

  async function handleAdd(event: FormEvent) {
    event.preventDefault()
    setError('')
    try {
      await api.createEnvironment({
        name,
        base_url: baseUrl,
        description,
        is_default: isDefault,
      })
      setName('')
      setBaseUrl('')
      setDescription('')
      setIsDefault(false)
      await loadAll()
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to save environment.')
    }
  }

  async function handleDelete(id: string) {
    await api.deleteEnvironment(id)
    await loadAll()
  }

  return (
    <>
      <PageIntro
        title="Environments & System Settings"
        description="Configure target test environments for requirements-only workflows and verify backend health."
      />

      <div className="workflow-top-grid">
        <form className="panel" onSubmit={handleAdd}>
          <h3 className="panel-section-title">Add Configured Environment</h3>
          <div className="project-field">
            <label className="project-label" htmlFor="env-name">Environment Name</label>
            <input
              id="env-name"
              className="project-text-input"
              value={name}
              onChange={(e) => setName(e.target.value)}
              placeholder="e.g. Staging Web App"
              required
            />
          </div>
          <div className="project-field">
            <label className="project-label" htmlFor="env-url">Base URL</label>
            <input
              id="env-url"
              type="url"
              className="project-text-input"
              value={baseUrl}
              onChange={(e) => setBaseUrl(e.target.value)}
              placeholder="https://staging.example.com"
              required
            />
          </div>
          <div className="project-field">
            <label className="project-label" htmlFor="env-desc">Description</label>
            <input
              id="env-desc"
              className="project-text-input"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Optional notes"
            />
          </div>
          <label className="env-checkbox-row">
            <input type="checkbox" checked={isDefault} onChange={(e) => setIsDefault(e.target.checked)} />
            <span>Set as default execution environment</span>
          </label>
          {error && <p className="project-field-error" role="alert">{error}</p>}
          <button className="project-primary-button" type="submit" style={{ marginTop: 14 }}>
            <Plus size={15} /> Save Environment
          </button>
        </form>

        <div className="panel">
          <h3 className="panel-section-title">Configured Target Environments ({environments.length})</h3>
          <div className="env-list">
            {environments.map((env) => (
              <div key={env.id} className="env-card">
                <div>
                  <div className="env-card-title">
                    <Globe size={14} /> <strong>{env.name}</strong>
                    {env.is_default && <span className="project-session-tag">Default</span>}
                  </div>
                  <code>{env.base_url}</code>
                  {env.description && <p>{env.description}</p>}
                </div>
                <button
                  type="button"
                  className="project-file-remove"
                  aria-label={`Delete ${env.name}`}
                  onClick={() => void handleDelete(env.id)}
                >
                  <Trash2 size={15} />
                </button>
              </div>
            ))}
          </div>

          {health && (
            <div className="env-health-box">
              <h4>Backend & AI Status</h4>
              <p>PostgreSQL: {health.database.connected ? 'Connected' : health.database.error}</p>
              <p>MCP Server: {health.mcp_server.connected ? `${health.mcp_server.tools.length} tools active` : health.mcp_server.error}</p>
              <p>LLM Provider: {health.llm.provider} ({health.llm.model}) — {health.llm.reachable ? 'Reachable' : 'Unreachable'}</p>
            </div>
          )}
        </div>
      </div>
    </>
  )
}
