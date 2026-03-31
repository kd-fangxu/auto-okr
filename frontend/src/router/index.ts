import { createRouter, createWebHashHistory } from 'vue-router'

const routes = [
  {
    path: '/',
    name: 'Dashboard',
    component: () => import('../views/okr/Dashboard.vue'),
  },
  {
    path: '/projects',
    name: 'Projects',
    component: () => import('../views/Projects.vue'),
  },
  {
    path: '/mcp-services',
    name: 'McpServices',
    component: () => import('../views/McpServices.vue'),
  },
  {
    path: '/okr/overview',
    name: 'OkrOverview',
    component: () => import('../views/okr/Dashboard.vue'),
  },
  {
    path: '/okr/reports',
    name: 'OkrReports',
    component: () => import('../views/okr/Reports.vue'),
  },
  {
    path: '/okr/templates',
    name: 'OkrTemplates',
    component: () => import('../views/okr/Templates.vue'),
  },
  {
    path: '/okr/tasks',
    name: 'OkrTasks',
    component: () => import('../views/okr/Tasks.vue'),
  },
  {
    path: '/okr/jira',
    name: 'OkrJira',
    component: () => import('../views/okr/JiraBoard.vue'),
  },
  {
    path: '/ai/pipelines',
    name: 'AiPipelines',
    component: () => import('../views/ai/ComingSoon.vue'),
  },
  {
    path: '/ai/monitoring',
    name: 'AiMonitoring',
    component: () => import('../views/ai/ComingSoon.vue'),
  },
  {
    path: '/skills',
    name: 'Skills',
    component: () => import('../views/ai/ComingSoon.vue'),
  },
  {
    path: '/settings',
    name: 'Settings',
    component: () => import('../views/Settings.vue'),
  },
  {
    path: '/help',
    name: 'Help',
    component: () => import('../views/Help.vue'),
  },
]

const router = createRouter({
  history: createWebHashHistory(),
  routes,
})

export default router