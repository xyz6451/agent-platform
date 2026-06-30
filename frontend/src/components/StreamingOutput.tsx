import ReactMarkdown from 'react-markdown'
import ToolCallCard from './ToolCallCard'
import type { ChatEvent } from '../api/client'

interface Props {
  events: ChatEvent[]
  streaming: boolean
}

export default function StreamingOutput({ events, streaming }: Props) {
  if (events.length === 0) return null

  return (
    <div style={{ marginTop: 12 }}>
      {events.map((event, i) => {
        if (event.type === 'calling_tool' || event.type === 'observation') {
          return <ToolCallCard key={i} event={event} />
        }
        if (event.type === 'final_answer') {
          return (
            <div key={i} style={{
              margin: '8px 0',
              padding: '12px 16px',
              background: 'rgba(16,185,129,0.06)',
              border: '1px solid rgba(16,185,129,0.2)',
              borderRadius: 8,
              color: '#d1d5db',
              lineHeight: 1.7,
            }}>
              <ReactMarkdown>{event.content}</ReactMarkdown>
            </div>
          )
        }
        if (event.type === 'error') {
          return (
            <div key={i} style={{
              margin: '8px 0',
              padding: '8px 14px',
              background: 'rgba(239,68,68,0.1)',
              borderRadius: 8,
              color: '#f87171',
              fontSize: 13,
            }}>
              ⚠️ {event.content}
            </div>
          )
        }
        return null
      })}
      {streaming && (
        <div style={{ color: '#64748b', fontSize: 12, marginTop: 8 }}>
          ● Thinking...
        </div>
      )}
    </div>
  )
}
