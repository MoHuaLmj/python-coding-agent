/**
 * Tests for Electron type definitions and preload API.
 */

import { describe, it, expect } from 'vitest';
import type { ElectronAPI } from '../types/electron';

describe('ElectronAPI Interface Structure', () => {
  it('should have window API with minimize method', () => {
    type WindowAPI = ElectronAPI['window'];
    const hasMinimize: keyof WindowAPI = 'minimize';
    expect(hasMinimize).toBe('minimize');
  });

  it('should have window API with maximize method', () => {
    type WindowAPI = ElectronAPI['window'];
    const hasMaximize: keyof WindowAPI = 'maximize';
    expect(hasMaximize).toBe('maximize');
  });

  it('should have window API with close method', () => {
    type WindowAPI = ElectronAPI['window'];
    const hasClose: keyof WindowAPI = 'close';
    expect(hasClose).toBe('close');
  });

  it('should have window API with isMaximized method', () => {
    type WindowAPI = ElectronAPI['window'];
    const hasIsMaximized: keyof WindowAPI = 'isMaximized';
    expect(hasIsMaximized).toBe('isMaximized');
  });

  it('should have window API with onMaximizeChange method', () => {
    type WindowAPI = ElectronAPI['window'];
    const hasOnMaximizeChange: keyof WindowAPI = 'onMaximizeChange';
    expect(hasOnMaximizeChange).toBe('onMaximizeChange');
  });
});

describe('Backend API Structure', () => {
  it('should have backend API with start method', () => {
    type BackendAPI = ElectronAPI['backend'];
    const hasStart: keyof BackendAPI = 'start';
    expect(hasStart).toBe('start');
  });

  it('should have backend API with stop method', () => {
    type BackendAPI = ElectronAPI['backend'];
    const hasStop: keyof BackendAPI = 'stop';
    expect(hasStop).toBe('stop');
  });

  it('should have backend API with status method', () => {
    type BackendAPI = ElectronAPI['backend'];
    const hasStatus: keyof BackendAPI = 'status';
    expect(hasStatus).toBe('status');
  });

  it('should have backend API with onLog method', () => {
    type BackendAPI = ElectronAPI['backend'];
    const hasOnLog: keyof BackendAPI = 'onLog';
    expect(hasOnLog).toBe('onLog');
  });

  it('should have backend API with onError method', () => {
    type BackendAPI = ElectronAPI['backend'];
    const hasOnError: keyof BackendAPI = 'onError';
    expect(hasOnError).toBe('onError');
  });

  it('should have backend API with onExit method', () => {
    type BackendAPI = ElectronAPI['backend'];
    const hasOnExit: keyof BackendAPI = 'onExit';
    expect(hasOnExit).toBe('onExit');
  });
});

describe('Project API Structure', () => {
  it('should have project API with open method', () => {
    type ProjectAPI = ElectronAPI['project'];
    const hasOpen: keyof ProjectAPI = 'open';
    expect(hasOpen).toBe('open');
  });

  it('should have project API with onOpen method', () => {
    type ProjectAPI = ElectronAPI['project'];
    const hasOnOpen: keyof ProjectAPI = 'onOpen';
    expect(hasOnOpen).toBe('onOpen');
  });
});

describe('Agent API Structure', () => {
  it('should have agent API with start method', () => {
    type AgentAPI = ElectronAPI['agent'];
    const hasStart: keyof AgentAPI = 'start';
    expect(hasStart).toBe('start');
  });

  it('should have agent API with stop method', () => {
    type AgentAPI = ElectronAPI['agent'];
    const hasStop: keyof AgentAPI = 'stop';
    expect(hasStop).toBe('stop');
  });

  it('should have agent API with sendMessage method', () => {
    type AgentAPI = ElectronAPI['agent'];
    const hasSendMessage: keyof AgentAPI = 'sendMessage';
    expect(hasSendMessage).toBe('sendMessage');
  });

  it('should have agent API with createSession method', () => {
    type AgentAPI = ElectronAPI['agent'];
    const hasCreateSession: keyof AgentAPI = 'createSession';
    expect(hasCreateSession).toBe('createSession');
  });
});

describe('Logs API Structure', () => {
  it('should have logs API with show method', () => {
    type LogsAPI = ElectronAPI['logs'];
    const hasShow: keyof LogsAPI = 'show';
    expect(hasShow).toBe('show');
  });

  it('should have logs API with onShow method', () => {
    type LogsAPI = ElectronAPI['logs'];
    const hasOnShow: keyof LogsAPI = 'onShow';
    expect(hasOnShow).toBe('onShow');
  });
});

describe('Type Instantiation', () => {
  it('should allow creating mock API object', () => {
    const mockAPI: ElectronAPI = {
      window: {
        minimize: async () => {},
        maximize: async () => {},
        close: async () => {},
        isMaximized: async () => false,
        onMaximizeChange: () => {},
      },
      backend: {
        start: async () => ({ success: true }),
        stop: async () => ({ success: true }),
        status: async () => ({ running: false, port: 8000 }),
        onLog: () => {},
        onError: () => {},
        onExit: () => {},
      },
      project: {
        open: async () => ({ path: null }),
        onOpen: () => {},
      },
      agent: {
        start: async () => {},
        stop: async () => {},
        onStart: () => {},
        onStop: () => {},
        onMessage: () => {},
        sendMessage: async () => ({ success: true }),
        createSession: async () => ({ success: true }),
      },
      logs: {
        show: async () => {},
        onShow: () => {},
      },
    };

    expect(mockAPI).toBeDefined();
    expect(mockAPI.window).toBeDefined();
    expect(mockAPI.backend).toBeDefined();
    expect(mockAPI.project).toBeDefined();
    expect(mockAPI.agent).toBeDefined();
    expect(mockAPI.logs).toBeDefined();
  });
});