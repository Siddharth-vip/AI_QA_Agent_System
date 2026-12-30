import { createContext } from 'react'
import type { QAProject } from '../types'

export interface ProjectsContextValue {
  projects: QAProject[]
  addProject: (project: QAProject) => void
}

export const ProjectsContext = createContext<ProjectsContextValue | null>(null)
