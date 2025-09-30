import React, { useState, useEffect } from 'react';
import { MCPTool, HealthResponse } from './types';
import mcpApi from './api';
import MCPToolsTab from './components/MCPToolsTab';
import IntegratedFlowTab from './components/IntegratedFlowTab';

type TabType = 'tools' | 'integrated';

const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<TabType>('tools');
  const [tools, setTools] = useState<MCPTool[]>([]);
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [connectionStatus, setConnectionStatus] = useState<'connected' | 'disconnected' | 'checking'>('checking');

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setLoading(true);
    try {
      const [healthResponse, toolsResponse] = await Promise.all([
        mcpApi.getHealth(),
        mcpApi.getTools()
      ]);

      setHealth(healthResponse);
      setTools(toolsResponse.tools);
      setConnectionStatus('connected');
    } catch (error) {
      console.error('Failed to load data:', error);
      setConnectionStatus('disconnected');
    } finally {
      setLoading(false);
    }
  };

  const handleRefresh = () => {
    loadData();
  };

  if (loading) {
    return (
      <div className="loading" style={{ height: '100vh' }}>
        MCP 서버 연결 중...
      </div>
    );
  }

  return (
    <div>
      <div className="header">
        <div className="container">
          <h1>🤖 FastMCP Dashboard</h1>
          <p>MCP + GPT 통합 대시보드 (fastmcp 기반 전용)</p>
          {health && (
            <div style={{ marginTop: '15px', fontSize: '0.9rem', opacity: 0.9 }}>
              서버 ID: {health.server_id} |
              도구 수: {health.tools_count} |
              상태: <span style={{ color: connectionStatus === 'connected' ? '#4CAF50' : '#f44336' }}>
                {connectionStatus === 'connected' ? '연결됨' : '연결 안됨'}
              </span>
              <button
                onClick={handleRefresh}
                style={{
                  marginLeft: '10px',
                  padding: '4px 8px',
                  fontSize: '0.8rem',
                  background: 'rgba(255,255,255,0.2)',
                  border: '1px solid rgba(255,255,255,0.3)',
                  borderRadius: '4px',
                  color: 'white',
                  cursor: 'pointer'
                }}
              >
                새로고침
              </button>
            </div>
          )}
        </div>
      </div>

      <div className="container">
        {connectionStatus === 'disconnected' ? (
          <div className="error" style={{ textAlign: 'center', padding: '40px' }}>
            <h2>MCP 서버에 연결할 수 없습니다</h2>
            <p>MCP 서버가 실행 중인지 확인해주세요. (기본: http://localhost:9000)</p>
            <button className="btn" onClick={handleRefresh}>
              다시 연결 시도
            </button>
          </div>
        ) : (
          <>
            <div className="tabs">
              <button
                className={`tab ${activeTab === 'tools' ? 'active' : ''}`}
                onClick={() => setActiveTab('tools')}
              >
                🔧 순수 MCP 호출
              </button>
              <button
                className={`tab ${activeTab === 'integrated' ? 'active' : ''}`}
                onClick={() => setActiveTab('integrated')}
              >
                🚀 통합 플로우
              </button>
            </div>

            <div className="content">
              {activeTab === 'tools' && <MCPToolsTab tools={tools} />}
              {activeTab === 'integrated' && <IntegratedFlowTab tools={tools} />}
            </div>

            {tools.length === 0 && (
              <div style={{ textAlign: 'center', padding: '40px', color: '#666' }}>
                <h3>등록된 MCP 도구가 없습니다</h3>
                <p>HLI_AI_DEV_TOOL 디렉토리에 mcp_ 함수를 추가하거나 _mcp_expose = True를 설정해주세요.</p>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  );
};

export default App;