import { useEffect, useState } from 'react'
import { Card, Tag, Spin } from 'antd'
import { ToolOutlined, ApiOutlined } from '@ant-design/icons'
import { api } from '../api/client'
import type { ToolInfo } from '../api/client'

export default function ToolManager() {
  const [tools, setTools] = useState<ToolInfo[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.listTools().then(data => {
      setTools(data)
      setLoading(false)
    })
  }, [])

  if (loading) return <Spin size="large" style={{ display: 'block', marginTop: 60 }} />

  return (
    <div>
      <h1 style={{ fontSize: 24, fontWeight: 700, marginBottom: 24 }}>Tools</h1>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(320px, 1fr))', gap: 16 }}>
        {tools.map(tool => (
          <Card
            key={tool.name}
            title={
              <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                {tool.is_builtin ? <ToolOutlined /> : <ApiOutlined />}
                {tool.name}
                <Tag color={tool.is_builtin ? 'blue' : 'orange'}>
                  {tool.is_builtin ? 'Built-in' : 'Custom'}
                </Tag>
              </div>
            }
            style={{ borderColor: '#1f1f1f' }}
          >
            <p style={{ color: '#94a3b8', marginBottom: 12 }}>{tool.description}</p>
            {tool.parameters && (
              <div>
                <div style={{ fontSize: 12, color: '#64748b', marginBottom: 4 }}>Parameters:</div>
                <pre style={{
                  fontSize: 11,
                  color: '#94a3b8',
                  background: 'rgba(0,0,0,0.2)',
                  padding: 8,
                  borderRadius: 4,
                  maxHeight: 200,
                  overflow: 'auto',
                }}>
                  {JSON.stringify(tool.parameters, null, 2)}
                </pre>
              </div>
            )}
          </Card>
        ))}
      </div>
    </div>
  )
}
