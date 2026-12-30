export interface DashboardStat {
  label: string
  value: string
  trend: string
  helper: string
  tone: 'blue' | 'violet' | 'cyan' | 'green'
  icon: 'projects' | 'cases' | 'executions' | 'passRate'
}

export interface ExecutionTrendPoint {
  day: string
  passed: number
  failed: number
  skipped: number
}

export interface TestResultSlice {
  name: string
  value: number
  color: string
}

export interface TestExecution {
  id: string
  projectName: string
  suiteName: string
  total: number
  passed: number
  failed: number
  status: 'Completed' | 'Needs review'
  executedAt: string
}

export interface QuickActionItem {
  title: string
  description: string
  href: string
  tone: 'blue' | 'violet' | 'cyan' | 'green'
  icon: 'project' | 'cases' | 'automation' | 'play'
}

export type ProjectInputSource = 'url' | 'document' | 'both'

export interface ProjectDocument {
  name: string
  size: number
}

export interface QAProject {
  id: string
  name: string
  description: string
  inputSource: ProjectInputSource
  applicationUrl?: string
  environmentId?: string
  document?: ProjectDocument
  createdAt: string
  demo?: boolean
}

export interface TargetEnvironment {
  id: string
  name: string
  base_url: string
  description: string
  is_default: boolean
  created_at: string
}

export interface WorkflowStage {
  id: string
  stage_number: number
  stage_key: string
  title: string
  agent_name: string
  status: 'pending' | 'running' | 'completed' | 'awaiting_url' | 'failed' | 'skipped'
  progress_pct: number
  summary_json: Record<string, unknown> | null
  error_message: string | null
  started_at: string | null
  finished_at: string | null
}

export interface WorkflowLog {
  id: number
  stage_key: string
  agent_name: string
  level: 'info' | 'warning' | 'error' | 'success'
  message: string
  created_at: string
}

export interface GeneratedTestCase {
  id: string
  tc_id: string
  module: string
  scenario: string
  description: string
  preconditions: string
  steps: string
  test_data: string
  expected_result: string
  priority: string
  test_type: string
  source: string
  artifact_path: string | null
}

export interface AutomationScript {
  id: string
  file_path: string
  file_role: 'page_object' | 'test_data' | 'spec' | 'manual_only'
  mapped_tc_ids: string[]
  typecheck_passed: boolean | null
  content: string
  created_at: string
}

export interface TestOutcome {
  tc_id: string | null
  title: string
  project_name: string
  status: 'passed' | 'failed' | 'skipped' | 'flaky'
  raw_status: string
  retries: number
  duration_ms: number
  file: string
  line: number | null
  error_message: string | null
  attachments: { name: string; contentType: string; path: string }[]
}

export interface ExecutionResult {
  id: string
  qa_execution_id: string
  total: number
  passed: number
  failed: number
  skipped: number
  flaky: number
  pass_rate: number
  duration_seconds: number | null
  exit_code: number | null
  results_json_path: string | null
  html_report_path: string | null
  evidence_files: string[]
  test_outcomes: TestOutcome[]
  created_at: string
}

export interface QAReport {
  id: string
  analysis_report_path: string | null
  consolidated_json_path: string | null
  consolidated_md_path: string | null
  analysis_markdown: string
  consolidated_markdown: string
  consolidated_json: Record<string, unknown> | null
  created_at: string
}

export interface WorkflowRunSummary {
  id: string
  run_code: string
  project_id: string | null
  title: string
  testing_mode: 'url' | 'document' | 'both'
  status: 'queued' | 'running' | 'awaiting_url' | 'completed' | 'partially_completed' | 'failed'
  current_stage: number
  application_url: string | null
  environment_id: string | null
  requirements_filename: string | null
  target_scope: string
  qa_execution_id: string | null
  error_message: string | null
  started_at: string | null
  finished_at: string | null
  created_at: string
}

export interface WorkflowRunDetail extends WorkflowRunSummary {
  extracted_context_json: Record<string, unknown> | null
  stages: WorkflowStage[]
  logs: WorkflowLog[]
  test_cases: GeneratedTestCase[]
  scripts: AutomationScript[]
  execution_result: ExecutionResult | null
  qa_report: QAReport | null
}

export interface SystemHealth {
  status: string
  database: { connected: boolean; error: string | null }
  llm: { provider: string; model: string; reachable: boolean; available_models?: string[]; error?: string }
  mcp_server: { connected: boolean; tools: { name: string; description: string }[]; error: string | null }
}

export interface AgentDefinition {
  filename: string
  title: string
  role: string
  content: string
  char_count: number
}

export interface DashboardSummary {
  total_projects: number
  total_runs: number
  total_test_cases: number
  total_executions: number
  overall_pass_rate: number
  recent_runs: WorkflowRunSummary[]
  trends: ExecutionTrendPoint[]
  distribution: TestResultSlice[]
}
