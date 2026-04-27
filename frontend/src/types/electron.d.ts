/**
 * Type declarations for Electron IPC APIs exposed via preload script.
 */

export interface ElectronAPI {
  window: {
    minimize: () => Promise<void>;
    maximize: () => Promise<void>;
    close: () => Promise<void>;
    isMaximized: () => Promise<boolean>;
    onMaximizeChange: (callback: (isMaximized: boolean) => void) => void;
  };
  backend: {
    start: () => Promise<{ success: boolean }>;
    stop: () => Promise<{ success: boolean }>;
    status: () => Promise<{ running: boolean; port: number }>;
    onLog: (callback: (data: { level: string; message: string }) => void) => void;
    onError: (callback: (data: { message: string }) => void) => void;
    onExit: (callback: (data: { code: number }) => void) => void;
  };
  project: {
    open: () => Promise<{ path: string | null }>;
    onOpen: (callback: (path: string) => void) => void;
  };
  agent: {
    start: () => Promise<void>;
    stop: () => Promise<void>;
    onStart: (callback: () => void) => void;
    onStop: (callback: () => void) => void;
    onMessage: (callback: (data: { sessionId: string; content: string }) => void) => void;
    sendMessage: (sessionId: string, content: string) => Promise<{ success: boolean }>;
    createSession: (projectPath: string) => Promise<{ success: boolean }>;
  };
  logs: {
    show: () => Promise<void>;
    onShow: (callback: () => void) => void;
  };
}

declare global {
  interface Window {
    electronAPI: ElectronAPI;
  }
}

export {};