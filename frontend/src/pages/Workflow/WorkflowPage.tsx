import { useCallback, useEffect, useMemo, useRef, useState, type FormEvent } from 'react'
import { useSearchParams } from 'react-router-dom'
import {
  AlertCircle,
  Bot,
  CheckCircle2,
  Clock,
  Cpu,
  Database,
  Loader2,
  Play,
  RefreshCw,
  Server,
  ShieldAlert,
  Terminal,
  XCircle,
} from 'lucide-react'
import { PageIntro } from '../../components/common/PageIntro'
import { ProjectSourceSelector } from '../../components/projects/ProjectSourceSelector'
import { RequirementsUpload } from '../../components/projects/RequirementsUpload'
import { api, connectWorkflowStream } from '../../services/api'
import { useProjects } from '../../services/useProjects'
import type {
  ProjectInputSource,
  SystemHealth,
  TargetEnvironment,
  WorkflowLog,
  WorkflowRunDetail,
  WorkflowRunSummary,
  WorkflowStage,
} from '../../types'
import { WorkflowOutputsTabs } from './WorkflowOutputsTabs'

const DEFAULT_STAGES: { stage_number: number; stage_key: string; title: string; agent_name: string }[] = [
  { stage_number: 1, stage_key: 'analyze_inputs', title: 'Analyse & Extract', agent_name: 'Requirements & App Inspector' },
  { stage_number: 2, stage_key: 'generate_test_cases', title: 'Test Cases', agent_name: 'Test Case Generator' },
  { stage_number: 3, stage_key: 'generate_scripts', title: 'Playwright Scripts', agent_name: 'Test Script Generator' },
  { stage_number: 4, stage_key: 'execute_tests', title: 'Execute Tests', agent_name: 'Playwright Execution Runner' },
  { stage_number: 5, stage_key: 'analyze_results', title: 'Analyse Results', agent_name: 'Test Analysis Agent' },
  { stage_number: 6, stage_key: 'consolidated_report', title: 'QA Report', agent_name: 'QA Orchestrator' },
]

function stageStatusIcon(status: string) {
  switch (status) {
    case 'completed':
      return <CheckCircle2 size={16} />
    case 'running':
      return <Loader2 size={16} className="spin" />
    case 'awaiting_url':
      return <ShieldAlert size={16} />
    case 'failed':
      return <XCircle size={16} />
    default:
      return <Clock size={15} />
  }
}

export function WorkflowPage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const { projects } = useProjects()
  const [health, setHealth] = useState<SystemHealth | null>(null)
  const [environments, setEnvironments] = useState<TargetEnvironment[]>([])
  const [recentRuns, setRecentRuns] = useState<WorkflowRunSummary[]>([])
  const [activeRun, setActiveRun] = useState<WorkflowRunDetail | null>(null)

  // Form inputs
  const [source, setSource] = useState<ProjectInputSource>('url')
  const [title, setTitle] = useState('')
  const [projectId, setProjectId] = useState('')
  const [applicationUrl, setApplicationUrl] = useState('')
  const [environmentId, setEnvironmentId] = useState('')
  const [targetScope, setTargetScope] = useState('')
  const [documentFile, setDocumentFile] = useState<File | null>(null)
  const [formError, setFormError] = useState('')
  const [submitting, setSubmitting] = useState(false)

  // Resume URL gate state
  const [resumeUrl, setResumeUrl] = useState('')
  const [resumeEnvId, setResumeEnvId] = useState('')
  const [resumeError, setResumeError] = useState('')
  const [resuming, setResuming] = useState(false)

  // Logs filter
  const [logStageFilter, setLogStageFilter] = useState('all')
  const logsEndRef = useRef<HTMLDivElement>(null)

  const loadRun = useCallback(async (runId: string) => {
    try {
      const detail = await api.getWorkflow(runId)
      setActiveRun(detail)
    } catch {
      // ignore missing run
    }
  }, [])

  const refreshMetadata = useCallback(async () => {
    const [healthRes, envRes, runsRes] = await Promise.allSettled([
      api.getHealth(),
      api.listEnvironments(),
      api.listWorkflows(),
    ])
    if (healthRes.status === 'fulfilled') setHealth(healthRes.value)
    if (envRes.status === 'fulfilled') setEnvironments(envRes.value)
    if (runsRes.status === 'fulfilled') {
      setRecentRuns(runsRes.value)
      const requestedId = searchParams.get('runId')
      if (requestedId) {
        await loadRun(requestedId)
      } else if (!activeRun && runsRes.value.length > 0) {
        await loadRun(runsRes.value[0].id)
      }
    }
  }, [activeRun, loadRun, searchParams])

  useEffect(() => {
    let active = true
    Promise.allSettled([api.getHealth(), api.listEnvironments(), api.listWorkflows()]).then(
      async ([healthRes, envRes, runsRes]) => {
        if (!active) return
        if (healthRes.status === 'fulfilled') setHealth(healthRes.value)
        if (envRes.status === 'fulfilled') setEnvironments(envRes.value)
        if (runsRes.status === 'fulfilled') {
          setRecentRuns(runsRes.value)
          const requestedId = searchParams.get('runId')
          const targetId = requestedId ?? runsRes.value[0]?.id
          if (targetId) {
            await loadRun(targetId)
          }
        }
      },
    )
    return () => {
      active = false
    }
  }, [loadRun, searchParams])

  const activeRunId = activeRun?.id
  const activeRunStatus = activeRun?.status

  // Subscribe to WebSocket stream + light fallback polling while run is active
  useEffect(() => {
    if (!activeRunId) return
    const isLive = activeRunStatus === 'queued' || activeRunStatus === 'running'
    const ws = connectWorkflowStream(activeRunId, (event) => {
      if (event.type === 'log') {
        const logPayload = event.payload as unknown as WorkflowLog
        setActiveRun((prev) =>
          prev
            ? {
                ...prev,
                logs: prev.logs.some((l) => l.id === logPayload.id)
                  ? prev.logs
                  : [...prev.logs, logPayload],
              }
            : prev,
        )
        return
      }
      if (event.type === 'stage_update') {
        const p = event.payload as unknown as Partial<WorkflowStage> & { stage_number: number }
        setActiveRun((prev) =>
          prev
            ? {
                ...prev,
                current_stage: p.stage_number,
                stages: prev.stages.map((s) =>
                  s.stage_number === p.stage_number ? { ...s, ...p } : s,
                ),
              }
            : prev,
        )
        return
      }
      void loadRun(activeRunId)
      void api.listWorkflows().then(setRecentRuns).catch(() => {})
    })

    let timer: number | undefined
    if (isLive) {
      timer = window.setInterval(() => {
        void loadRun(activeRunId)
      }, 3500)
    }

    return () => {
      ws.close()
      if (timer) window.clearInterval(timer)
    }
  }, [activeRunId, activeRunStatus, loadRun])

  useEffect(() => {
    logsEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [activeRun?.logs.length])

  async function handleSubmit(event: FormEvent) {
    event.preventDefault()
    setFormError('')

    const needsUrl = source === 'url' || source === 'both'
    const needsDoc = source === 'document' || source === 'both'
    const effectiveUrl = applicationUrl.trim()

    if (needsUrl && !effectiveUrl && !environmentId) {
      setFormError('Enter an Application URL or choose a configured environment.')
      return
    }
    if (effectiveUrl && !/^https?:\/\/.+/i.test(effectiveUrl)) {
      setFormError('Application URL must start with http:// or https://.')
      return
    }
    if (needsDoc && !documentFile) {
      setFormError('Upload a requirements document (PDF, DOCX, TXT, or MD).')
      return
    }

    const formData = new FormData()
    formData.append('title', title.trim())
    if (projectId) formData.append('project_id', projectId)
    if (needsUrl && effectiveUrl) formData.append('application_url', effectiveUrl)
    if (needsUrl && environmentId && !effectiveUrl) formData.append('environment_id', environmentId)
    formData.append('target_scope', targetScope.trim())
    if (needsDoc && documentFile) formData.append('requirements_file', documentFile)

    setSubmitting(true)
    try {
      const created = await api.startWorkflow(formData)
      setActiveRun(created)
      setSearchParams({ runId: created.id })
      setRecentRuns((prev) => [created, ...prev.filter((r) => r.id !== created.id)])
    } catch (err) {
      setFormError(err instanceof Error ? err.message : 'Unable to start QA workflow.')
    } finally {
      setSubmitting(false)
    }
  }

  async function handleResume(event: FormEvent) {
    event.preventDefault()
    if (!activeRun) return
    setResumeError('')

    const cleanUrl = resumeUrl.trim()
    if (!cleanUrl && !resumeEnvId) {
      setResumeError('Provide an Application URL or select a configured environment to execute UI tests.')
      return
    }
    if (cleanUrl && !/^https?:\/\/.+/i.test(cleanUrl)) {
      setResumeError('Application URL must start with http:// or https://.')
      return
    }

    setResuming(true)
    try {
      const updated = await api.resumeWorkflow(activeRun.id, {
        ...(cleanUrl ? { application_url: cleanUrl } : {}),
        ...(resumeEnvId && !cleanUrl ? { environment_id: resumeEnvId } : {}),
      })
      setActiveRun(updated)
    } catch (err) {
      setResumeError(err instanceof Error ? err.message : 'Failed to resume execution.')
    } finally {
      setResuming(false)
    }
  }

  async function handleRegenerateScripts() {
    if (!activeRun) return
    setResuming(true)
    try {
      const updated = await api.regenerateScripts(activeRun.id)
      setActiveRun(updated)
    } catch (err) {
      setResumeError(err instanceof Error ? err.message : 'Failed to regenerate scripts.')
    } finally {
      setResuming(false)
    }
  }

  const displayedStages = useMemo(() => {
    if (activeRun?.stages?.length) return activeRun.stages
    return DEFAULT_STAGES.map((s) => ({
      id: s.stage_key,
      ...s,
      status: 'pending' as const,
      progress_pct: 0,
      summary_json: null,
      error_message: null,
      started_at: null,
      finished_at: null,
    }))
  }, [activeRun])

  const overallProgress = useMemo(() => {
    if (!activeRun?.stages?.length) return 0
    const sum = activeRun.stages.reduce((acc, s) => acc + (s.status === 'completed' ? 100 : s.progress_pct), 0)
    return Math.round(sum / activeRun.stages.length)
  }, [activeRun])

  const filteredLogs = useMemo(() => {
    if (!activeRun) return []
    if (logStageFilter === 'all') return activeRun.logs
    return activeRun.logs.filter((l) => l.stage_key === logStageFilter)
  }, [activeRun, logStageFilter])

  return (
    <div className="workflow-page">
      <PageIntro
        title="Integrated QA Automation Workflow"
        description="Submit an Application URL, a Requirements Document, or both — the orchestrator executes all 6 QA stages automatically."
        action={
          <button
            type="button"
            className="project-secondary-button"
            onClick={() => void refreshMetadata()}
          >
            <RefreshCw size={14} /> Refresh Status
          </button>
        }
      />

      {/* Live Infrastructure Strip */}
      <div className="workflow-health-strip">
        <span className={`health-pill ${health?.database.connected ? 'ok' : 'bad'}`}>
          <Database size={13} /> PostgreSQL {health?.database.connected ? 'Connected' : 'Offline'}
        </span>
        <span className={`health-pill ${health?.mcp_server.connected ? 'ok' : 'bad'}`}>
          <Server size={13} /> MCP Server ({health?.mcp_server.tools.length ?? 0} tools)
        </span>
        <span className={`health-pill ${health?.llm.reachable ? 'ok' : 'bad'}`}>
          <Cpu size={13} /> LLM: {health?.llm.provider ?? '...'} · {health?.llm.model ?? '...'}
        </span>
        {recentRuns.length > 0 && (
          <label className="workflow-run-picker">
            <span>Inspect Run:</span>
            <select
              value={activeRun?.id ?? ''}
              onChange={(e) => {
                const id = e.target.value
                setSearchParams({ runId: id })
                void loadRun(id)
              }}
            >
              {recentRuns.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.run_code} · {r.status} ({r.testing_mode})
                </option>
              ))}
            </select>
          </label>
        )}
      </div>

      {/* Top Row: Unified Submission Form + Live 6-Stage Pipeline & Agent Status */}
      <div className="workflow-top-grid">
        <form className="panel workflow-input-card" onSubmit={handleSubmit}>
          <div className="workflow-card-title">
            <h3>1. Workflow Input</h3>
            <span>Auto-runs Stages 1 → 6</span>
          </div>

          <ProjectSourceSelector value={source} onChange={setSource} />

          <div className="workflow-form-row-2">
            <div className="project-field">
              <label className="project-label" htmlFor="wf-title">Run Title <span className="project-optional">Optional</span></label>
              <input
                id="wf-title"
                className="project-text-input"
                type="text"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                placeholder="e.g. SauceDemo Login & Cart Verification"
              />
            </div>

            <div className="project-field">
              <label className="project-label" htmlFor="wf-project">Project <span className="project-optional">Optional</span></label>
              <select
                id="wf-project"
                className="project-text-input"
                value={projectId}
                onChange={(e) => setProjectId(e.target.value)}
              >
                <option value="">Standalone workflow run</option>
                {projects.map((p) => (
                  <option key={p.id} value={p.id}>{p.name}</option>
                ))}
              </select>
            </div>
          </div>

          {(source === 'url' || source === 'both') && (
            <div className="workflow-form-row-2">
              <div className="project-field">
                <label className="project-label" htmlFor="wf-url">Application URL</label>
                <input
                  id="wf-url"
                  className="project-text-input"
                  type="url"
                  value={applicationUrl}
                  onChange={(e) => setApplicationUrl(e.target.value)}
                  placeholder="https://www.saucedemo.com"
                />
              </div>

              <div className="project-field">
                <label className="project-label" htmlFor="wf-env">Or Configured Environment</label>
                <select
                  id="wf-env"
                  className="project-text-input"
                  value={environmentId}
                  onChange={(e) => setEnvironmentId(e.target.value)}
                >
                  <option value="">-- Select environment --</option>
                  {environments.map((env) => (
                    <option key={env.id} value={env.id}>
                      {env.name} ({env.base_url})
                    </option>
                  ))}
                </select>
              </div>
            </div>
          )}

          {(source === 'document' || source === 'both') && (
            <RequirementsUpload
              file={documentFile}
              onFileChange={setDocumentFile}
            />
          )}

          <div className="project-field">
            <label className="project-label" htmlFor="wf-scope">Focus / Test Scope <span className="project-optional">Optional</span></label>
            <input
              id="wf-scope"
              className="project-text-input"
              type="text"
              value={targetScope}
              onChange={(e) => setTargetScope(e.target.value)}
              placeholder="e.g. Login, form validation, and error states"
            />
          </div>

          {source === 'document' && (
            <div className="workflow-info-banner">
              <AlertCircle size={15} />
              <span>
                Requirements-only mode generates test cases & Playwright TypeScript scripts automatically, then pauses before UI execution until you attach an Application URL or environment.
              </span>
            </div>
          )}

          {formError && <p className="project-field-error" role="alert">{formError}</p>}

          <button
            className="project-primary-button workflow-submit-btn"
            type="submit"
            disabled={submitting}
          >
            {submitting ? <Loader2 size={16} className="spin" /> : <Play size={16} />}
            {submitting ? 'Launching Automated Pipeline...' : 'Start Automated QA Workflow'}
          </button>
        </form>

        {/* Live 6-Stage Pipeline & Agent Status */}
        <div className="panel workflow-pipeline-card">
          <div className="workflow-card-title">
            <div>
              <h3>2. Live Pipeline Progress & QA Agents</h3>
              <p className="workflow-run-subtitle">
                {activeRun
                  ? `${activeRun.run_code} · Mode: ${activeRun.testing_mode} · Status: ${activeRun.status.toUpperCase()}`
                  : 'Submit inputs on the left to start an automated run.'}
              </p>
            </div>
            <span className="workflow-progress-badge">{overallProgress}%</span>
          </div>

          <div className="workflow-progress-track" aria-label={`Overall workflow progress ${overallProgress}%`}>
            <div className="workflow-progress-fill" style={{ width: `${overallProgress}%` }} />
          </div>

          <div className="workflow-stages-grid">
            {displayedStages.map((stage) => (
              <div key={stage.stage_key} className={`workflow-stage-tile status-${stage.status}`}>
                <div className="workflow-stage-top">
                  <span className="workflow-stage-num">0{stage.stage_number}</span>
                  <span className="workflow-stage-icon">{stageStatusIcon(stage.status)}</span>
                </div>
                <div className="workflow-stage-title">{stage.title}</div>
                <div className="workflow-stage-agent">
                  <Bot size={12} /> {stage.agent_name}
                </div>
                <div className="workflow-stage-status">{stage.status.replace('_', ' ')}</div>
              </div>
            ))}
          </div>

          {activeRun?.status === 'awaiting_url' && (
            <form className="workflow-url-gate" onSubmit={handleResume}>
              <div className="workflow-url-gate-head">
                <ShieldAlert size={18} />
                <div>
                  <strong>Target Application URL Required Before UI Execution</strong>
                  <p>Stages 1–3 completed. Attach a live Application URL or select a configured environment to automatically run Playwright tests, analysis, and final reporting.</p>
                </div>
              </div>
              <div className="workflow-url-gate-controls">
                <input
                  className="project-text-input"
                  type="url"
                  value={resumeUrl}
                  onChange={(e) => setResumeUrl(e.target.value)}
                  placeholder="https://your-app.example.com"
                />
                <select
                  className="project-text-input"
                  value={resumeEnvId}
                  onChange={(e) => setResumeEnvId(e.target.value)}
                >
                  <option value="">-- Or select environment --</option>
                  {environments.map((env) => (
                    <option key={env.id} value={env.id}>{env.name} ({env.base_url})</option>
                  ))}
                </select>
                <button className="project-primary-button" type="submit" disabled={resuming}>
                  {resuming ? <Loader2 size={15} className="spin" /> : <Play size={15} />}
                  Continue Execution
                </button>
              </div>
              {resumeError && <p className="project-field-error" role="alert">{resumeError}</p>}
            </form>
          )}

          {activeRun?.error_message && (
            <div className="workflow-error-box" role="alert">
              <XCircle size={16} />
              <div style={{ flex: 1 }}>
                <strong>Pipeline Failure</strong>
                <p>{activeRun.error_message}</p>
              </div>
              {activeRun.stages.some((s) => s.stage_number === 3 && s.status === 'failed') && (
                <button
                  type="button"
                  className="project-secondary-button"
                  onClick={() => void handleRegenerateScripts()}
                  disabled={resuming}
                >
                  <RefreshCw size={14} /> Regenerate Scripts
                </button>
              )}
            </div>
          )}
        </div>
      </div>

      {/* Live Streaming Logs Console */}
      <section className="panel workflow-logs-panel" aria-label="Live agent logs">
        <div className="workflow-toolbar">
          <div className="workflow-logs-title">
            <Terminal size={15} />
            <h3>3. Live Agent Execution Logs</h3>
          </div>
          <select
            className="workflow-log-filter"
            value={logStageFilter}
            onChange={(e) => setLogStageFilter(e.target.value)}
            aria-label="Filter logs by stage"
          >
            <option value="all">All stages</option>
            {DEFAULT_STAGES.map((s) => (
              <option key={s.stage_key} value={s.stage_key}>{s.title}</option>
            ))}
          </select>
        </div>

        <div className="workflow-logs-console">
          {filteredLogs.length === 0 ? (
            <div className="workflow-log-empty">Waiting for workflow logs...</div>
          ) : (
            filteredLogs.map((log) => (
              <div key={log.id} className={`workflow-log-line level-${log.level}`}>
                <span className="log-time">{new Date(log.created_at).toLocaleTimeString()}</span>
                <span className="log-agent">[{log.agent_name}]</span>
                <span className="log-msg">{log.message}</span>
              </div>
            ))
          )}
          <div ref={logsEndRef} />
        </div>
      </section>

      {/* Consolidated Generated Outputs on the Same Screen */}
      {activeRun && <WorkflowOutputsTabs run={activeRun} />}
    </div>
  )
}
