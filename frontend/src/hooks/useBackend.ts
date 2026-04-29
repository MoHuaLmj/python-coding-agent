/**
 * Hook for backend connection state and operations.
 */

import { useState, useEffect, useCallback } from 'react';
import { grpcClient } from '../services/grpc/client';

interface BackendStatus {
  connected: boolean;
  lastCheck: number;
  error?: string;
}

export function useBackend() {
  const [status, setStatus] = useState<BackendStatus>({
    connected: false,
    lastCheck: Date.now(),
  });

  const checkConnection = useCallback(async () => {
    setStatus(prev => ({ ...prev, lastCheck: Date.now() }));
    const connected = await grpcClient.connect();
    setStatus(prev => ({
      ...prev,
      connected,
      error: connected ? undefined : 'Failed to connect to backend',
    }));
    return connected;
  }, []);

  useEffect(() => {
    // Initial connection check
    checkConnection();

    // Periodic reconnection check (every 30 seconds)
    const interval = setInterval(() => {
      if (!status.connected) {
        checkConnection();
      }
    }, 30000);

    return () => clearInterval(interval);
  }, [checkConnection, status.connected]);

  const createSession = useCallback(async (projectPath: string) => {
    if (!status.connected) {
      await checkConnection();
    }
    return grpcClient.createSession(projectPath);
  }, [status.connected, checkConnection]);

  const sendMessage = useCallback(async (sessionId: string, content: string) => {
    return grpcClient.sendMessage(sessionId, content);
  }, []);

  const getAgentStatus = useCallback(async (agentType: string) => {
    return grpcClient.getAgentStatus(agentType);
  }, []);

  return {
    status,
    isConnected: status.connected,
    checkConnection,
    createSession,
    sendMessage,
    getAgentStatus,
  };
}