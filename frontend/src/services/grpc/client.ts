import { useSessionStore, useLogStore } from '../../store';
import type { Message, Task, Session } from '../../types';

type EventCallback = (event: string, data: unknown) => void;

class GrpcClientService {
  private _callbacks: Map<string, EventCallback[]> = new Map();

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

  async createSession(projectPath: string): Promise<string> {
    useLogStore.getState().addLog({
      level: 'info',
      source: 'grpc',
      message: `Creating session for project: ${projectPath}`,
    });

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

  async sendMessage(_sessionId: string, content: string): Promise<void> {
    useLogStore.getState().addLog({
      level: 'info',
      source: 'grpc',
      message: `Sending message: ${content.substring(0, 50)}...`,
    });

    const message: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content,
      timestamp: Date.now(),
    };

    useSessionStore.getState().addMessage(message);

    setTimeout(() => {
      const response: Message = {
        id: crypto.randomUUID(),
        role: 'assistant',
        content: `Processing your request: "${content}"...`,
        timestamp: Date.now(),
      };
      useSessionStore.getState().addMessage(response);
    }, 500);
  }

  async createTask(_sessionId: string, type: string, description: string): Promise<Task> {
    const task: Task = {
      id: crypto.randomUUID(),
      type,
      status: 'pending',
      description,
      steps: [],
      currentStep: 0,
    };

    useSessionStore.getState().addTask(task);
    return task;
  }

  async cancelTask(taskId: string): Promise<boolean> {
    useSessionStore.getState().updateTask(taskId, { status: 'cancelled' });
    useLogStore.getState().addLog({
      level: 'info',
      source: 'grpc',
      message: `Task cancelled: ${taskId}`,
    });
    return true;
  }

  async pauseTask(taskId: string): Promise<boolean> {
    useSessionStore.getState().updateTask(taskId, { status: 'paused' });
    return true;
  }

  async resumeTask(taskId: string): Promise<boolean> {
    useSessionStore.getState().updateTask(taskId, { status: 'running' });
    return true;
  }

  async getAgentStatus(_agentType: string): Promise<{ status: string }> {
    return { status: 'idle' };
  }

  subscribeToLogs(callback: (entry: { message: string; level: string }) => void) {
    this.on('log', ((_event, data) => {
      callback(data as { message: string; level: string });
    }));
  }
}

export const grpcClient = new GrpcClientService();