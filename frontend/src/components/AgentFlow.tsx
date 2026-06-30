import type { ChatEvent } from '../api/client'

interface Props {
  events: ChatEvent[]
}

const NODE_COLORS: Record<string, string> = {
  calling_tool: '#ef4444',
  observation: '#8b5cf6',
  final_answer: '#10b981',
  error: '#ef4444',
}

export default function AgentFlow({ events }: Props) {
  if (events.length === 0) return null

  return (
    <div style={{ fontSize: 12 }}>
      <div style={{ fontWeight: 600, color: '#64748b', marginBottom: 8 }}>Execution Flow</div>
      <div style={{ display: 'flex', alignItems: 'center', gap: 4, flexWrap: 'wrap' }}>
        <div style={{
          padding: '4px 10px',
          borderRadius: 12,
          background: 'rgba(99,102,241,0.2)',
          color: '#818cf8',
          fontSize: 11,
        }}>
          START
        </div>
        {events.map((e, i) => (
          <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 4 }}>
            <span style={{ color: '#333', fontSize: 10 }}>→</span>
            <div style={{
              padding: '4px 10px',
              borderRadius: 12,
              background: `${NODE_COLORS[e.type] || '#64748b'}20`,
              color: NODE_COLORS[e.type] || '#64748b',
              fontSize: 11,
              fontFamily: 'monospace',
            }}>
              {e.type === 'calling_tool' ? `🔧 ${e.tool_name}` :
               e.type === 'observation' ? '📋 obs' :
               e.type === 'final_answer' ? '✅ END' :
               e.type}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
