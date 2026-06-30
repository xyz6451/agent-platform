const BASE = '/api'

async function request<T>(url: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(err.detail || `HTTP ${res.status}`)
  }
  if (res.status === 204) return undefined as T
  return res.json()
}

export interface Agent {
  id: string
  name: string
  description: string
  system_prompt: string
  tool_ids: string[]
  llm_provider: string
  llm_model: string
  max_iterations: number
  created_at: string
  updated_at: string
}

export interface AgentCreate {
  name: string
  description?: string
  system_prompt?: string
  tool_ids?: string[]
  llm_provider?: string
  llm_model?: string
  max_iterations?: number
}

export interface Session {
  id: string
  agent_id: string
  title: string
  status: string
  created_at: string
  updated_at: string
}

export interface Message {
  id: string
  session_id: string
  role: string
  content: string
  tool_calls: object | null
  created_at: string
}

export interface ToolInfo {
  name: string
  description: string
  parameters: object | null
  is_builtin: boolean
}

export interface ChatEvent {
  type: string
  content?: string
  tool_name?: string
  tool_args?: object
  success?: boolean
  duration_ms?: number
}

export const api = {
  listAgents: () => request<{ agents: Agent[]; total: number }>('/agents'),
  createAgent: (data: AgentCreate) =>
    request<Agent>('/agents', { method: 'POST', body: JSON.stringify(data) }),
  getAgent: (id: string) => request<Agent>(`/agents/${id}`),
  updateAgent: (id: string, data: Partial<AgentCreate>) =>
    request<Agent>(`/agents/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
  deleteAgent: (id: string) => request<void>(`/agents/${id}`, { method: 'DELETE' }),

  listSessions: (agentId?: string) =>
    request<{ sessions: Session[]; total: number }>(`/sessions${agentId ? `?agent_id=${agentId}` : ''}`),
  getSession: (id: string) => request<Session>(`/sessions/${id}`),
  getMessages: (sessionId: string) => request<Message[]>(`/sessions/${sessionId}/messages`),
  deleteSession: (id: string) => request<void>(`/sessions/${id}`, { method: 'DELETE' }),

  chatWithAgent: (agentId: string, message: string, sessionId?: string) => {
    return fetch(`${BASE}/agents/${agentId}/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ message, session_id: sessionId }),
    })
  },

  listTools: () => request<ToolInfo[]>('/tools'),
  listLogs: (params?: { tool_name?: string; success?: boolean; limit?: number }) => {
    const search = new URLSearchParams()
    if (params?.tool_name) search.set('tool_name', params.tool_name)
    if (params?.success !== undefined) search.set('success', String(params.success))
    if (params?.limit) search.set('limit', String(params.limit))
    const qs = search.toString()
    return request<any[]>(`/logs${qs ? `?${qs}` : ''}`)
  },

  // Templates
  listTemplates: () => request<{ templates: any[] }>('/templates'),
}
