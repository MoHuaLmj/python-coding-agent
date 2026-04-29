/**
 * Hook for window controls (minimize, maximize, close).
 * Only available in Electron environment.
 */

import { useCallback } from 'react';

export function useWindowControls() {
  const minimize = useCallback(() => {
    window.electronAPI?.window.minimize();
  }, []);

  const maximize = useCallback(() => {
    window.electronAPI?.window.maximize();
  }, []);

  const close = useCallback(() => {
    window.electronAPI?.window.close();
  }, []);

  const isMaximized = useCallback(() => {
    return window.electronAPI?.window.isMaximized() || false;
  }, []);

  const toggleMaximize = useCallback(() => {
    if (isMaximized()) {
      window.electronAPI?.window.unmaximize();
    } else {
      window.electronAPI?.window.maximize();
    }
  }, [isMaximized]);

  return {
    minimize,
    maximize,
    close,
    isMaximized,
    toggleMaximize,
  };
}