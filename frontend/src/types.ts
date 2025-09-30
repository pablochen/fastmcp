export interface MCPTool {
  name: string;
  description: string;
}

export interface MCPRequest {
  method: string;
  params?: Record<string, any>;
}

export interface MCPResponse {
  method: string;
  result?: any;
  success: boolean;
  error?: string;
}

export interface ToolsResponse {
  server_id: string;
  tools: MCPTool[];
  count: number;
}

export interface HealthResponse {
  status: string;
  server_id: string;
  tools_count: number;
  hli_path: string;
}