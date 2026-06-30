import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { ConfigProvider, theme } from 'antd'
import Sidebar from './components/Sidebar'
import AgentConfig from './pages/AgentConfig'
import ChatPanel from './pages/ChatPanel'
import ToolManager from './pages/ToolManager'
import ExecutionHistory from './pages/ExecutionHistory'

function App() {
  return (
    <ConfigProvider theme={{ algorithm: theme.darkAlgorithm }}>
      <BrowserRouter>
        <div style={{ display: 'flex', height: '100vh' }}>
          <Sidebar />
          <main style={{ flex: 1, overflow: 'auto', padding: 24, background: '#0f0f0f' }}>
            <Routes>
              <Route path="/" element={<Navigate to="/agents" replace />} />
              <Route path="/agents" element={<AgentConfig />} />
              <Route path="/chat/:agentId" element={<ChatPanel />} />
              <Route path="/tools" element={<ToolManager />} />
              <Route path="/history" element={<ExecutionHistory />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </ConfigProvider>
  )
}

export default App
