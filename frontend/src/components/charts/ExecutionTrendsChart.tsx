import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'
import { demoExecutionTrends } from '../../services/dashboardDemoData'
import { PanelHeader } from '../common/PanelHeader'

const series = [
  { key: 'passed', label: 'Passed', color: '#596fe2' },
  { key: 'failed', label: 'Failed', color: '#f07474' },
  { key: 'skipped', label: 'Skipped', color: '#f5b84b' },
] as const

export function ExecutionTrendsChart() {
  return (
    <section className="panel" aria-labelledby="execution-trends-title">
      <PanelHeader
        title="Test Execution Trends"
        description="Daily test outcomes · Demo data"
        action={
          <button className="chart-period" type="button" aria-label="Chart period: last 7 days">
            Last 7 days
          </button>
        }
      />
      <div className="chart-wrap">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart data={demoExecutionTrends} margin={{ top: 8, right: 7, left: -18, bottom: 0 }}>
            <CartesianGrid stroke="#edf0f5" strokeDasharray="3 4" vertical={false} />
            <XAxis
              dataKey="day"
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#9aa4b4', fontSize: 10 }}
              dy={8}
            />
            <YAxis
              axisLine={false}
              tickLine={false}
              tick={{ fill: '#9aa4b4', fontSize: 10 }}
              width={38}
            />
            <Tooltip
              contentStyle={{
                border: '1px solid #e8ebf2',
                borderRadius: 9,
                boxShadow: '0 8px 24px rgba(31,45,75,.09)',
                fontSize: 11,
              }}
              labelStyle={{ color: '#344158', fontWeight: 700 }}
            />
            {series.map((item) => (
              <Line
                key={item.key}
                type="monotone"
                dataKey={item.key}
                name={item.label}
                stroke={item.color}
                strokeWidth={2.5}
                dot={false}
                activeDot={{ r: 4, strokeWidth: 0 }}
              />
            ))}
          </LineChart>
        </ResponsiveContainer>
      </div>
      <div className="chart-legend" aria-label="Chart legend">
        {series.map((item) => (
          <span className="legend-item" key={item.key}>
            <span className="legend-dot" style={{ backgroundColor: item.color }} />
            {item.label}
          </span>
        ))}
      </div>
    </section>
  )
}
