/**
 * gRPC client service for the Coding Agent desktop app.
 *
 * Architecture Note:
 * =================
 * In browser environments (renderer process), direct gRPC is not possible
 * due to lack of HTTP/2 trailer support and CORS restrictions. This client
 * uses REST API to communicate with the FastAPI backend.
 *
 * For Electron apps, there are two approaches:
 * 1. REST API (current) - Works everywhere, simpler setup
 * 2. gRPC-Web - Requires special server support and Envoy proxy
 *
 * The current implementation prioritizes reliability and simplicity.
 * The backend FastAPI server acts as a gateway, internally using gRPC
 * for inter-service communication.
 *
 * If true gRPC is needed in browser, consider:
 * - @improbable-eng/grpc-web with Envoy proxy
 * - grpc-web package with custom proxy
 */

import { useSessionStore, useLogStore } from '../../store';
import type { Message, Task, Session } from '../../types';

const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000';
const GRPC_HOST = import.meta.env.VITE_GRPC_HOST || 'localhost';
const GRPC_PORT = import.meta.env.VITE_GRPC_PORT || '50051';

type EventCallback = (event: string, data: unknown) => void;

interface GrpcConfig {
  apiBase: string;
  grpcHost: string;
  grpcPort: string;
  useRest: boolean; // Force REST mode even if gRPC available
}

class GrpcClientService {
  private _callbacks: Map<string, EventCallback[]> = new Map();
  private _connected = false;
  private _config: GrpcConfig;

  constructor(config?: Partial<GrpcConfig>) {
    this._config = {
      apiBase: API_BASE,
      grpcHost: GRPC_HOST,
      grpcPort: GRPC_PORT,
      useRest: config?.useRest ?? true, // Default to REST mode
    };
  }

  on(event: string, callback: EventCallback) {
    if (!this._callbacks.has(event)) {
      this._callbacks.set(event, []);
    }
    this._callbacks.get(event)!.push(callback);
  }

  off(event: string, callback: EventCallback) {
    const cbs = this._callbacks.get(event);
    if (cbs) {
      this._callbacks.set(event, cbs.filter((cb) => cb !== callback));
    }
  }

  private _emit(event: string, data: unknown) {
    const cbs = this._callbacks.get(event);
    if (cbs) {
      cbs.forEach(cb => cb(event, data));
    }
  }

  private _log(level: 'info' | 'warn' | 'error', source: string, message: string) {
    console[level === 'error' ? 'error' : level === 'warn' ? 'warn' : 'log'](`[${source}] ${message}`);
    useLogStore.getState().addLog({ level, source, message });
  }

  private async _request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this._config.apiBase}${endpoint}`;

    try {
      const response = await fetch(url, {
        ...options,
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
      });

      if (!response.ok) {
        throw new Error(`HTTP ${response.status}: ${response.statusText}`);
      }

      return response.json();
    } catch (error) {
      this._log('error', 'grpc', `Request failed: ${endpoint} - ${error}`);
      throw error;
    }
  }

  async connect(): Promise<boolean> {
    try {
      const response = await fetch(`${this._config.apiBase}/health`);
      if (response.ok) {
        this._connected = true;
        this._emit('connected', {});
        this._log('info', 'grpc', 'Connected to backend API');
        return true;
      }
    } catch (error) {
      this._log('error', 'grpc', `Connection failed: ${error}`);
    }
    this._connected = false;
    return false;
  }

  async createSession(projectPath: string): Promise<string> {
    this._log('info', 'grpc', `Creating session for project: ${projectPath}`);

    try {
      const data = await this._request<{
        session_id: string;
        project_path: string;
        created_at: string;
      }>('/api/sessions/', {
        method: 'POST',
        body: JSON.stringify({ project_path: projectPath, options: {} }),
      });

      const session: Session = {
        id: data.session_id,
        projectPath: data.project_path,
        createdAt: data.created_at,
        updatedAt: data.created_at,
        messages: [],
        tasks: [],
        state: { variables: {}, activeAgents: [] },
      };

      useSessionStore.getState().setCurrentSession(session);
      this._emit('sessionCreated', session);
      return data.session_id;
    } catch (error) {
      this._log('warn', 'grpc', 'Failed to create session via API, using local fallback');
      return this._createLocalSession(projectPath);
    }
  }

  private _createLocalSession(projectPath: string): string {
    const sessionId = crypto.randomUUID();
    const session: Session = {
      id: sessionId,
      projectPath,
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
      messages: [],
      tasks: [],
      state: { variables: {}, activeAgents: [] },
    };
    useSessionStore.getState().setCurrentSession(session);
    return sessionId;
  }

  async sendMessage(sessionId: string, content: string): Promise<void> {
    this._log('info', 'grpc', `Sending message: ${content.substring(0, 50)}...`);

    // Try to send via API
    try {
      await this._request('/api/sessions/message', {
        method: 'POST',
        body: JSON.stringify({
          session_id: sessionId,
          content,
          type: 'user',
        }),
      });
    } catch (error) {
      this._log('warn', 'grpc', 'Failed to send message via API');
    }

    // Add user message locally
    const message: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      timestamp: Date.now(),
    };
    useSessionStore.getState().addMessage(message);

    // Simulate assistant response
    this._simulateResponse(content);
  }

  private _simulateResponse(originalContent: string) {
    setTimeout(() => {
      const response: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: `Processing your request: "${originalContent.substring(0, 30)}..."`,
        timestamp: Date.now(),
      };
      useSessionStore.getState().addMessage(response);
      this._emit('messageReceived', response);
    }, 500 + Math.random() * 500);
  }

  async createTask(sessionId: string, type: string, description: string): Promise<Task> {
    const task: Task = {
      id: crypto.randomUUID(),
      type,
      status: 'pending',
      description,
      steps: [],
      currentStep: 0,
    };

    useSessionStore.getState().addTask(task);
    this._emit('taskCreated', task);
    return task;
  }

  async updateTaskStatus(taskId: string, status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled' | 'paused') {
    useSessionStore.getState().updateTask(taskId, { status });
    this._emit('taskStatusChanged', { taskId, status });
  }

  async cancelTask(taskId: string): Promise<boolean> {
    try {
      await this.updateTaskStatus(taskId, 'cancelled');
      this._log('info', 'grpc', `Task cancelled: ${taskId}`);
      return true;
    } catch (error) {
      this._log('error', 'grpc', `Failed to cancel task: ${taskId}`);
      return false;
    }
  }

  async pauseTask(taskId: string): Promise<boolean> {
    try {
      await this.updateTaskStatus(taskId, 'paused');
      return true;
    } catch (error) {
      return false;
    }
  }

  async resumeTask(taskId: string): Promise<boolean> {
    try {
      await this.updateTaskStatus(taskId, 'running');
      return true;
    } catch (error) {
      return false;
    }
  }

  async getAgentStatus(agentType: string): Promise<{ status: string; agentType: string }> {
    try {
      const data = await this._request<{ status: string; agent_type: string }>(
        `/api/agents/status?agent_type=${agentType}`
      );
      return {
        status: data.status,
        agentType: data.agent_type,
      };
    } catch (error) {
      return { status: 'idle', agentType };
    }
  }

  async listAgents(): Promise<Array<{ type: string; status: string }>> {
    try {
      const data = await this._request<{ agents: Array<{ agent_type?: string; type?: string; status: string }> }>(
        '/api/agents/status/all'
      );
      return data.agents.map((a) => ({
        type: a.agent_type || a.type || 'unknown',
        status: a.status,
      }));
    } catch (error) {
      return [];
    }
  }

  // File operations via API
  async fileRead(filePath: string, _startLine?: number, _endLine?: number): Promise<string> {
    this._log('info', 'grpc', `Reading file: ${filePath}`);
    // TODO: Implement via API endpoint
    return '';
  }

  async fileWrite(filePath: string, content: string): Promise<boolean> {
    try {
      const response = await this._request<{ success: boolean }>('/api/tools/file/write', {
        method: 'POST',
        body: JSON.stringify({
          file_path: filePath,
          content,
          create_dirs: false,
        }),
      });
      return response.success;
    } catch (error) {
      this._log('error', 'grpc', `Failed to write file: ${filePath}`);
      return false;
    }
  }

  async fileList(directory: string, recursive: boolean = false): Promise<Array<{ path: string; size: number }>> {
    try {
      const response = await fetch(`${this._config.apiBase}/api/tools/file/list?directory=${encodeURIComponent(directory)}&recursive=${recursive}`);
      if (response.ok) {
        const data = await response.json();
        return data.files || [];
      }
    } catch (error) {
      this._log('error', 'grpc', `Failed to list directory: ${directory}`);
    }
    return [];
  }

  subscribeToLogs(callback: (entry: { message: string; level: string }) => void) {
    this.on('log', ((_event, data) => {
      callback(data as { message: string; level: string });
    }));
  }

  // Configuration
  getConfig(): Readonly<GrpcConfig> {
    return { ...this._config };
  }

  isConnected(): boolean {
    return this._connected;
  }

  // Reconfigure the client
  setConfig(config: Partial<GrpcConfig>) {
    this._config = { ...this._config, ...config };
    this._log('info', 'grpc', `Configuration updated: ${JSON.stringify(config)}`);
  }
}

// Singleton instance
export const grpcClient = new GrpcClientService();

// Also export the class for testing or multiple instances
export { GrpcClientService };
export type { GrpcConfig };