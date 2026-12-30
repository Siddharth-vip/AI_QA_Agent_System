import type {
  DashboardStat,
  ExecutionTrendPoint,
  QuickActionItem,
  TestExecution,
  TestResultSlice,
} from '../types'

// Clearly labeled sample values; replace this module with API-backed data later.
export const demoDashboardStats: DashboardStat[] = [
  {
    label: 'Total Projects',
    value: '12',
    trend: '+2.4%',
    helper: 'vs. last month',
    tone: 'blue',
    icon: 'projects',
  },
  {
    label: 'Total Test Cases',
    value: '1,284',
    trend: '+8.2%',
    helper: 'vs. last month',
    tone: 'violet',
    icon: 'cases',
  },
  {
    label: 'Total Executions',
    value: '346',
    trend: '+12.6%',
    helper: 'vs. last month',
    tone: 'cyan',
    icon: 'executions',
  },
  {
    label: 'Overall Pass Rate',
    value: '94.8%',
    trend: '+3.1%',
    helper: 'vs. last month',
    tone: 'green',
    icon: 'passRate',
  },
]

export const demoExecutionTrends: ExecutionTrendPoint[] = [
  { day: 'Mon', passed: 184, failed: 19, skipped: 8 },
  { day: 'Tue', passed: 212, failed: 14, skipped: 11 },
  { day: 'Wed', passed: 198, failed: 24, skipped: 7 },
  { day: 'Thu', passed: 246, failed: 16, skipped: 12 },
  { day: 'Fri', passed: 228, failed: 11, skipped: 9 },
  { day: 'Sat', passed: 271, failed: 18, skipped: 6 },
  { day: 'Sun', passed: 294, failed: 12, skipped: 10 },
]

export const demoTestResults: TestResultSlice[] = [
  { name: 'Passed', value: 1248, color: '#596fe2' },
  { name: 'Failed', value: 86, color: '#f07474' },
  { name: 'Skipped', value: 42, color: '#f5b84b' },
  { name: 'Blocked', value: 18, color: '#a7b0c1' },
]

export const demoRecentExecutions: TestExecution[] = [
  {
    id: 'DEMO-EX-1048',
    projectName: 'Customer Portal',
    suiteName: 'Regression Suite',
    total: 128,
    passed: 123,
    failed: 5,
    status: 'Needs review',
    executedAt: 'Today, 10:42 AM',
  },
  {
    id: 'DEMO-EX-1047',
    projectName: 'Payments API',
    suiteName: 'API Smoke Tests',
    total: 64,
    passed: 64,
    failed: 0,
    status: 'Completed',
    executedAt: 'Today, 09:18 AM',
  },
  {
    id: 'DEMO-EX-1046',
    projectName: 'Mobile Banking',
    suiteName: 'Android UI Suite',
    total: 92,
    passed: 89,
    failed: 3,
    status: 'Needs review',
    executedAt: 'Yesterday, 04:36 PM',
  },
  {
    id: 'DEMO-EX-1045',
    projectName: 'Customer Portal',
    suiteName: 'Login & Access',
    total: 36,
    passed: 36,
    failed: 0,
    status: 'Completed',
    executedAt: 'Yesterday, 02:10 PM',
  },
]

export const quickActions: QuickActionItem[] = [
  {
    title: 'Create New Project',
    description: 'Set up a project workspace',
    href: '/projects/new',
    tone: 'blue',
    icon: 'project',
  },
  {
    title: 'Generate Test Cases',
    description: 'Turn requirements into tests',
    href: '/workflow',
    tone: 'violet',
    icon: 'cases',
  },
  {
    title: 'Generate Automation',
    description: 'Build scripts with AI agents',
    href: '/workflow',
    tone: 'cyan',
    icon: 'automation',
  },
  {
    title: 'Start QA Workflow',
    description: 'Run the full 6-stage pipeline',
    href: '/workflow',
    tone: 'green',
    icon: 'play',
  },
]
