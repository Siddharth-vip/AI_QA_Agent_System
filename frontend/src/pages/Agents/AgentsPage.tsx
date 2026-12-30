import { useEffect, useState } from 'react'
import { Bot, Server, Sparkles } from 'lucide-react'
import { PageIntro } from '../../components/common/PageIntro'
import { api } from '../../services/api'
import type { AgentDefinition, SystemHealth } from '../../types'

export function AgentsPage() {
  const [agentsDir, setAgentsDir] = useState('.github/agents')
  const [agents, setAgents] = useState<AgentDefinition[]>([])
  const [health, setHealth] = useState<SystemHealth | null>(null)
  const [selected, setSelected] = useState<AgentDefinition | null>(null)
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([api.getAgents(), api.getHealth()])
      .then(([agentsRes, healthRes]) => {
        setAgentsDir(agentsRes.agents_dir)
        setAgents(agentsRes.agents)
        setSelected(agentsRes.agents[0] ?? null)
        setHealth(healthRes)
      })
      .catch((err) => setError(err instanceof Error ? err.message : 'Unable to load agent definitions.'))
  }, [])

  return (
    <>
      <PageIntro
        title="AI QA Agents & MCP Tools"
        description={`Loaded directly from ${agentsDir} and exposed through the unified MCP server.`}
      />

      {error && <div className="workflow-error-box" role="alert"><p>{error}</p></div>}

      <div className="agents-layout">
        <div className="agents-list-col">
          <section className="panel">
            <h3 className="panel-section-title">Existing Agent Definitions</h3>
            <div className="agent-cards-stack">
              {agents.map((agent) => (
                <button
                  key={agent.filename}
                  type="button"
                  className={`agent-def-card${selected?.filename === agent.filename ? ' active' : ''}`}
                  onClick={() => setSelected(agent)}
                >
                  <span className="agent-def-icon"><Bot size={18} /></span>
                  <span className="agent-def-copy">
                    <strong>{agent.title}</strong>
                    <small>{agent.filename}</small>
                    <span>{agent.role}</span>
                  </span>
                </button>
              ))}
            </div>
          </section>

          <section className="panel">
            <h3 className="panel-section-title">
              <Server size={15} /> Unified MCP Server Tools ({health?.mcp_server.tools.length ?? 0})
            </h3>
            <div className="mcp-tools-list">
              {(health?.mcp_server.tools ?? []).map((tool) => (
                <div key={tool.name} className="mcp-tool-item">
                  <code>{tool.name}</code>
                  <p>{tool.description}</p>
                </div>
              ))}
            </div>
          </section>
        </div>

        <section className="panel agent-preview-panel">
          {selected ? (
            <>
              <div className="workflow-toolbar">
                <div className="workflow-logs-title">
                  <Sparkles size={15} />
                  <h3>{selected.title} ({selected.filename})</h3>
                </div>
                <span className="workflow-chip">{selected.char_count} chars</span>
              </div>
              <pre className="workflow-report-pre">{selected.content}</pre>
            </>
          ) : (
            <p className="workflow-empty-hint">Select an agent definition to inspect its instructions.</p>
          )}
        </section>
      </div>
    </>
  )
}
