/**
 * Preload script for Electron.
 * Exposes safe IPC APIs to the renderer process via contextBridge.
 */

import { contextBridge, ipcRenderer } from 'electron';

// Type definitions for exposed APIs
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

// Expose APIs to renderer process
contextBridge.exposeInMainWorld('electronAPI', {
  window: {
    minimize: () => ipcRenderer.invoke('window:minimize'),
    maximize: () => ipcRenderer.invoke('window:maximize'),
    close: () => ipcRenderer.invoke('window:close'),
    isMaximized: () => ipcRenderer.invoke('window:isMaximized'),
    onMaximizeChange: (callback: (isMaximized: boolean) => void) => {
      ipcRenderer.on('window:maximizeChange', (_event, isMaximized) => callback(isMaximized));
    },
  },
  backend: {
    start: () => ipcRenderer.invoke('backend:start'),
    stop: () => ipcRenderer.invoke('backend:stop'),
    status: () => ipcRenderer.invoke('backend:status'),
    onLog: (callback: (data: { level: string; message: string }) => void) => {
      ipcRenderer.on('backend:log', (_event, data) => callback(data));
    },
    onError: (callback: (data: { message: string }) => void) => {
      ipcRenderer.on('backend:error', (_event, data) => callback(data));
    },
    onExit: (callback: (data: { code: number }) => void) => {
      ipcRenderer.on('backend:exit', (_event, data) => callback(data));
    },
  },
  project: {
    open: () => ipcRenderer.invoke('project:open'),
    onOpen: (callback: (path: string) => void) => {
      ipcRenderer.on('project:open', (_event, path) => callback(path));
    },
  },
  agent: {
    start: () => ipcRenderer.invoke('agent:start'),
    stop: () => ipcRenderer.invoke('agent:stop'),
    onStart: (callback: () => void) => {
      ipcRenderer.on('agent:start', () => callback());
    },
    onStop: (callback: () => void) => {
      ipcRenderer.on('agent:stop', () => callback());
    },
    onMessage: (callback: (data: { sessionId: string; content: string }) => void) => {
      ipcRenderer.on('agent:message', (_event, data) => callback(data));
    },
    sendMessage: (sessionId: string, content: string) =>
      ipcRenderer.invoke('agent:sendMessage', sessionId, content),
    createSession: (projectPath: string) =>
      ipcRenderer.invoke('agent:createSession', projectPath),
  },
  logs: {
    show: () => ipcRenderer.invoke('logs:show'),
    onShow: (callback: () => void) => {
      ipcRenderer.on('logs:show', () => callback());
    },
  },
} as ElectronAPI);