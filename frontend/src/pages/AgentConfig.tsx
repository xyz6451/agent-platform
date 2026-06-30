import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button, Card, Form, Input, Select, Slider, Modal, Space, message, List, Popconfirm, Tag } from 'antd'
import { PlusOutlined, EditOutlined, DeleteOutlined, MessageOutlined } from '@ant-design/icons'
import { useAgentStore } from '../stores/agentStore'
import { api } from '../api/client'
import type { ToolInfo } from '../api/client'
import KnowledgeManager from '../components/KnowledgeManager'

export default function AgentConfig() {
  const { agents, loading, fetchAgents, createAgent, updateAgent, deleteAgent } = useAgentStore()
  const [tools, setTools] = useState<ToolInfo[]>([])
  const [templates, setTemplates] = useState<any[]>([])
  const [modalOpen, setModalOpen] = useState(false)
  const [editingAgent, setEditingAgent] = useState<any>(null)
  const [form] = Form.useForm()
  const navigate = useNavigate()

  useEffect(() => {
    fetchAgents()
    api.listTools().then(setTools)
    api.listTemplates().then(r => setTemplates(r.templates))
  }, [])

  const handleSave = async () => {
    const values = await form.validateFields()
    if (editingAgent) {
      await updateAgent(editingAgent.id, values)
      message.success('Agent updated')
    } else {
      await createAgent(values)
      message.success('Agent created')
    }
    setModalOpen(false)
    form.resetFields()
    setEditingAgent(null)
  }

  const openEdit = (agent: any) => {
    setEditingAgent(agent)
    form.setFieldsValue(agent)
    setModalOpen(true)
  }

  const openCreate = () => {
    setEditingAgent(null)
    form.resetFields()
    form.setFieldsValue({
      llm_provider: 'deepseek',
      llm_model: 'deepseek-chat',
      max_iterations: 15,
      tool_ids: [],
      system_prompt: 'You are a helpful AI assistant.',
    })
    setModalOpen(true)
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h1 style={{ fontSize: 24, fontWeight: 700 }}>Agents</h1>
        <Button type="primary" icon={<PlusOutlined />} onClick={openCreate}>
          New Agent
        </Button>
      </div>

      <List
        loading={loading}
        dataSource={agents}
        renderItem={(agent: any) => (
          <Card
            hoverable
            style={{ marginBottom: 12, borderColor: '#1f1f1f' }}
            actions={[
              <MessageOutlined key="chat" onClick={() => navigate(`/chat/${agent.id}`)} />,
              <EditOutlined key="edit" onClick={() => openEdit(agent)} />,
              <Popconfirm title="Delete?" onConfirm={() => deleteAgent(agent.id)}>
                <DeleteOutlined key="delete" />
              </Popconfirm>,
            ]}
          >
            <Card.Meta
              title={
                <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                  {agent.name}
                  <Tag color="blue">{agent.llm_provider}</Tag>
                </div>
              }
              description={
                <div>
                  <div style={{ marginBottom: 4 }}>{agent.description || 'No description'}</div>
                  <div style={{ fontSize: 12, color: '#64748b' }}>
                    {agent.llm_model} · {agent.tool_ids?.length || 0} tools · max {agent.max_iterations} iterations
                  </div>
                </div>
              }
            />
          </Card>
        )}
      />

      <Modal
        title={editingAgent ? 'Edit Agent' : 'New Agent'}
        open={modalOpen}
        onOk={handleSave}
        onCancel={() => { setModalOpen(false); setEditingAgent(null) }}
        width={640}
      >
        <Form form={form} layout="vertical">
          <Form.Item name="name" label="Name" rules={[{ required: true }]}>
            <Input placeholder="e.g. Data Analyst" />
          </Form.Item>
          <Form.Item name="description" label="Description">
            <Input.TextArea rows={2} placeholder="What does this agent do?" />
          </Form.Item>
          <Form.Item label="Template (optional)">
            <Select
              placeholder="Choose a preset template..."
              allowClear
              onChange={(value) => {
                const tmpl = templates.find(t => t.id === value)
                if (tmpl) {
                  form.setFieldsValue({
                    system_prompt: tmpl.system_prompt,
                    tool_ids: tmpl.recommended_tools || [],
                    description: tmpl.description,
                  })
                }
              }}
            >
              {templates.map(t => (
                <Select.Option key={t.id} value={t.id}>
                  {t.name} — {t.description}
                </Select.Option>
              ))}
            </Select>
          </Form.Item>
          <Form.Item name="system_prompt" label="System Prompt">
            <Input.TextArea rows={4} placeholder="You are a helpful..." />
          </Form.Item>
          <Form.Item name="tool_ids" label="Tools">
            <Select mode="multiple" placeholder="Select tools">
              {tools.map(t => (
                <Select.Option key={t.name} value={t.name}>{t.name} — {t.description}</Select.Option>
              ))}
            </Select>
          </Form.Item>
          <Space style={{ width: '100%' }} size="large">
            <Form.Item name="llm_provider" label="LLM Provider" style={{ width: 200 }}>
              <Select>
                <Select.Option value="deepseek">DeepSeek</Select.Option>
                <Select.Option value="claude">Claude</Select.Option>
                <Select.Option value="openai">OpenAI</Select.Option>
                <Select.Option value="ollama">Ollama</Select.Option>
              </Select>
            </Form.Item>
            <Form.Item name="llm_model" label="Model" style={{ width: 260 }}>
              <Input placeholder="claude-sonnet-4-6" />
            </Form.Item>
            <Form.Item name="max_iterations" label="Max Iterations" style={{ width: 150 }}>
              <Slider min={1} max={30} marks={{ 1: '1', 15: '15', 30: '30' }} />
            </Form.Item>
          </Space>
        </Form>
        {editingAgent && (
          <KnowledgeManager agentId={editingAgent.id} />
        )}
      </Modal>
    </div>
  )
}
