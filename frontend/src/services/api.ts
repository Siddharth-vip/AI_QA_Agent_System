import type {
  AgentDefinition,
  DashboardSummary,
  QAProject,
  SystemHealth,
  TargetEnvironment,
  WorkflowRunDetail,
  WorkflowRunSummary,
} from '../types'

async function requestJson<T>(url: string, init?: RequestInit): Promise<T> {
  const response = await fetch(url, init)
  if (!response.ok) {
    let message = `Request failed (${response.status})`
    try {
      const data = await response.json()
      if (data?.detail) {
        message = typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)
      }
    } catch {
      // keep fallback message
    }
    throw new Error(message)
  }
  if (response.status === 204) {
    return undefined as T
  }
  return (await response.json()) as T
}

export function artifactUrl(relPath: string | null | undefined): string | null {
  if (!relPath) return null
  const normalized = relPath.replace(/\\/g, '/').replace(/^\/+/, '')
  if (normalized.startsWith('test-results/')) {
    return `/artifacts/test-results/${normalized.slice('test-results/'.length)}`
  }
  if (normalized.startsWith('reports/')) {
    return `/artifacts/reports/${normalized.slice('reports/'.length)}`
  }
  if (normalized.startsWith('requirements/')) {
    return `/artifacts/requirements/${normalized.slice('requirements/'.length)}`
  }
  return `/artifacts/${normalized}`
}

export const api = {
  getHealth: () => requestJson<SystemHealth>('/api/health'),
  getAgents: () => requestJson<{ agents_dir: string; agents: AgentDefinition[] }>('/api/agents'),
  getExistingArtifacts: () =>
    requestJson<{
      requirements: string[]
      test_cases: string[]
      test_scripts: string[]
      execution_archives: string[]
      reports: string[]
    }>('/api/artifacts'),
  getDashboardSummary: () => requestJson<DashboardSummary>('/api/dashboard/summary'),

  listEnvironments: () => requestJson<TargetEnvironment[]>('/api/environments'),
  createEnvironment: (payload: {
    name: string
    base_url: string
    description: string
    is_default: boolean
  }) =>
    requestJson<TargetEnvironment>('/api/environments', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  deleteEnvironment: (envId: string) =>
    requestJson<void>(`/api/environments/${envId}`, { method: 'DELETE' }),

  listProjects: async (): Promise<QAProject[]> => {
    const rows = await requestJson<
      {
        id: string
        name: string
        description: string
        input_source: 'url' | 'document' | 'both'
        application_url?: string | null
        environment_id?: string | null
        document_name?: string | null
        document_size?: number | null
        created_at: string
      }[]
    >('/api/projects')

    return rows.map((p) => ({
      id: p.id,
      name: p.name,
      description: p.description,
      inputSource: p.input_source,
      applicationUrl: p.application_url ?? undefined,
      environmentId: p.environment_id ?? undefined,
      document:
        p.document_name != null
          ? { name: p.document_name, size: p.document_size ?? 0 }
          : undefined,
      createdAt: p.created_at,
    }))
  },

  createProject: async (formData: FormData): Promise<QAProject> => {
    const p = await requestJson<{
      id: string
      name: string
      description: string
      input_source: 'url' | 'document' | 'both'
      application_url?: string | null
      environment_id?: string | null
      document_name?: string | null
      document_size?: number | null
      created_at: string
    }>('/api/projects', { method: 'POST', body: formData })

    return {
      id: p.id,
      name: p.name,
      description: p.description,
      inputSource: p.input_source,
      applicationUrl: p.application_url ?? undefined,
      environmentId: p.environment_id ?? undefined,
      document:
        p.document_name != null
          ? { name: p.document_name, size: p.document_size ?? 0 }
          : undefined,
      createdAt: p.created_at,
    }
  },

  listWorkflows: () => requestJson<WorkflowRunSummary[]>('/api/workflows'),
  getWorkflow: (runId: string) => requestJson<WorkflowRunDetail>(`/api/workflows/${runId}`),
  startWorkflow: (formData: FormData) =>
    requestJson<WorkflowRunDetail>('/api/workflows', { method: 'POST', body: formData }),
  resumeWorkflow: (runId: string, payload: { application_url?: string; environment_id?: string }) =>
    requestJson<WorkflowRunDetail>(`/api/workflows/${runId}/resume`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    }),
  regenerateScripts: (runId: string) =>
    requestJson<WorkflowRunDetail>(`/api/workflows/${runId}/regenerate-scripts`, {
      method: 'POST',
    }),
}

export function connectWorkflowStream(
  runId: string,
  onEvent: (event: { type: string; run_id: string; payload: Record<string, unknown> }) => void,
): WebSocket {
  const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:'
  const ws = new WebSocket(`${protocol}//${window.location.host}/ws/workflows/${runId}`)
  ws.onmessage = (msg) => {
    try {
      const parsed = JSON.parse(msg.data)
      onEvent(parsed)
    } catch {
      // ignore malformed messages
    }
  }
  return ws
}
