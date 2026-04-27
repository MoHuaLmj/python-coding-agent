// Agent types
export enum AgentStatus {
  IDLE = 'idle',
  THINKING = 'thinking',
  EXECUTING = 'executing',
  WAITING = 'waiting',
  ERROR = 'error',
}

export enum AgentType {
  COMMANDER = 'commander',
  CODER = 'coder',
  REVIEWER = 'reviewer',
  TERMINAL = 'terminal',
  SEARCHER = 'searcher',
  TESTER = 'tester',
}

export interface Agent {
  id: string;
  type: AgentType;
  status: AgentStatus;
  currentTaskId?: string;
}

export interface Message {
  id: string;
  role: 'user' | 'assistant' | 'system' | 'tool';
  content: string;
  timestamp: number;
  metadata?: Record<string, string>;
}

export interface Task {
  id: string;
  type: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'cancelled' | 'paused';
  description: string;
  steps: Step[];
  currentStep: number;
  error?: string;
}

export interface Step {
  index: number;
  tool: string;
  action: string;
  argsJson: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  resultJson?: string;
  error?: string;
}

export interface Session {
  id: string;
  projectPath: string;
  createdAt: string;
  updatedAt: string;
  messages: Message[];
  tasks: Task[];
  state: SessionState;
}

export interface SessionState {
  variables: Record<string, string>;
  activeAgents: string[];
}

// Log types
export interface LogEntry {
  id: string;
  timestamp: number;
  level: 'info' | 'warn' | 'error' | 'debug';
  source: string;
  message: string;
  data?: unknown;
}

// File tree types
export interface FileTreeNode {
  name: string;
  path: string;
  isDirectory: boolean;
  children?: FileTreeNode[];
}

// gRPC types
export interface GrpcConfig {
  host: string;
  port: number;
}