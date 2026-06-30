import { create } from 'zustand'
import { api } from '../api/client'
import type { Agent } from '../api/client'

interface AgentState {
  agents: Agent[]
  loading: boolean
  selectedAgent: Agent | null
  fetchAgents: () => Promise<void>
  createAgent: (data: any) => Promise<Agent>
  updateAgent: (id: string, data: any) => Promise<void>
  deleteAgent: (id: string) => Promise<void>
  setSelected: (agent: Agent | null) => void
}

export const useAgentStore = create<AgentState>((set, get) => ({
  agents: [],
  loading: false,
  selectedAgent: null,

  fetchAgents: async () => {
    set({ loading: true })
    const { agents } = await api.listAgents()
    set({ agents, loading: false })
  },

  createAgent: async (data) => {
    const agent = await api.createAgent(data)
    set({ agents: [agent, ...get().agents] })
    return agent
  },

  updateAgent: async (id, data) => {
    const updated = await api.updateAgent(id, data)
    set({ agents: get().agents.map(a => a.id === id ? updated : a) })
  },

  deleteAgent: async (id) => {
    await api.deleteAgent(id)
    set({ agents: get().agents.filter(a => a.id !== id) })
  },

  setSelected: (agent) => set({ selectedAgent: agent }),
}))
