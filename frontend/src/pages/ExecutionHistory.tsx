import { useEffect, useState } from 'react'
import { Table, Tag, Select, Space } from 'antd'
import { api } from '../api/client'

export default function ExecutionHistory() {
  const [logs, setLogs] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [toolFilter, setToolFilter] = useState<string | undefined>()
  const [statusFilter, setStatusFilter] = useState<boolean | undefined>()

  useEffect(() => {
    setLoading(true)
    api.listLogs({ tool_name: toolFilter, success: statusFilter, limit: 100 })
      .then(setLogs)
      .finally(() => setLoading(false))
  }, [toolFilter, statusFilter])

  const columns = [
    {
      title: 'Time',
      dataIndex: 'created_at',
      key: 'time',
      width: 180,
      render: (v: string) => new Date(v).toLocaleString(),
    },
    {
      title: 'Tool',
      dataIndex: 'tool_name',
      key: 'tool',
      width: 140,
      render: (v: string) => <Tag color="blue">{v}</Tag>,
    },
    {
      title: 'Status',
      dataIndex: 'success',
      key: 'status',
      width: 80,
      render: (v: boolean) => <Tag color={v ? 'green' : 'red'}>{v ? 'OK' : 'FAIL'}</Tag>,
    },
    {
      title: 'Duration',
      dataIndex: 'duration_ms',
      key: 'duration',
      width: 100,
      render: (v: number) => `${v}ms`,
    },
    {
      title: 'Input',
      dataIndex: 'input_args',
      key: 'input',
      ellipsis: true,
      render: (v: object) => (
        <code style={{ fontSize: 11, color: '#94a3b8' }}>
          {JSON.stringify(v)}
        </code>
      ),
    },
  ]

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: 24 }}>
        <h1 style={{ fontSize: 24, fontWeight: 700 }}>Execution History</h1>
        <Space>
          <Select
            allowClear
            placeholder="Filter by tool"
            style={{ width: 180 }}
            onChange={v => setToolFilter(v)}
          >
            <Select.Option value="web_search">web_search</Select.Option>
            <Select.Option value="sql_query">sql_query</Select.Option>
            <Select.Option value="file_ops">file_ops</Select.Option>
            <Select.Option value="python_repl">python_repl</Select.Option>
            <Select.Option value="api_caller">api_caller</Select.Option>
          </Select>
          <Select
            allowClear
            placeholder="Status"
            style={{ width: 120 }}
            onChange={v => setStatusFilter(v === undefined ? undefined : v === 'true')}
          >
            <Select.Option value="true">Success</Select.Option>
            <Select.Option value="false">Failed</Select.Option>
          </Select>
        </Space>
      </div>
      <Table
        dataSource={logs}
        columns={columns}
        loading={loading}
        rowKey="id"
        size="small"
        pagination={{ pageSize: 20 }}
      />
    </div>
  )
}
