import React, { useState, useEffect } from 'react';
import { MCPTool, MCPRequest, MCPResponse } from '../types';
import mcpApi from '../api';

interface MCPToolsTabProps {
  tools: MCPTool[];
}

const MCPToolsTab: React.FC<MCPToolsTabProps> = ({ tools }) => {
  const [selectedTool, setSelectedTool] = useState<string>('');
  const [params, setParams] = useState<string>('{}');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<MCPResponse | null>(null);
  const [error, setError] = useState<string>('');

  const handleToolCall = async () => {
    if (!selectedTool) {
      setError('도구를 선택해주세요.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);

    try {
      let parsedParams = {};
      if (params.trim()) {
        try {
          parsedParams = JSON.parse(params);
        } catch (e) {
          throw new Error('파라미터 JSON 형식이 올바르지 않습니다.');
        }
      }

      const request: MCPRequest = {
        method: selectedTool,
        params: parsedParams,
      };

      const response = await mcpApi.callTool(request);
      setResult(response);
    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || '도구 호출 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  const handleToolSelect = (toolName: string) => {
    setSelectedTool(toolName);
    setResult(null);
    setError('');
  };

  return (
    <div>
      <h2>🔧 순수 MCP 도구 호출</h2>
      <p>등록된 MCP 도구를 직접 호출하여 테스트할 수 있습니다.</p>

      <div className="form-group">
        <label>도구 선택:</label>
        <div className="tools-grid">
          {tools.map((tool) => (
            <div
              key={tool.name}
              className={`tool-card ${selectedTool === tool.name ? 'selected' : ''}`}
              onClick={() => handleToolSelect(tool.name)}
            >
              <h4>{tool.name}</h4>
              <p>{tool.description || '설명이 없습니다.'}</p>
            </div>
          ))}
        </div>
      </div>

      {selectedTool && (
        <>
          <div className="form-group">
            <label>선택된 도구: <strong>{selectedTool}</strong></label>
          </div>

          <div className="form-group">
            <label>파라미터 (JSON 형식):</label>
            <textarea
              value={params}
              onChange={(e) => setParams(e.target.value)}
              placeholder='{"key": "value"}'
            />
          </div>

          <button
            className="btn"
            onClick={handleToolCall}
            disabled={loading}
          >
            {loading ? '실행 중...' : '도구 실행'}
          </button>
        </>
      )}

      {error && <div className="error">{error}</div>}

      {result && (
        <div className="result-container">
          <h3>실행 결과:</h3>
          <div className="result-content">
            {JSON.stringify(result, null, 2)}
          </div>
        </div>
      )}
    </div>
  );
};

export default MCPToolsTab;