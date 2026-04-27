/**
 * Electron main process for Coding Agent desktop application.
 * Handles window management, IPC communication, and backend process management.
 */

import { app, BrowserWindow, ipcMain, dialog, Menu, Tray, shell } from 'electron';
import path from 'path';
import { fileURLToPath } from 'url';
import { spawn, ChildProcess } from 'child_process';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Global references to prevent garbage collection
let mainWindow: BrowserWindow | null = null;
let tray: Tray | null = null;
let backendProcess: ChildProcess | null = null;

// Configuration
const BACKEND_PORT = 50051;
const API_PORT = 8000;
const isDev = process.env.NODE_ENV === 'development' || !app.isPackaged;

/**
 * Create the main application window.
 */
function createWindow(): void {
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    minWidth: 1000,
    minHeight: 700,
    title: 'Coding Agent',
    backgroundColor: '#1a1a2e',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
    },
    show: false,
  });

  // Load the app
  if (isDev) {
    mainWindow.loadURL('http://localhost:5173');
    mainWindow.webContents.openDevTools();
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'));
  }

  // Show window when ready
  mainWindow.once('ready-to-show', () => {
    mainWindow?.show();
  });

  // Handle window close
  mainWindow.on('closed', () => {
    mainWindow = null;
  });

  // Handle external links
  mainWindow.webContents.setWindowOpenHandler(({ url }) => {
    shell.openExternal(url);
    return { action: 'deny' };
  });
}

/**
 * Create application menu.
 */
function createMenu(): void {
  const template: Electron.MenuItemConstructorOptions[] = [
    {
      label: 'File',
      submenu: [
        {
          label: 'Open Project',
          accelerator: 'CmdOrCtrl+O',
          click: async () => {
            const result = await dialog.showOpenDialog(mainWindow!, {
              properties: ['openDirectory'],
              title: 'Open Project Directory',
            });
            if (!result.canceled && result.filePaths[0]) {
              mainWindow?.webContents.send('project:open', result.filePaths[0]);
            }
          },
        },
        { type: 'separator' },
        {
          label: 'Exit',
          accelerator: 'CmdOrCtrl+Q',
          click: () => app.quit(),
        },
      ],
    },
    {
      label: 'Edit',
      submenu: [
        { role: 'undo' },
        { role: 'redo' },
        { type: 'separator' },
        { role: 'cut' },
        { role: 'copy' },
        { role: 'paste' },
        { role: 'selectAll' },
      ],
    },
    {
      label: 'View',
      submenu: [
        { role: 'reload' },
        { role: 'forceReload' },
        { role: 'toggleDevTools' },
        { type: 'separator' },
        { role: 'resetZoom' },
        { role: 'zoomIn' },
        { role: 'zoomOut' },
        { type: 'separator' },
        { role: 'togglefullscreen' },
      ],
    },
    {
      label: 'Agent',
      submenu: [
        {
          label: 'Start Agent',
          accelerator: 'CmdOrCtrl+Shift+A',
          click: () => mainWindow?.webContents.send('agent:start'),
        },
        {
          label: 'Stop Agent',
          accelerator: 'CmdOrCtrl+Shift+S',
          click: () => mainWindow?.webContents.send('agent:stop'),
        },
        { type: 'separator' },
        {
          label: 'View Logs',
          accelerator: 'CmdOrCtrl+L',
          click: () => mainWindow?.webContents.send('logs:show'),
        },
      ],
    },
    {
      label: 'Help',
      submenu: [
        {
          label: 'Documentation',
          click: () => shell.openExternal('https://github.com/coding-agent/docs'),
        },
        {
          label: 'About',
          click: () => {
            dialog.showMessageBox(mainWindow!, {
              type: 'info',
              title: 'About Coding Agent',
              message: 'Coding Agent v0.1.0',
              detail: 'An AI-powered coding assistant with multi-agent collaboration.',
            });
          },
        },
      ],
    },
  ];

  const menu = Menu.buildFromTemplate(template);
  Menu.setApplicationMenu(menu);
}

/**
 * Create system tray.
 */
function createTray(): void {
  // In production, use an actual icon
  // For now, we'll skip tray creation if no icon is available
  try {
    const iconPath = isDev
      ? path.join(__dirname, '../public/icon.png')
      : path.join(__dirname, '../dist/icon.png');

    tray = new Tray(iconPath);

    const contextMenu = Menu.buildFromTemplate([
      {
        label: 'Show Window',
        click: () => mainWindow?.show(),
      },
      {
        label: 'Start Agent',
        click: () => mainWindow?.webContents.send('agent:start'),
      },
      { type: 'separator' },
      {
        label: 'Quit',
        click: () => app.quit(),
      },
    ]);

    tray.setToolTip('Coding Agent');
    tray.setContextMenu(contextMenu);

    tray.on('click', () => {
      mainWindow?.show();
    });
  } catch {
    // Tray icon not available, skip
  }
}

/**
 * Start the backend Python service.
 */
function startBackend(): void {
  const backendPath = isDev
    ? path.join(__dirname, '../../backend')
    : path.join(__dirname, '../backend');

  const pythonPath = process.platform === 'win32' ? 'python' : 'python3';

  backendProcess = spawn(pythonPath, [
    '-m', 'uvicorn',
    'coding_agent.api.main:app',
    '--host', '127.0.0.1',
    '--port', API_PORT.toString(),
  ], {
    cwd: backendPath,
    env: {
      ...process.env,
      REDIS_URL: process.env.REDIS_URL || 'redis://localhost:6379',
      GRPC_PORT: BACKEND_PORT.toString(),
    },
    stdio: ['pipe', 'pipe', 'pipe'],
  });

  backendProcess.stdout?.on('data', (data) => {
    const message = data.toString();
    mainWindow?.webContents.send('backend:log', { level: 'info', message });
  });

  backendProcess.stderr?.on('data', (data) => {
    const message = data.toString();
    mainWindow?.webContents.send('backend:log', { level: 'error', message });
  });

  backendProcess.on('error', (error) => {
    mainWindow?.webContents.send('backend:error', { message: error.message });
  });

  backendProcess.on('exit', (code) => {
    if (code !== 0) {
      mainWindow?.webContents.send('backend:exit', { code });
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

/**
 * Setup IPC handlers for frontend communication.
 */
function setupIpcHandlers(): void {
  // Window controls
  ipcMain.handle('window:minimize', () => {
    mainWindow?.minimize();
  });

  ipcMain.handle('window:maximize', () => {
    if (mainWindow?.isMaximized()) {
      mainWindow.unmaximize();
    } else {
      mainWindow?.maximize();
    }
  });

  ipcMain.handle('window:close', () => {
    mainWindow?.close();
  });

  ipcMain.handle('window:isMaximized', () => {
    return mainWindow?.isMaximized() ?? false;
  });

  // Backend control
  ipcMain.handle('backend:start', () => {
    startBackend();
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
    const result = await dialog.showOpenDialog(mainWindow!, {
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
    mainWindow?.webContents.send('agent:message', { sessionId, content });
    return { success: true };
  });

  ipcMain.handle('agent:createSession', (_event, projectPath: string) => {
    mainWindow?.webContents.send('agent:createSession', { projectPath });
    return { success: true };
  });
}

// App lifecycle
app.whenReady().then(() => {
  setupIpcHandlers();
  createMenu();
  createWindow();
  createTray();
  startBackend();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  stopBackend();
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  stopBackend();
});

// Export for testing
export { createWindow, startBackend, stopBackend };