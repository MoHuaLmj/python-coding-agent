import { create } from 'zustand';
import type { Agent, Message, Task, Session, LogEntry, FileTreeNode, AgentStatus } from '../types';

interface AgentStore {
  agents: Record<string, Agent>;
  activeAgentId: string | null;
  setAgentStatus: (agentId: string, status: AgentStatus) => void;
  setActiveAgent: (agentId: string | null) => void;
}

export const useAgentStore = create<AgentStore>((set) => ({
  agents: {},
  activeAgentId: null,
  setAgentStatus: (agentId, status) =>
    set((state) => ({
      agents: {
        ...state.agents,
        [agentId]: { ...state.agents[agentId], status },
      },
    })),
  setActiveAgent: (agentId) => set({ activeAgentId: agentId }),
}));

interface SessionStore {
  currentSession: Session | null;
  sessions: Record<string, Session>;
  setCurrentSession: (session: Session | null) => void;
  addMessage: (message: Message) => void;
  addTask: (task: Task) => void;
  updateTask: (taskId: string, updates: Partial<Task>) => void;
}

export const useSessionStore = create<SessionStore>((set) => ({
  currentSession: null,
  sessions: {},
  setCurrentSession: (session) =>
    set((state) => ({
      currentSession: session,
      sessions: session
        ? { ...state.sessions, [session.id]: session }
        : state.sessions,
    })),
  addMessage: (message) =>
    set((state) => {
      if (!state.currentSession) return state;
      return {
        currentSession: {
          ...state.currentSession,
          messages: [...state.currentSession.messages, message],
        },
      };
    }),
  addTask: (task) =>
    set((state) => {
      if (!state.currentSession) return state;
      return {
        currentSession: {
          ...state.currentSession,
          tasks: [...state.currentSession.tasks, task],
        },
      };
    }),
  updateTask: (taskId, updates) =>
    set((state) => {
      if (!state.currentSession) return state;
      return {
        currentSession: {
          ...state.currentSession,
          tasks: state.currentSession.tasks.map((t) =>
            t.id === taskId ? { ...t, ...updates } : t
          ),
        },
      };
    }),
}));

interface LogStore {
  logs: LogEntry[];
  addLog: (entry: Omit<LogEntry, 'id' | 'timestamp'>) => void;
  clearLogs: () => void;
}

export const useLogStore = create<LogStore>((set) => ({
  logs: [],
  addLog: (entry) =>
    set((state) => ({
      logs: [
        ...state.logs,
        {
          ...entry,
          id: crypto.randomUUID(),
          timestamp: Date.now(),
        },
      ],
    })),
  clearLogs: () => set({ logs: [] }),
}));

interface FileStore {
  fileTree: FileTreeNode[];
  selectedFile: string | null;
  openFiles: string[];
  setFileTree: (tree: FileTreeNode[]) => void;
  setSelectedFile: (path: string | null) => void;
  addOpenFile: (path: string) => void;
  removeOpenFile: (path: string) => void;
}

export const useFileStore = create<FileStore>((set) => ({
  fileTree: [],
  selectedFile: null,
  openFiles: [],
  setFileTree: (tree) => set({ fileTree: tree }),
  setSelectedFile: (path) => set({ selectedFile: path }),
  addOpenFile: (path) =>
    set((state) => ({
      openFiles: state.openFiles.includes(path)
        ? state.openFiles
        : [...state.openFiles, path],
    })),
  removeOpenFile: (path) =>
    set((state) => ({
      openFiles: state.openFiles.filter((f) => f !== path),
    })),
}));

interface UIStore {
  isSidebarCollapsed: boolean;
  activePanel: 'files' | 'agent' | 'history';
  toggleSidebar: () => void;
  setActivePanel: (panel: 'files' | 'agent' | 'history') => void;
}

export const useUIStore = create<UIStore>((set) => ({
  isSidebarCollapsed: false,
  activePanel: 'files',
  toggleSidebar: () =>
    set((state) => ({ isSidebarCollapsed: !state.isSidebarCollapsed })),
  setActivePanel: (panel) => set({ activePanel: panel }),
}))