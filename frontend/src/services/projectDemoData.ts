import type { QAProject } from '../types'

export const demoProjects: QAProject[] = [
  {
    id: 'demo-customer-portal',
    name: 'Customer Portal',
    description: 'Customer account and self-service experience.',
    inputSource: 'url',
    applicationUrl: 'https://portal.example.com',
    createdAt: '2026-10-08T09:00:00.000Z',
    demo: true,
  },
  {
    id: 'demo-payments-api',
    name: 'Payments API',
    description: 'Payment processing service and API.',
    inputSource: 'document',
    document: { name: 'payments-requirements.pdf', size: 842752 },
    createdAt: '2026-09-21T09:00:00.000Z',
    demo: true,
  },
]
