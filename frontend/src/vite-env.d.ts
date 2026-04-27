/// <reference types="vite/client" />

interface Window {
  electronAPI: {
    minimize: () => Promise<void>;
    maximize: () => Promise<void>;
    close: () => Promise<void>;
    grpc: {
      connect: (endpoint: string) => Promise<void>;
      agent: {
        sendMessage: (sessionId: string, message: string) => Promise<void>;
        getStatus: (sessionId: string) => Promise<void>;
        cancelTask: (taskId: string) => Promise<void>;
      };
      stream: {
        subscribe: (channel: string, callback: (data: unknown) => void) => void;
        unsubscribe: (channel: string) => void;
      };
    };
    file: {
      openProject: () => Promise<string>;
      readFile: (path: string) => Promise<string>;
      writeFile: (path: string, content: string) => Promise<void>;
    };
  };
}