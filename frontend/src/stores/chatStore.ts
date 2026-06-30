import { create } from 'zustand'
import { api } from '../api/client'
import type { ChatEvent, Message, Session } from '../api/client'

interface ChatState {
  sessions: Session[]
  messages: Message[]
  currentSessionId: string | null
  streaming: boolean
  streamEvents: ChatEvent[]
  abortController: AbortController | null
  fetchSessions: (agentId?: string) => Promise<void>
  fetchMessages: (sessionId: string) => Promise<void>
  sendMessage: (agentId: string, message: string) => Promise<string | null>
  stopStreaming: () => void
  clearStream: () => void
}

export const useChatStore = create<ChatState>((set, get) => ({
  sessions: [],
  messages: [],
  currentSessionId: null,
  streaming: false,
  streamEvents: [],
  abortController: null,

  fetchSessions: async (agentId) => {
    const { sessions } = await api.listSessions(agentId)
    set({ sessions })
  },

  fetchMessages: async (sessionId) => {
    const messages = await api.getMessages(sessionId)
    set({ messages, currentSessionId: sessionId })
  },

  sendMessage: async (agentId, message) => {
    const abortController = new AbortController()
    set({ streaming: true, streamEvents: [], abortController })

    const state = get()

    // Immediately show user message in UI
    const tempUserMsg: Message = {
      id: `temp-${Date.now()}`,
      session_id: state.currentSessionId || '',
      role: 'user',
      content: message,
      tool_calls: null,
      created_at: new Date().toISOString(),
    }
    set({ messages: [...state.messages, tempUserMsg] })

    try {
      const response = await api.chatWithAgent(agentId, message, state.currentSessionId || undefined)
      if (!response.ok) throw new Error(`HTTP ${response.status}`)

      const reader = response.body?.getReader()
      if (!reader) throw new Error('No response body')

      const decoder = new TextDecoder()
      let buffer = ''
      let finalSessionId: string | null = null
      const events: ChatEvent[] = []

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        // Check if aborted
        if (abortController.signal.aborted) {
          reader.cancel()
          break
        }

        buffer += decoder.decode(value, { stream: true })
        const lines = buffer.split('\n')
        buffer = lines.pop() || ''

        for (const line of lines) {
          if (line.startsWith('event: ')) continue
          if (line.startsWith('data: ')) {
            try {
              const data = JSON.parse(line.slice(6))
              if (data.type === 'done') {
                finalSessionId = data.session_id
              } else {
                events.push(data as ChatEvent)
                set({ streamEvents: [...events] })
              }
            } catch { /* skip parse errors */ }
          }
        }
      }

      if (finalSessionId) {
        set({ currentSessionId: finalSessionId })
        await get().fetchMessages(finalSessionId)
        await get().fetchSessions(agentId)
      }

      set({ streaming: false, abortController: null })
      return finalSessionId
    } catch (err: any) {
      if (err.name === 'AbortError') {
        // User stopped — keep what we have, don't error
      }
      set({ streaming: false, abortController: null })
      return null
    }
  },

  stopStreaming: () => {
    const { abortController } = get()
    if (abortController) {
      abortController.abort()
    }
    set({ streaming: false, abortController: null })
  },

  clearStream: () => set({ streamEvents: [] }),
}))
