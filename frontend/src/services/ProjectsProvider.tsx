import { useEffect, useState, type ReactNode } from 'react'
import type { QAProject } from '../types'
import { api } from '../services/api'
import { ProjectsContext } from './projectsContext'

export function ProjectsProvider({ children }: { children: ReactNode }) {
  const [projects, setProjects] = useState<QAProject[]>([])

  useEffect(() => {
    api.listProjects().then(setProjects).catch(() => {})
  }, [])

  function addProject(project: QAProject) {
    setProjects((currentProjects) => [project, ...currentProjects.filter((p) => p.id !== project.id)])
  }

  return (
    <ProjectsContext.Provider value={{ projects, addProject }}>
      {children}
    </ProjectsContext.Provider>
  )
}
