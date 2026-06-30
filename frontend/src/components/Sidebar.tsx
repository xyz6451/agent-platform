import { useNavigate, useLocation } from 'react-router-dom'
import { Menu } from 'antd'
import { RobotOutlined, ToolOutlined, HistoryOutlined } from '@ant-design/icons'

const items = [
  { key: '/agents', icon: <RobotOutlined />, label: 'Agents' },
  { key: '/tools', icon: <ToolOutlined />, label: 'Tools' },
  { key: '/history', icon: <HistoryOutlined />, label: 'History' },
]

export default function Sidebar() {
  const navigate = useNavigate()
  const location = useLocation()

  const selectedKey = location.pathname.startsWith('/chat')
    ? '/agents'
    : location.pathname

  return (
    <div style={{ width: 220, borderRight: '1px solid #1f1f1f', padding: '16px 0' }}>
      <div style={{ padding: '0 24px 16px', fontSize: 18, fontWeight: 700, color: '#6366f1' }}>
        🤖 Agent Platform
      </div>
      <Menu
        mode="inline"
        selectedKeys={[selectedKey]}
        items={items}
        onClick={({ key }) => navigate(key)}
        style={{ background: 'transparent', borderInlineEnd: 'none' }}
        theme="dark"
      />
    </div>
  )
}
