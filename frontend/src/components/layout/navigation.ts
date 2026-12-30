import {
  Bot,
  Boxes,
  ChartNoAxesCombined,
  CircleHelp,
  Clock3,
  Code2,
  FolderKanban,
  Gauge,
  ListChecks,
  PlayCircle,
  Settings,
  type LucideIcon,
} from 'lucide-react'

export interface NavigationItem {
  label: string
  path: string
  icon: LucideIcon
}

export const primaryNavigation: NavigationItem[] = [
  { label: 'QA Workflow', path: '/workflow', icon: PlayCircle },
  { label: 'Dashboard', path: '/', icon: Gauge },
  { label: 'Projects', path: '/projects', icon: FolderKanban },
  { label: 'AI Agents', path: '/agents', icon: Bot },
  { label: 'Test Cases', path: '/test-cases', icon: ListChecks },
  { label: 'Automation Scripts', path: '/automation', icon: Code2 },
  { label: 'Test Execution', path: '/execution', icon: Boxes },
  { label: 'Reports & Analytics', path: '/reports', icon: ChartNoAxesCombined },
  { label: 'Execution History', path: '/history', icon: Clock3 },
]

export const secondaryNavigation: NavigationItem[] = [
  { label: 'Settings', path: '/settings', icon: Settings },
  { label: 'Help & Support', path: '/help', icon: CircleHelp },
]

export const pageTitles: Record<string, string> = {
  '/': 'Dashboard',
  '/workflow': 'Integrated QA Workflow',
  '/projects': 'Projects',
  '/agents': 'AI Agents & MCP',
  '/test-cases': 'Test Cases',
  '/automation': 'Automation Scripts',
  '/execution': 'Test Execution',
  '/reports': 'Reports & Analytics',
  '/history': 'Execution History',
  '/settings': 'Environments & Settings',
  '/help': 'Help & Support',
}
