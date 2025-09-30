import React, { useState } from 'react';
import { MCPTool } from '../types';
import mcpApi from '../api';

interface IntegratedFlowTabProps {
  tools: MCPTool[];
}

const IntegratedFlowTab: React.FC<IntegratedFlowTabProps> = ({ tools }) => {
  const [userInput, setUserInput] = useState<string>('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<any>(null);
  const [error, setError] = useState<string>('');
  const [executionLog, setExecutionLog] = useState<string[]>([]);

  const hasGptTool = tools.some(tool => tool.name === 'gpt.chat');

  const handleWorkflow = async (workflowType: string) => {
    if (!userInput.trim()) {
      setError('입력을 작성해주세요.');
      return;
    }

    setLoading(true);
    setError('');
    setResult(null);
    setExecutionLog([]);

    try {
      const log: string[] = [];

      if (workflowType === 'gpt-analysis' && hasGptTool) {
        log.push('🤖 GPT 분석 시작...');
        setExecutionLog([...log]);

        const gptResponse = await mcpApi.callTool({
          method: 'gpt.chat',
          params: {
            messages: [
              {
                role: 'user',
                content: `다음 내용을 분석해주세요: ${userInput}`
              }
            ],
            temperature: 0.7
          }
        });

        log.push('✅ GPT 분석 완료');
        setExecutionLog([...log]);
        setResult(gptResponse);

      } else if (workflowType === 'multi-tool') {
        log.push('🔧 멀티 도구 워크플로우 시작...');
        setExecutionLog([...log]);

        const availableTools = tools.filter(tool => !tool.name.startsWith('gpt.'));
        if (availableTools.length === 0) {
          throw new Error('사용 가능한 도구가 없습니다.');
        }

        for (const tool of availableTools.slice(0, 3)) {
          try {
            log.push(`🔍 ${tool.name} 실행 중...`);
            setExecutionLog([...log]);

            const toolResponse = await mcpApi.callTool({
              method: tool.name,
              params: { input: userInput }
            });

            log.push(`✅ ${tool.name} 완료`);
            setExecutionLog([...log]);

            if (!result) {
              setResult({ tools: {} });
            }
            setResult((prev: any) => ({
              ...prev,
              tools: {
                ...prev.tools,
                [tool.name]: toolResponse
              }
            }));
          } catch (toolError) {
            log.push(`❌ ${tool.name} 실행 실패: ${toolError}`);
            setExecutionLog([...log]);
          }
        }

        log.push('🎉 멀티 도구 워크플로우 완료');
        setExecutionLog([...log]);

      } else {
        throw new Error('지원하지 않는 워크플로우입니다.');
      }

    } catch (err: any) {
      setError(err.response?.data?.detail || err.message || '워크플로우 실행 중 오류가 발생했습니다.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>🚀 통합 워크플로우</h2>
      <p>여러 MCP 도구를 조합한 복합 워크플로우를 실행할 수 있습니다.</p>

      <div className="form-group">
        <label>입력 내용:</label>
        <textarea
          value={userInput}
          onChange={(e) => setUserInput(e.target.value)}
          placeholder="분석하거나 처리할 내용을 입력하세요..."
          rows={4}
        />
      </div>

      <div className="form-group">
        <label>워크플로우 선택:</label>
        <div style={{ display: 'flex', gap: '10px', flexWrap: 'wrap' }}>
          {hasGptTool && (
            <button
              className="btn"
              onClick={() => handleWorkflow('gpt-analysis')}
              disabled={loading}
            >
              🤖 GPT 분석
            </button>
          )}

          <button
            className="btn btn-secondary"
            onClick={() => handleWorkflow('multi-tool')}
            disabled={loading || tools.length === 0}
          >
            🔧 멀티 도구 실행
          </button>
        </div>
      </div>

      {loading && (
        <div className="loading">
          워크플로우 실행 중...
        </div>
      )}

      {executionLog.length > 0 && (
        <div className="result-container">
          <h3>실행 로그:</h3>
          <div className="result-content">
            {executionLog.map((log, index) => (
              <div key={index}>{log}</div>
            ))}
          </div>
        </div>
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

export default IntegratedFlowTab;