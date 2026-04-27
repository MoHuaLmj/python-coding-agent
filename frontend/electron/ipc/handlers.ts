/**
 * IPC handlers for Electron main process.
 * Handles communication between renderer and main process.
 */

import { ipcMain, BrowserWindow, dialog, shell } from 'electron';
import { spawn, ChildProcess } from 'child_process';

let backendProcess: ChildProcess | null = null;
const API_PORT = 8000;

/**
 * Setup all IPC handlers.
 */
export function setupIpcHandlers(getMainWindow: () => BrowserWindow | null): void {
  // Window controls
  ipcMain.handle('window:minimize', () => {
    const win = getMainWindow();
    win?.minimize();
  });

  ipcMain.handle('window:maximize', () => {
    const win = getMainWindow();
    if (win?.isMaximized()) {
      win.unmaximize();
    } else {
      win?.maximize();
    }
  });

  ipcMain.handle('window:close', () => {
    const win = getMainWindow();
    win?.close();
  });

  ipcMain.handle('window:isMaximized', () => {
    const win = getMainWindow();
    return win?.isMaximized() ?? false;
  });

  // Backend control
  ipcMain.handle('backend:start', () => {
    startBackend(getMainWindow);
    return { success: true };
  });

  ipcMain.handle('backend:stop', () => {
    stopBackend();
    return { success: true };
  });

  ipcMain.handle('backend:status', () => {
    return {
      running: backendProcess !== null,
      port: API_PORT,
    };
  });

  // Project operations
  ipcMain.handle('project:open', async () => {
    const win = getMainWindow();
    if (!win) return { path: null };

    const result = await dialog.showOpenDialog(win, {
      properties: ['openDirectory'],
      title: 'Open Project Directory',
    });

    if (!result.canceled && result.filePaths[0]) {
      return { path: result.filePaths[0] };
    }
    return { path: null };
  });

  // Agent operations
  ipcMain.handle('agent:sendMessage', (_event, sessionId: string, content: string) => {
    const win = getMainWindow();
    win?.webContents.send('agent:message', { sessionId, content });
    return { success: true };
  });

  ipcMain.handle('agent:createSession', (_event, projectPath: string) => {
    const win = getMainWindow();
    win?.webContents.send('agent:createSession', { projectPath });
    return { success: true };
  });
}

/**
 * Start the backend Python service.
 */
function startBackend(getMainWindow: () => BrowserWindow | null): void {
  const pythonPath = process.platform === 'win32' ? 'python' : 'python3';

  backendProcess = spawn(pythonPath, [
    '-m', 'uvicorn',
    'coding_agent.api.main:app',
    '--host', '127.0.0.1',
    '--port', API_PORT.toString(),
  ], {
    cwd: process.cwd(),
    env: {
      ...process.env,
      REDIS_URL: process.env.REDIS_URL || 'redis://localhost:6379',
    },
    stdio: ['pipe', 'pipe', 'pipe'],
  });

  backendProcess.stdout?.on('data', (data) => {
    const win = getMainWindow();
    win?.webContents.send('backend:log', { level: 'info', message: data.toString() });
  });

  backendProcess.stderr?.on('data', (data) => {
    const win = getMainWindow();
    win?.webContents.send('backend:log', { level: 'error', message: data.toString() });
  });

  backendProcess.on('error', (error) => {
    const win = getMainWindow();
    win?.webContents.send('backend:error', { message: error.message });
  });

  backendProcess.on('exit', (code) => {
    if (code !== 0) {
      const win = getMainWindow();
      win?.webContents.send('backend:exit', { code });
    }
  });
}

/**
 * Stop the backend Python service.
 */
function stopBackend(): void {
  if (backendProcess) {
    backendProcess.kill();
    backendProcess = null;
  }
}

export { stopBackend };