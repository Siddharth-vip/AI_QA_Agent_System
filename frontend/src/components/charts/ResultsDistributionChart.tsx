import { Cell, Pie, PieChart, ResponsiveContainer, Tooltip } from 'recharts'
import { demoTestResults } from '../../services/dashboardDemoData'
import { PanelHeader } from '../common/PanelHeader'

const totalResults = demoTestResults.reduce((total, result) => total + result.value, 0)

export function ResultsDistributionChart() {
  return (
    <section className="panel" aria-labelledby="results-distribution-title">
      <PanelHeader
        title="Test Results Distribution"
        description="All recorded outcomes · Demo data"
      />
      <div className="distribution-body">
        <div className="donut-wrap">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={demoTestResults}
                dataKey="value"
                nameKey="name"
                innerRadius="68%"
                outerRadius="88%"
                paddingAngle={3}
                stroke="none"
              >
                {demoTestResults.map((item) => (
                  <Cell key={item.name} fill={item.color} />
                ))}
              </Pie>
              <Tooltip
                contentStyle={{
                  border: '1px solid #e8ebf2',
                  borderRadius: 9,
                  boxShadow: '0 8px 24px rgba(31,45,75,.09)',
                  fontSize: 11,
                }}
              />
            </PieChart>
          </ResponsiveContainer>
        </div>
        <div className="distribution-legend">
          {demoTestResults.map((item) => (
            <div className="distribution-legend-row" key={item.name}>
              <span className="distribution-legend-label">
                <span className="legend-dot" style={{ backgroundColor: item.color }} />
                {item.name}
              </span>
              <span className="distribution-legend-value">
                {Math.round((item.value / totalResults) * 100)}%
              </span>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}
