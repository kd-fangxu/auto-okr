const { app, BrowserWindow, ipcMain, Menu, Tray, dialog } = require('electron')
const path = require('path')
const { spawn } = require('child_process')
const http = require('http')
const { McpServiceManager } = require('./mcp-manager.js')
const { autoUpdater } = require('electron-updater')

let mainWindow
let tray
let backendProcess
let mcpManager
const DEFAULT_PORT = 8000
let backendPort = DEFAULT_PORT

// 中文菜单模板
const menuTemplate = [
  {
    label: '文件',
    submenu: [
      { label: '新建窗口', accelerator: 'CmdOrCtrl+N', click: () => createWindow() },
      { type: 'separator' },
      { label: '退出', accelerator: 'CmdOrCtrl+Q', click: () => app.quit() }
    ]
  },
  {
    label: '编辑',
    submenu: [
      { label: '撤销', accelerator: 'CmdOrCtrl+Z', role: 'undo' },
      { label: '重做', accelerator: 'Shift+CmdOrCtrl+Z', role: 'redo' },
      { type: 'separator' },
      { label: '剪切', accelerator: 'CmdOrCtrl+X', role: 'cut' },
      { label: '复制', accelerator: 'CmdOrCtrl+C', role: 'copy' },
      { label: '粘贴', accelerator: 'CmdOrCtrl+V', role: 'paste' },
      { label: '全选', accelerator: 'CmdOrCtrl+A', role: 'selectAll' }
    ]
  },
  {
    label: '视图',
    submenu: [
      { label: '重新加载', accelerator: 'CmdOrCtrl+R', role: 'reload' },
      { label: '强制重新加载', accelerator: 'CmdOrCtrl+Shift+R', role: 'forceReload' },
      { label: '开发者工具', accelerator: 'F12', role: 'toggleDevTools' },
      { type: 'separator' },
      { label: '实际大小', accelerator: 'CmdOrCtrl+0', role: 'resetZoom' },
      { label: '放大', accelerator: 'CmdOrCtrl+Plus', role: 'zoomIn' },
      { label: '缩小', accelerator: 'CmdOrCtrl+-', role: 'zoomOut' },
      { type: 'separator' },
      { label: '全屏', accelerator: 'F11', role: 'togglefullscreen' }
    ]
  },
  {
    label: '窗口',
    submenu: [
      { label: '最小化', accelerator: 'CmdOrCtrl+M', role: 'minimize' },
      { label: '关闭', accelerator: 'CmdOrCtrl+W', role: 'close' }
    ]
  },
  {
    label: '帮助',
    submenu: [
      { label: '关于 Auto-OKR', click: () => {
        const { dialog } = require('electron')
        dialog.showMessageBox({
          type: 'info',
          title: '关于 Auto-OKR',
          message: 'Auto-OKR v1.0.0',
          detail: 'AI 驱动的工作报告生成工具'
        })
      }}
    ]
  }
]

ipcMain.handle('get-backend-port', () => {
  return backendPort
})

// 窗口控制
ipcMain.handle('minimize-window', () => {
  mainWindow?.minimize()
})

ipcMain.handle('maximize-window', () => {
  if (mainWindow?.isMaximized()) {
    mainWindow.unmaximize()
  } else {
    mainWindow?.maximize()
  }
})

ipcMain.handle('close-window', () => {
  mainWindow?.close()
})

ipcMain.handle('is-maximized', () => {
  return mainWindow?.isMaximized()
})

function waitForBackend(retries = 30, interval = 1000) {
  return new Promise((resolve, reject) => {
    const check = (remaining) => {
      if (remaining <= 0) {
        reject(new Error('Backend failed to start'))
        return
      }

      http.get(`http://127.0.0.1:${backendPort}/`, (res) => {
        if (res.statusCode === 200) {
          console.log(`Backend is ready on port ${backendPort}`)
          resolve()
        } else {
          setTimeout(() => check(remaining - 1), interval)
        }
      }).on('error', () => {
        setTimeout(() => check(remaining - 1), interval)
      })
    }
    check(retries)
  })
}

function createWindow() {
  const windowOptions = {
    width: 1400,
    height: 900,
    frame: false,
    titleBarStyle: 'hidden',
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
    },
  }

  // 尝试设置图标
  const iconPath = process.env.NODE_ENV === 'development' 
    ? path.join(__dirname, '../build/icon.png')
    : path.join(process.resourcesPath, 'icon.png')
  
  try {
    const fs = require('fs')
    if (fs.existsSync(iconPath)) {
      windowOptions.icon = iconPath
    }
  } catch (e) {}

  mainWindow = new BrowserWindow(windowOptions)

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5173')
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(path.join(__dirname, '../frontend/dist/index.html'))
  }

  // 关闭时最小化到托盘
  mainWindow.on('close', (event) => {
    if (!app.isQuitting) {
      event.preventDefault()
      mainWindow.hide()
      if (process.platform === 'win32') {
        mainWindow.setSkipTaskbar(true)
      }
      // 显示托盘通知
      if (tray) {
        tray.displayBalloon({
          title: 'Auto-OKR',
          content: '程序已最小化到系统托盘，仍在后台运行'
        })
      }
    }
  })

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

function createTray() {
  const iconPath = process.env.NODE_ENV === 'development' 
    ? path.join(__dirname, '../build/icon.ico')
    : path.join(process.resourcesPath, 'icon.ico')

  try {
    const fs = require('fs')
    if (fs.existsSync(iconPath)) {
      tray = new Tray(iconPath)
    } else {
      // Try png as fallback
      const pngPath = iconPath.replace('.ico', '.png')
      if (fs.existsSync(pngPath)) {
        tray = new Tray(pngPath)
      } else {
        // Use default electron icon
        tray = new Tray(path.join(__dirname, '../build/icon.ico'))
      }
    }
  } catch (e) {
    console.error('Failed to create tray:', e)
    return
  }

  const contextMenu = Menu.buildFromTemplate([
    { 
      label: '显示窗口', 
      click: () => {
        if (mainWindow) {
          mainWindow.show()
          mainWindow.focus()
          if (process.platform === 'win32') {
            mainWindow.setSkipTaskbar(false)
          }
        }
      }
    },
    { type: 'separator' },
    { 
      label: '退出', 
      click: () => {
        app.isQuitting = true
        app.quit()
      }
    }
  ])

  tray.setToolTip('Auto-OKR v1.1.0')
  tray.setContextMenu(contextMenu)
  
  tray.on('double-click', () => {
    if (mainWindow) {
      mainWindow.show()
      mainWindow.focus()
      if (process.platform === 'win32') {
        mainWindow.setSkipTaskbar(false)
      }
    }
  })

  tray.on('click', () => {
    if (mainWindow) {
      mainWindow.show()
      mainWindow.focus()
      if (process.platform === 'win32') {
        mainWindow.setSkipTaskbar(false)
      }
    }
  })
}

function checkPort(port) {
  return new Promise((resolve) => {
    const server = require('net').createServer()
    server.once('error', () => resolve(false))
    server.once('listening', () => {
      server.close()
      resolve(true)
    })
    server.listen(port)
  })
}

async function findAvailablePort(startPort) {
  for (let port = startPort; port < startPort + 100; port++) {
    if (await checkPort(port)) {
      return port
    }
  }
  throw new Error('No available port found')
}

function startBackend() {
  let backendExecutable
  let backendArgs
  let backendCwd

  // 用户数据目录
  const userDataPath = app.getPath('userData')
  const dataDir = path.join(userDataPath, 'data')
  const backendDir = path.join(process.resourcesPath, 'backend')

  if (process.env.NODE_ENV === 'development') {
    // 开发模式：使用系统 Python
    backendExecutable = 'python'
    backendArgs = [
      path.join(__dirname, '../backend/run_backend.py'),
      '--host', '0.0.0.0',
      '--port', String(backendPort),
      '--data-dir', dataDir
    ]
    backendCwd = path.join(__dirname, '../backend')
    console.log(`[Backend] Using system Python (dev mode)`)
  } else {
    // 生产模式：只使用嵌入式 Python
    const embeddedPython = path.join(backendDir, 'python39', 'python.exe')
    const runBackendScript = path.join(backendDir, 'run_backend.py')

    if (require('fs').existsSync(embeddedPython)) {
      console.log(`[Backend] Using embedded Python: ${embeddedPython}`)
      backendExecutable = embeddedPython
      backendArgs = [runBackendScript, '--port', String(backendPort), '--data-dir', dataDir]
      backendCwd = backendDir
    } else {
      console.error('[Backend] Embedded Python not found!')
    }
  }

  console.log(`[Backend] Data directory: ${dataDir}`)
  console.log(`[Backend] Starting: ${backendExecutable} ${backendArgs.join(' ')}`)

  backendProcess = spawn(backendExecutable, backendArgs, {
    cwd: backendCwd,
    stdio: 'pipe',
  })

  backendProcess.stdout.on('data', (data) => {
    console.log(`Backend: ${data}`)
  })

  backendProcess.stderr.on('data', (data) => {
    console.error(`Backend Error: ${data}`)
  })

  backendProcess.on('close', (code) => {
    console.log(`Backend process exited with code ${code}`)
  })
}

// 请求单实例锁定
const gotTheLock = app.requestSingleInstanceLock()

if (!gotTheLock) {
  // 已经有实例在运行，退出
  app.quit()
} else {
  // 当前是第一个实例，监听第二个实例的启动
  app.on('second-instance', (event, commandLine, workingDirectory) => {
    // 当第二个实例启动时，聚焦到主窗口
    if (mainWindow) {
      if (mainWindow.isMinimized()) {
        mainWindow.restore()
      }
      mainWindow.show()
      mainWindow.focus()
    }
  })
}

app.whenReady().then(async () => {
  // 设置中文菜单
  const menu = Menu.buildFromTemplate(menuTemplate)
  Menu.setApplicationMenu(menu)

  // 查找可用端口
  if (!(await checkPort(DEFAULT_PORT))) {
    console.log(`Port ${DEFAULT_PORT} is in use, finding alternative...`)
    backendPort = await findAvailablePort(DEFAULT_PORT + 1)
  }
  console.log(`Using backend port: ${backendPort}`)

  startBackend()
  
  try {
    await waitForBackend()
    console.log('Backend started successfully')
  } catch (error) {
    console.error('Backend startup failed:', error)
  }

  // 自动更新配置
  autoUpdater.autoDownload = false
  autoUpdater.autoInstallOnAppQuit = true

  // 检查更新
  autoUpdater.checkForUpdatesAndNotify()

  // 监听更新事件
  autoUpdater.on('update-available', (info) => {
    console.log(`发现新版本 ${info.version}，正在下载...`)
    dialog.showMessageBox({
      type: 'info',
      title: '发现新版本',
      message: `新版本 ${info.version} 已下载完成，将在重启后安装`,
      buttons: ['确定']
    })
  })

  autoUpdater.on('update-downloaded', (info) => {
    console.log(`版本 ${info.version} 下载完成`)
    autoUpdater.quitAndInstall()
  })

  autoUpdater.on('error', (err) => {
    console.error('自动更新错误:', err)
  })

  // 初始化 MCP 管理器
  mcpManager = new McpServiceManager(app)
  await mcpManager.initialize()
  
  // 从后端获取已启用的 MCP 服务并启动
  try {
    const services = await fetchMcpServices()
    for (const service of services) {
      if (service.enabled) {
        console.log(`[MCP] Starting service: ${service.name}`)
        await mcpManager.startService(service)
      }
    }
  } catch (error) {
    console.error('[MCP] Failed to load MCP services:', error)
  }
  
  // 注册 MCP 服务的 IPC handlers
  ipcMain.handle('mcp:get-services', async () => {
    try {
      return await fetchMcpServices()
    } catch (error) {
      console.error('[MCP] Failed to get services:', error)
      return []
    }
  })
  
  ipcMain.handle('mcp:start-service', async (event, serviceId) => {
    try {
      const services = await fetchMcpServices()
      const service = services.find(s => s.id === serviceId)
      if (!service) {
        return { success: false, message: 'Service not found' }
      }
      return await mcpManager.startService(service)
    } catch (error) {
      return { success: false, message: error.message }
    }
  })
  
  ipcMain.handle('mcp:stop-service', async (event, serviceId) => {
    try {
      return await mcpManager.stopService(serviceId)
    } catch (error) {
      return { success: false, message: error.message }
    }
  })
  
  ipcMain.handle('mcp:get-status', async (event, serviceId) => {
    try {
      return mcpManager.getServiceStatus(serviceId)
    } catch (error) {
      return { running: false }
    }
  })

  ipcMain.handle('mcp:get-config', async (event, serviceName, serviceConfig) => {
    try {
      const config = mcpManager.generateClientConfig(serviceName, serviceConfig)
      return config ? { success: true, config } : { success: false, message: 'No valid server found' }
    } catch (error) {
      return { success: false, message: error.message }
    }
  })

  createWindow()
  createTray()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    } else if (mainWindow) {
      mainWindow.show()
    }
  })
})

app.on('window-all-closed', () => {
  // 不退出，保持托盘运行
  if (process.platform === 'darwin') {
    // Mac 上保持运行
  }
})

app.on('before-quit', () => {
  app.isQuitting = true
  if (backendProcess) {
    backendProcess.kill()
  }
  if (mcpManager) {
    mcpManager.stopAll()
  }
})

async function fetchMcpServices() {
  return new Promise((resolve, reject) => {
    http.get(`http://127.0.0.1:${backendPort}/api/mcp-services`, (res) => {
      let data = ''
      res.on('data', chunk => data += chunk)
      res.on('end', () => {
        try {
          resolve(JSON.parse(data))
        } catch (e) {
          reject(e)
        }
      })
    }).on('error', reject)
  })
}