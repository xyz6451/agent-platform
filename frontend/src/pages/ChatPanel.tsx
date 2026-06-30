import { useEffect, useState, useRef } from 'react'
import { useParams } from 'react-router-dom'
import { Input, Button, Select } from 'antd'
import { SendOutlined, PlusOutlined, StopOutlined } from '@ant-design/icons'
import { useChatStore } from '../stores/chatStore'
import { api } from '../api/client'
import ReactMarkdown from 'react-markdown'
import StreamingOutput from '../components/StreamingOutput'
import AgentFlow from '../components/AgentFlow'

export default function ChatPanel() {
  const { agentId } = useParams<{ agentId: string }>()
  const {
    sessions, messages, streamEvents, streaming,
    fetchSessions, fetchMessages, sendMessage, stopStreaming, clearStream,
  } = useChatStore()
  const [input, setInput] = useState('')
  const [agentName, setAgentName] = useState('')
  const messagesEnd = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (agentId) {
      fetchSessions(agentId)
      api.getAgent(agentId).then(a => setAgentName(a.name))
    }
  }, [agentId])

  useEffect(() => {
    messagesEnd.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamEvents])

  const handleSend = async () => {
    if (!input.trim() || !agentId) return
    const text = input
    setInput('')
    try {
      await sendMessage(agentId, text)
    } catch (err: any) {
      console.error('Chat error:', err)
    }
  }

  const handleStop = () => {
    stopStreaming()
  }

  const handleSessionChange = async (sessionId: string) => {
    if (sessionId === '__new') {
      useChatStore.setState({ currentSessionId: null, messages: [], streamEvents: [] })
      return
    }
    clearStream()
    await fetchMessages(sessionId)
  }

  return (
    <div style={{ display: 'flex', gap: 16, height: 'calc(100vh - 48px)' }}>
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        <div style={{ marginBottom: 12, display: 'flex', gap: 12, alignItems: 'center' }}>
          <h2 style={{ fontSize: 18 }}>{agentName || 'Chat'}</h2>
          <Select
            style={{ width: 280 }}
            placeholder="Select session or start new"
            onChange={handleSessionChange}
            value={useChatStore.getState().currentSessionId || '__new'}
          >
            <Select.Option value="__new">
              <PlusOutlined /> New Chat
            </Select.Option>
            {sessions.map(s => (
              <Select.Option key={s.id} value={s.id}>{s.title}</Select.Option>
            ))}
          </Select>
        </div>

        <div style={{
          flex: 1,
          overflow: 'auto',
          border: '1px solid #1f1f1f',
          borderRadius: 8,
          padding: 16,
          background: '#0a0a0a',
          marginBottom: 12,
        }}>
          {messages.map(m => (
            <div key={m.id} style={{ marginBottom: 12 }}>
              <div style={{ fontSize: 11, color: '#64748b', marginBottom: 2 }}>
                {m.role === 'user' ? '🧑 You' : '🤖 Assistant'}
              </div>
              <div style={{
                padding: '8px 14px',
                background: m.role === 'user' ? 'rgba(99,102,241,0.1)' : 'rgba(16,185,129,0.05)',
                borderRadius: 8,
                color: '#d1d5db',
                lineHeight: 1.6,
                whiteSpace: 'pre-wrap',
              }}>
                {m.content ? <ReactMarkdown>{m.content}</ReactMarkdown> : '(tool calls)'}
              </div>
            </div>
          ))}
          <StreamingOutput events={streamEvents} streaming={streaming} />
          <div ref={messagesEnd} />
        </div>

        <div style={{ display: 'flex', gap: 8 }}>
          <Input.TextArea
            value={input}
            onChange={e => setInput(e.target.value)}
            onPressEnter={e => { if (!e.shiftKey) { e.preventDefault(); handleSend() } }}
            placeholder="Type your message... (Enter to send, Shift+Enter for newline)"
            rows={2}
            disabled={streaming}
          />
          {streaming ? (
            <Button
              danger
              icon={<StopOutlined />}
              onClick={handleStop}
            >
              Stop
            </Button>
          ) : (
            <Button
              type="primary"
              icon={<SendOutlined />}
              onClick={handleSend}
              disabled={!input.trim()}
            >
              Send
            </Button>
          )}
        </div>
      </div>

      <div style={{
        width: 280,
        border: '1px solid #1f1f1f',
        borderRadius: 8,
        padding: 12,
        background: '#0a0a0a',
        overflow: 'auto',
      }}>
        <AgentFlow events={streamEvents} />
      </div>
    </div>
  )
}
