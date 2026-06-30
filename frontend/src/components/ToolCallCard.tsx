import { ToolOutlined, CheckCircleOutlined, CloseCircleOutlined } from '@ant-design/icons'
import type { ChatEvent } from '../api/client'

export default function ToolCallCard({ event }: { event: ChatEvent }) {
  const isSuccess = event.type === 'observation' ? event.success : undefined

  return (
    <div style={{
      margin: '6px 0',
      padding: '10px 14px',
      background: 'rgba(239,68,68,0.06)',
      border: '1px solid rgba(239,68,68,0.2)',
      borderRadius: 8,
      fontSize: 13,
    }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 6 }}>
        <ToolOutlined style={{ color: '#f87171' }} />
        <span style={{ color: '#f87171', fontWeight: 600 }}>{event.tool_name}</span>
        {isSuccess !== undefined && (
          isSuccess
            ? <CheckCircleOutlined style={{ color: '#10b981' }} />
            : <CloseCircleOutlined style={{ color: '#ef4444' }} />
        )}
        {event.duration_ms && (
          <span style={{ color: '#64748b', fontSize: 11, marginLeft: 'auto' }}>
            {event.duration_ms}ms
          </span>
        )}
      </div>
      {event.tool_args && (
        <pre style={{
          fontSize: 11,
          color: '#94a3b8',
          background: 'rgba(0,0,0,0.2)',
          padding: '6px 8px',
          borderRadius: 4,
          overflow: 'auto',
          maxHeight: 120,
        }}>
          {JSON.stringify(event.tool_args, null, 2)}
        </pre>
      )}
      {event.content && (
        <div style={{ fontSize: 12, color: '#94a3b8', marginTop: 6 }}>{event.content}</div>
      )}
    </div>
  )
}
