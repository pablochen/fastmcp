import axios from 'axios';
import { MCPRequest, MCPResponse, ToolsResponse, HealthResponse } from './types';

const BASE_URL = import.meta.env.VITE_MCP_BASE_URL || 'http://localhost:9000';

const api = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json',
  },
});

export const mcpApi = {
  async getHealth(): Promise<HealthResponse> {
    const response = await api.get<HealthResponse>('/health');
    return response.data;
  },

  async getTools(): Promise<ToolsResponse> {
    const response = await api.get<ToolsResponse>('/tools');
    return response.data;
  },

  async callTool(request: MCPRequest): Promise<MCPResponse> {
    const response = await api.post<MCPResponse>('/mcp', request);
    return response.data;
  },

  async testConnection(): Promise<boolean> {
    try {
      await this.getHealth();
      return true;
    } catch (error) {
      console.error('Connection test failed:', error);
      return false;
    }
  }
};

export default mcpApi;