/**
 * Hook for Electron IPC communication.
 * Provides typed interface to window.electronAPI.
 */

import { useEffect, useCallback, useRef } from 'react';
import type { ElectronAPI } from '../types/electron.d';

declare global {
  interface Window {
    electronAPI?: ElectronAPI;
  }
}

export function useElectron() {
  const apiRef = useRef<ElectronAPI | undefined>(window.electronAPI);

  useEffect(() => {
    apiRef.current = window.electronAPI;
  }, []);

  const isAvailable = useCallback(() => {
    return !!window.electronAPI;
  }, []);

  const readFile = useCallback(async (filePath: string, options?: { encoding?: string; start?: number; end?: number }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.file.read({
      file_path: filePath,
      encoding: options?.encoding || 'utf-8',
      start: options?.start,
      end: options?.end,
    });
  }, []);

  const writeFile = useCallback(async (filePath: string, content: string, options?: { create_dirs?: boolean }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.file.write({
      file_path: filePath,
      content,
      create_dirs: options?.create_dirs || false,
    });
  }, []);

  const listDirectory = useCallback(async (dirPath: string, options?: { recursive?: boolean }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.file.list({
      directory: dirPath,
      recursive: options?.recursive || false,
    });
  }, []);

  const searchFiles = useCallback(async (options: {
    directory: string;
    pattern: string;
    case_sensitive?: boolean;
    regex?: boolean;
  }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.file.search(options);
  }, []);

  const getFileTree = useCallback(async (rootPath: string, options?: { max_depth?: number }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.file.tree({
      root_path: rootPath,
      max_depth: options?.max_depth || 10,
    });
  }, []);

  const executeCommand = useCallback(async (command: string, options?: { working_directory?: string; timeout?: number }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.backend.command({
      command,
      working_directory: options?.working_directory,
      timeout: options?.timeout || 30,
    });
  }, []);

  const showSaveDialog = useCallback(async (options?: {
    title?: string;
    defaultPath?: string;
    filters?: Array<{ name: string; extensions: string[] }>;
  }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.dialog.showSaveDialog(options || {});
  }, []);

  const showOpenDialog = useCallback(async (options?: {
    title?: string;
    defaultPath?: string;
    filters?: Array<{ name: string; extensions: string[] }>;
    properties?: string[];
  }) => {
    if (!window.electronAPI) {
      throw new Error('Electron API not available');
    }
    return window.electronAPI.dialog.showOpenDialog(options || {});
  }, []);

  return {
    isAvailable,
    readFile,
    writeFile,
    listDirectory,
    searchFiles,
    getFileTree,
    executeCommand,
    showSaveDialog,
    showOpenDialog,
  };
}