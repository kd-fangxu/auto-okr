const { app, BrowserWindow, ipcMain } = require('electron')
const path = require('path')
const { spawn } = require('child_process')
const http = require('http')

let mainWindow
let backendProcess

function waitForBackend(retries = 30, interval = 1000) {
  return new Promise((resolve, reject) => {
    const check = (remaining) => {
      if (remaining <= 0) {
        reject(new Error('Backend failed to start'))
        return
      }

      http.get('http://127.0.0.1:8000/', (res) => {
        if (res.statusCode === 200) {
          console.log('Backend is ready')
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
  mainWindow = new BrowserWindow({
    width: 1400,
    height: 900,
    webPreferences: {
      nodeIntegration: false,
      contextIsolation: true,
      preload: path.join(__dirname, 'preload.js'),
    },
  })

  if (process.env.NODE_ENV === 'development') {
    mainWindow.loadURL('http://localhost:5173')
    mainWindow.webContents.openDevTools()
  } else {
    mainWindow.loadFile(path.join(__dirname, '../frontend/dist/index.html'))
  }

  mainWindow.on('closed', () => {
    mainWindow = null
  })
}

function startBackend() {
  let backendExecutable
  let backendArgs
  let backendCwd

  if (process.env.NODE_ENV === 'development') {
    // 开发模式：使用 Python 运行
    backendExecutable = 'python'
    backendArgs = ['-m', 'uvicorn', 'app.main:app', '--host', '127.0.0.1', '--port', '8000']
    backendCwd = path.join(__dirname, '../backend')
  } else {
    // 生产模式：使用 PyInstaller 打包后的可执行文件
    backendExecutable = path.join(process.resourcesPath, 'backend', 'auto-okr-backend.exe')
    backendArgs = []
    backendCwd = path.join(process.resourcesPath, 'backend')
  }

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

app.whenReady().then(async () => {
  startBackend()
  
  try {
    await waitForBackend()
    console.log('Backend started successfully')
  } catch (error) {
    console.error('Backend startup failed:', error)
  }
  
  createWindow()

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      createWindow()
    }
  })
})

app.on('window-all-closed', () => {
  if (backendProcess) {
    backendProcess.kill()
  }
  if (process.platform !== 'darwin') {
    app.quit()
  }
})

app.on('before-quit', () => {
  if (backendProcess) {
    backendProcess.kill()
  }
})