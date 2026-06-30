import { useEffect, useState } from 'react'
import { Upload, Button, List, Popconfirm, message, Spin, Tag } from 'antd'
import { DeleteOutlined, FileTextOutlined, InboxOutlined } from '@ant-design/icons'

const { Dragger } = Upload

interface DocInfo {
  filename: string
  chunks: number
}

interface Props {
  agentId: string
}

export default function KnowledgeManager({ agentId }: Props) {
  const [docs, setDocs] = useState<DocInfo[]>([])
  const [loading, setLoading] = useState(false)
  const [uploading, setUploading] = useState(false)

  const fetchDocs = async () => {
    if (!agentId) return
    setLoading(true)
    try {
      const res = await fetch(`/api/knowledge/${agentId}/documents`)
      const data = await res.json()
      setDocs(data.documents || [])
    } catch { /* ignore */ }
    setLoading(false)
  }

  useEffect(() => {
    fetchDocs()
  }, [agentId])

  const handleUpload = async (file: File) => {
    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)
    try {
      const res = await fetch(`/api/knowledge/${agentId}/upload`, {
        method: 'POST',
        body: formData,
      })
      if (res.ok) {
        const data = await res.json()
        message.success(`${file.name} uploaded — ${data.chunks} chunks indexed`)
        fetchDocs()
      } else {
        const err = await res.json()
        message.error(err.detail || 'Upload failed')
      }
    } catch {
      message.error('Upload failed')
    }
    setUploading(false)
    return false // prevent default upload
  }

  const handleClear = async () => {
    try {
      await fetch(`/api/knowledge/${agentId}/documents`, { method: 'DELETE' })
      message.success('Knowledge base cleared')
      setDocs([])
    } catch {
      message.error('Failed to clear')
    }
  }

  return (
    <div style={{ marginTop: 16 }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 12 }}>
        <span style={{ fontWeight: 600, fontSize: 14 }}>Knowledge Base</span>
        {docs.length > 0 && (
          <Popconfirm title="Clear all documents?" onConfirm={handleClear}>
            <Button size="small" danger icon={<DeleteOutlined />}>Clear All</Button>
          </Popconfirm>
        )}
      </div>

      <Dragger
        accept=".pdf,.docx,.txt,.md,.csv,.json"
        showUploadList={false}
        beforeUpload={async (file) => {
          await handleUpload(file)
          return false
        }}
        disabled={uploading}
        style={{ marginBottom: 12 }}
      >
        <p className="ant-upload-drag-icon"><InboxOutlined /></p>
        <p className="ant-upload-text">{uploading ? 'Uploading...' : 'Click or drag files here'}</p>
        <p className="ant-upload-hint">PDF, Word, TXT, Markdown, CSV, JSON</p>
      </Dragger>

      {loading ? (
        <Spin size="small" />
      ) : (
        <List
          size="small"
          dataSource={docs}
          renderItem={(doc: DocInfo) => (
            <List.Item
              extra={<Tag color="blue">{doc.chunks} chunks</Tag>}
            >
              <FileTextOutlined style={{ marginRight: 8, color: '#64748b' }} />
              {doc.filename}
            </List.Item>
          )}
          locale={{ emptyText: 'No documents uploaded' }}
        />
      )}
    </div>
  )
}
