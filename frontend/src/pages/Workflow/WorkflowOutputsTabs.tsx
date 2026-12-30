import { useState } from 'react'
import {
  AlertTriangle,
  CheckCircle2,
  Code2,
  Download,
  ExternalLink,
  FileCode2,
  FileText,
  FlaskConical,
  Globe,
  ListChecks,
  XCircle,
} from 'lucide-react'
import { artifactUrl } from '../../services/api'
import type { WorkflowRunDetail } from '../../types'

type OutputTab = 'context' | 'testCases' | 'scripts' | 'execution' | 'report'

interface WorkflowOutputsTabsProps {
  run: WorkflowRunDetail
}

function downloadTextFile(filename: string, content: string, mime = 'text/plain;charset=utf-8') {
  const blob = new Blob([content], { type: mime })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  link.click()
  URL.revokeObjectURL(url)
}

function contextItemText(value: unknown): string {
  if (typeof value === 'string') return value
  if (value !== null && typeof value === 'object') {
    if ('description' in value && typeof value.description === 'string') return value.description
    return JSON.stringify(value)
  }
  return String(value ?? '')
}

export function WorkflowOutputsTabs({ run }: WorkflowOutputsTabsProps) {
  const [activeTab, setActiveTab] = useState<OutputTab>('context')
  const [tcFilter, setTcFilter] = useState<string>('all')
  const [selectedScriptIndex, setSelectedScriptIndex] = useState<number>(0)
  const [reportView, setReportView] = useState<'consolidated' | 'analysis' | 'json'>('consolidated')

  const context = (run.extracted_context_json ?? {}) as Record<string, unknown>
  const appObs = (context.application_observation ?? null) as Record<string, unknown> | null
  const docExt = (context.document_extraction ?? null) as Record<string, unknown> | null
  const modules = Array.isArray(context.modules) ? (context.modules as string[]) : []
  const requirements: unknown[] = Array.isArray(context.functional_requirements)
    ? context.functional_requirements
    : []
  const discrepancies: unknown[] = Array.isArray(context.discrepancies) ? context.discrepancies : []
  const gaps = Array.isArray(context.gaps) ? (context.gaps as { issue?: string; impact?: string }[]) : []

  const filteredTestCases = run.test_cases.filter((tc) => {
    if (tcFilter === 'all') return true
    return tc.test_type.toLowerCase().includes(tcFilter)
  })

  const selectedScript = run.scripts[selectedScriptIndex] ?? run.scripts[0]
  const htmlReportHref = artifactUrl(run.execution_result?.html_report_path)
  const screenshotHref = artifactUrl(
    typeof appObs?.screenshot_path === 'string' ? appObs.screenshot_path : null,
  )

  return (
    <section className="panel workflow-outputs-panel" aria-label="Generated QA outputs">
      <div className="workflow-tabs-bar" role="tablist" aria-label="Workflow output sections">
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'context'}
          className={`workflow-tab${activeTab === 'context' ? ' active' : ''}`}
          onClick={() => setActiveTab('context')}
        >
          <Globe size={14} /> Inputs & Inspection
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'testCases'}
          className={`workflow-tab${activeTab === 'testCases' ? ' active' : ''}`}
          onClick={() => setActiveTab('testCases')}
        >
          <ListChecks size={14} /> Test Cases ({run.test_cases.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'scripts'}
          className={`workflow-tab${activeTab === 'scripts' ? ' active' : ''}`}
          onClick={() => setActiveTab('scripts')}
        >
          <Code2 size={14} /> Playwright Scripts ({run.scripts.length})
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'execution'}
          className={`workflow-tab${activeTab === 'execution' ? ' active' : ''}`}
          onClick={() => setActiveTab('execution')}
        >
          <FlaskConical size={14} /> Execution Results
          {run.execution_result ? ` (${run.execution_result.passed}/${run.execution_result.total})` : ''}
        </button>
        <button
          type="button"
          role="tab"
          aria-selected={activeTab === 'report'}
          className={`workflow-tab${activeTab === 'report' ? ' active' : ''}`}
          onClick={() => setActiveTab('report')}
        >
          <FileText size={14} /> Analysis & QA Report
        </button>
      </div>

      <div className="workflow-tab-body">
        {activeTab === 'context' && (
          <div className="workflow-tab-section">
            {!run.extracted_context_json ? (
              <p className="workflow-empty-hint">
                Stage 1 is inspecting the target application and/or extracting requirements...
              </p>
            ) : (
              <div className="workflow-context-grid">
                <div className="workflow-subcard">
                  <h4>Extracted Summary & Modules</h4>
                  <p className="workflow-summary-copy">
                    {typeof context.summary === 'string' ? context.summary : 'No summary available.'}
                  </p>
                  {modules.length > 0 && (
                    <div className="workflow-chip-row">
                      {modules.map((m) => (
                        <span key={m} className="workflow-chip">{m}</span>
                      ))}
                    </div>
                  )}
                  {requirements.length > 0 && (
                    <>
                      <h5>Identified Requirements / Flows</h5>
                      <ul className="workflow-bullet-list">
                        {requirements.map((item, idx) => (
                          <li key={idx}>{contextItemText(item)}</li>
                        ))}
                      </ul>
                    </>
                  )}
                  {discrepancies.length > 0 && (
                    <>
                      <h5>Requirement vs App Discrepancies</h5>
                      <ul className="workflow-bullet-list warning">
                        {discrepancies.map((item, idx) => (
                          <li key={idx}>{contextItemText(item)}</li>
                        ))}
                      </ul>
                    </>
                  )}
                  {gaps.length > 0 && (
                    <>
                      <h5>Ambiguous or Missing Requirements</h5>
                      <ul className="workflow-bullet-list">
                        {gaps.map((g, idx) => (
                          <li key={idx}>
                            <strong>{g.issue ?? 'Gap'}:</strong> {g.impact ?? 'Requires clarification'}
                          </li>
                        ))}
                      </ul>
                    </>
                  )}
                </div>

                <div className="workflow-subcard">
                  <h4>Live Observation & Document Excerpt</h4>
                  {appObs ? (
                    <div className="workflow-obs-meta">
                      <div><span>Title:</span> <strong>{String(appObs.title ?? 'N/A')}</strong></div>
                      <div><span>Final URL:</span> <code>{String(appObs.final_url ?? run.application_url ?? '')}</code></div>
                      <div><span>HTTP Status:</span> <strong>{String(appObs.http_status ?? 'N/A')}</strong></div>
                      <div>
                        <span>Observed Elements:</span>{' '}
                        {Array.isArray(appObs.inputs) ? appObs.inputs.length : 0} inputs,{' '}
                        {Array.isArray(appObs.buttons) ? appObs.buttons.length : 0} buttons,{' '}
                        {Array.isArray(appObs.links) ? appObs.links.length : 0} links
                      </div>
                      {screenshotHref && (
                        <div className="workflow-screenshot-wrap">
                          <img src={screenshotHref} alt="Inspected application landing view" />
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="workflow-empty-hint">No live application URL inspected yet.</p>
                  )}

                  {docExt && typeof docExt.excerpt === 'string' && docExt.excerpt && (
                    <div className="workflow-doc-excerpt">
                      <h5>Document Excerpt ({String(docExt.file_name ?? run.requirements_filename ?? '')})</h5>
                      <pre>{docExt.excerpt}</pre>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}

        {activeTab === 'testCases' && (
          <div className="workflow-tab-section">
            <div className="workflow-toolbar">
              <div className="workflow-filter-pills">
                {(['all', 'positive', 'negative', 'boundary', 'functional'] as const).map((kind) => (
                  <button
                    key={kind}
                    type="button"
                    className={`workflow-filter-pill${tcFilter === kind ? ' active' : ''}`}
                    onClick={() => setTcFilter(kind)}
                  >
                    {kind === 'all' ? `All (${run.test_cases.length})` : kind}
                  </button>
                ))}
              </div>
              {run.test_cases[0]?.artifact_path && (
                <span className="workflow-artifact-tag">{run.test_cases[0].artifact_path}</span>
              )}
            </div>

            {filteredTestCases.length === 0 ? (
              <p className="workflow-empty-hint">No test cases generated yet for this filter.</p>
            ) : (
              <div className="table-scroll">
                <table className="execution-table workflow-tc-table">
                  <thead>
                    <tr>
                      <th>ID</th>
                      <th>Module</th>
                      <th>Scenario</th>
                      <th>Steps & Test Data</th>
                      <th>Expected Result</th>
                      <th>Type</th>
                      <th>Priority</th>
                    </tr>
                  </thead>
                  <tbody>
                    {filteredTestCases.map((tc) => (
                      <tr key={tc.id}>
                        <td><span className="execution-id">{tc.tc_id}</span></td>
                        <td>{tc.module}</td>
                        <td>
                          <div className="table-primary">{tc.scenario}</div>
                          <div className="workflow-cell-sub">{tc.description}</div>
                        </td>
                        <td>
                          <div className="workflow-cell-wrap">{tc.steps}</div>
                          {tc.test_data && <div className="workflow-cell-sub">Data: {tc.test_data}</div>}
                        </td>
                        <td><div className="workflow-cell-wrap">{tc.expected_result}</div></td>
                        <td><span className="workflow-chip">{tc.test_type}</span></td>
                        <td><span className={`priority-badge ${tc.priority.toLowerCase()}`}>{tc.priority}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        )}

        {activeTab === 'scripts' && (
          <div className="workflow-tab-section">
            {run.scripts.length === 0 ? (
              <p className="workflow-empty-hint">Playwright TypeScript scripts have not been generated yet.</p>
            ) : (
              <>
                <div className="workflow-toolbar">
                  <div className="workflow-filter-pills">
                    {run.scripts.map((script, idx) => (
                      <button
                        key={script.id}
                        type="button"
                        className={`workflow-filter-pill${selectedScriptIndex === idx ? ' active' : ''}`}
                        onClick={() => setSelectedScriptIndex(idx)}
                      >
                        <FileCode2 size={13} /> {script.file_path.split('/').pop()}
                      </button>
                    ))}
                  </div>
                  {selectedScript && (
                    <span className={`status-pill ${selectedScript.typecheck_passed ? 'success' : 'warning'}`}>
                      {selectedScript.typecheck_passed ? 'tsc --noEmit passed' : 'Typecheck pending/failed'}
                    </span>
                  )}
                </div>

                {selectedScript && (
                  <div className="workflow-code-card">
                    <div className="workflow-code-header">
                      <span>{selectedScript.file_path}</span>
                      <div className="workflow-chip-row">
                        {selectedScript.mapped_tc_ids.map((id) => (
                          <span key={id} className="workflow-chip">{id}</span>
                        ))}
                      </div>
                    </div>
                    <pre className="workflow-code-block">{selectedScript.content}</pre>
                  </div>
                )}
              </>
            )}
          </div>
        )}

        {activeTab === 'execution' && (
          <div className="workflow-tab-section">
            {!run.execution_result ? (
              <p className="workflow-empty-hint">
                {run.status === 'awaiting_url'
                  ? 'Execution is paused until you provide an Application URL or select a configured environment.'
                  : 'Execution has not completed yet.'}
              </p>
            ) : (
              <>
                <div className="workflow-exec-summary-bar">
                  <div className="workflow-metric-pill"><span>Execution ID</span><strong>{run.execution_result.qa_execution_id}</strong></div>
                  <div className="workflow-metric-pill"><span>Total</span><strong>{run.execution_result.total}</strong></div>
                  <div className="workflow-metric-pill passed"><span>Passed</span><strong>{run.execution_result.passed}</strong></div>
                  <div className="workflow-metric-pill failed"><span>Failed</span><strong>{run.execution_result.failed}</strong></div>
                  <div className="workflow-metric-pill"><span>Skipped</span><strong>{run.execution_result.skipped}</strong></div>
                  <div className="workflow-metric-pill"><span>Pass Rate</span><strong>{run.execution_result.pass_rate}%</strong></div>
                  <div className="workflow-metric-pill"><span>Duration</span><strong>{run.execution_result.duration_seconds ?? 0}s</strong></div>
                  {htmlReportHref && (
                    <a className="project-secondary-button" href={htmlReportHref} target="_blank" rel="noreferrer">
                      <ExternalLink size={14} /> Open Playwright HTML Report
                    </a>
                  )}
                </div>

                <div className="table-scroll">
                  <table className="execution-table workflow-tc-table">
                    <thead>
                      <tr>
                        <th>TC ID</th>
                        <th>Test Title</th>
                        <th>Status</th>
                        <th>Duration</th>
                        <th>Actual Error / Evidence</th>
                      </tr>
                    </thead>
                    <tbody>
                      {run.execution_result.test_outcomes.map((item, idx) => (
                        <tr key={idx}>
                          <td><span className="execution-id">{item.tc_id ?? 'UNMAPPED'}</span></td>
                          <td><div className="table-primary">{item.title}</div></td>
                          <td>
                            <span className={`status-pill ${item.status === 'passed' ? 'success' : 'warning'}`}>
                              {item.status === 'passed' ? <CheckCircle2 size={12} /> : item.status === 'failed' ? <XCircle size={12} /> : <AlertTriangle size={12} />}
                              {item.status}
                            </span>
                          </td>
                          <td>{item.duration_ms} ms</td>
                          <td>
                            <div className="workflow-cell-wrap">
                              {item.error_message || 'Passed without errors'}
                            </div>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>

                {run.execution_result.evidence_files.length > 0 && (
                  <div className="workflow-evidence-list">
                    <h5>Preserved Execution Evidence</h5>
                    <div className="workflow-chip-row">
                      {run.execution_result.evidence_files.map((path) => {
                        const href = artifactUrl(path)
                        return href ? (
                          <a key={path} href={href} target="_blank" rel="noreferrer" className="workflow-evidence-link">
                            {path} <ExternalLink size={11} />
                          </a>
                        ) : (
                          <span key={path} className="workflow-chip">{path}</span>
                        )
                      })}
                    </div>
                  </div>
                )}
              </>
            )}
          </div>
        )}

        {activeTab === 'report' && (
          <div className="workflow-tab-section">
            {!run.qa_report ? (
              <p className="workflow-empty-hint">Consolidated QA report will appear once Stage 6 finishes.</p>
            ) : (
              <>
                <div className="workflow-toolbar">
                  <div className="workflow-filter-pills">
                    <button
                      type="button"
                      className={`workflow-filter-pill${reportView === 'consolidated' ? ' active' : ''}`}
                      onClick={() => setReportView('consolidated')}
                    >
                      Consolidated QA Report
                    </button>
                    <button
                      type="button"
                      className={`workflow-filter-pill${reportView === 'analysis' ? ' active' : ''}`}
                      onClick={() => setReportView('analysis')}
                    >
                      Detailed Analysis Report
                    </button>
                    <button
                      type="button"
                      className={`workflow-filter-pill${reportView === 'json' ? ' active' : ''}`}
                      onClick={() => setReportView('json')}
                    >
                      Consolidated JSON
                    </button>
                  </div>
                  <div className="workflow-download-actions">
                    <button
                      type="button"
                      className="project-secondary-button"
                      onClick={() =>
                        downloadTextFile(
                          `${run.qa_execution_id || run.run_code}_QA_Consolidated_Report.md`,
                          run.qa_report!.consolidated_markdown,
                          'text/markdown;charset=utf-8',
                        )
                      }
                    >
                      <Download size={14} /> Markdown
                    </button>
                    <button
                      type="button"
                      className="project-secondary-button"
                      onClick={() =>
                        downloadTextFile(
                          `${run.qa_execution_id || run.run_code}_QA_Consolidated_Results.json`,
                          JSON.stringify(run.qa_report!.consolidated_json, null, 2),
                          'application/json;charset=utf-8',
                        )
                      }
                    >
                      <Download size={14} /> JSON
                    </button>
                  </div>
                </div>

                <pre className="workflow-report-pre">
                  {reportView === 'consolidated'
                    ? run.qa_report.consolidated_markdown
                    : reportView === 'analysis'
                      ? run.qa_report.analysis_markdown
                      : JSON.stringify(run.qa_report.consolidated_json, null, 2)}
                </pre>
              </>
            )}
          </div>
        )}
      </div>
    </section>
  )
}
