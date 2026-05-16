/**
 * prepare-embedded-python.js
 *
 * 准备嵌入式 Python 环境
 * 1. 下载 Python 3.9.13 embeddable
 * 2. 解压到 backend/python39/
 * 3. 配置 pip.ini 启用包安装
 * 4. 安装 requirements.txt 依赖
 * 5. 清理不必要文件
 */

const fs = require('fs')
const path = require('path')
const { execSync } = require('child_process')

const PYTHON_VERSION = '3.9.13'
const PYTHON_ARCH = 'amd64'
const PYTHON_ZIP = `python-${PYTHON_VERSION}-embed-${PYTHON_ARCH}.zip`
const PYTHON_URL = `https://www.python.org/ftp/python/${PYTHON_VERSION}/${PYTHON_ZIP}`

const BACKEND_DIR = path.join(__dirname, '..', 'backend')
const PYTHON_DIR = path.join(BACKEND_DIR, 'python39')
const PYTHON_EXE = path.join(PYTHON_DIR, 'python.exe')

function log(message) {
  console.log(`[prepare-embedded-python] ${message}`)
}

function exists(dir) {
  try {
    return fs.existsSync(dir)
  } catch {
    return false
  }
}

function downloadFile(url, dest) {
  return new Promise((resolve, reject) => {
    log(`Downloading ${url}...`)
    const file = fs.createWriteStream(dest)
    const https = require('https')
    https.get(url, (response) => {
      if (response.statusCode === 301 || response.statusCode === 302) {
        const redirectUrl = response.headers.location
        log(`Redirecting to ${redirectUrl}...`)
        https.get(redirectUrl, (redirectResponse) => {
          if (redirectResponse.statusCode !== 200) {
            reject(new Error(`Download failed: ${redirectResponse.statusCode}`))
            return
          }
          redirectResponse.pipe(file)
          file.on('finish', () => {
            file.close()
            resolve()
          })
        }).on('error', (err) => {
          fs.unlink(dest, () => {})
          reject(err)
        })
      } else if (response.statusCode === 200) {
        response.pipe(file)
        file.on('finish', () => {
          file.close()
          resolve()
        })
      } else {
        reject(new Error(`Download failed: ${response.statusCode}`))
      }
    }).on('error', (err) => {
      fs.unlink(dest, () => {})
      reject(err)
    })
  })
}

function extractZip(source, dest) {
  log(`Extracting ${source} to ${dest}...`)

  // 使用 PowerShell 的 Expand-Archive 命令解压
  const psCommand = `Expand-Archive -Path "${source}" -DestinationPath "${dest}" -Force`
  log(`Running: ${psCommand}`)

  try {
    execSync(`powershell -Command "${psCommand}"`, {
      stdio: 'inherit',
      shell: true
    })
    log('Extraction complete')
  } catch (err) {
    log(`Extraction failed: ${err.message}`)
    throw err
  }
}

async function prepareEmbeddedPython() {
  log('Starting embedded Python preparation')
  log(`Backend directory: ${BACKEND_DIR}`)
  log(`Python directory: ${PYTHON_DIR}`)

  // 检查是否已有嵌入式 Python - 跳过下载但继续安装依赖
  const needsDownload = !exists(PYTHON_EXE)
  if (needsDownload) {
    log('Embedded Python not found, will download and install')
  } else {
    log('Embedded Python already exists')
    log(`Python executable: ${PYTHON_EXE}`)
  }

  if (needsDownload) {
    // 创建 backend 目录
    if (!exists(BACKEND_DIR)) {
      fs.mkdirSync(BACKEND_DIR, { recursive: true })
    }

    // 创建 python39 目录
    if (!exists(PYTHON_DIR)) {
      fs.mkdirSync(PYTHON_DIR, { recursive: true })
    }

    // 1. 下载 Python embeddable
    const zipPath = path.join(BACKEND_DIR, PYTHON_ZIP)
    log(`Downloading Python ${PYTHON_VERSION} embeddable...`)

    try {
      await downloadFile(PYTHON_URL, zipPath)
    } catch (err) {
      log(`Download failed: ${err.message}`)
      log('Please download manually from:')
      log(`https://www.python.org/ftp/python/${PYTHON_VERSION}/${PYTHON_ZIP}`)
      log(`And extract to: ${PYTHON_DIR}`)
      process.exit(1)
    }

    // 2. 解压
    try {
      extractZip(zipPath, PYTHON_DIR)
      fs.unlinkSync(zipPath)
    } catch (err) {
      log(`Extraction failed: ${err.message}`)
      process.exit(1)
    }

    // 3. 配置 python39._pth (启用 site 模块和 Lib/site-packages)
    const pthPath = path.join(PYTHON_DIR, 'python39._pth')
    const pthContent = `python39.zip
.
import site`
    fs.writeFileSync(pthPath, pthContent)
    log('Updated python39._pth to enable site module')

    // 3.1 引导 pip (下载 get-pip.py for Python 3.9)
    const getPipUrl = 'https://bootstrap.pypa.io/pip/3.9/get-pip.py'
    const getPipPath = path.join(BACKEND_DIR, 'get-pip.py')
    log('Bootstrapping pip...')
    try {
      await downloadFile(getPipUrl, getPipPath)
      const bootstrapCmd = `"${PYTHON_EXE}" "${getPipPath}"`
      log(`Running: ${bootstrapCmd}`)
      execSync(bootstrapCmd, {
        cwd: PYTHON_DIR,
        stdio: 'inherit',
        env: { ...process.env, PYTHONHOME: PYTHON_DIR }
      })
      fs.unlinkSync(getPipPath)
      log('pip bootstrapped successfully')
    } catch (err) {
      log(`Failed to bootstrap pip: ${err.message}`)
      log('Continuing without pip - you may need to install dependencies manually')
    }
  } else {
    log('Skipping Python download (already exists)')
  }

  // 4. 无论是否下载，都检查并安装依赖
  const requirementsPath = path.join(BACKEND_DIR, 'requirements.txt')
  if (exists(requirementsPath)) {
    log('Installing dependencies from requirements.txt...')
    try {
      const installCmd = `"${PYTHON_EXE}" -m pip install --only-binary :all: --no-warn-script-location -r "${requirementsPath}"`
      log(`Running: ${installCmd}`)
      execSync(installCmd, {
        cwd: PYTHON_DIR,
        stdio: 'inherit',
        env: { ...process.env, PYTHONHOME: PYTHON_DIR }
      })
      log('Dependencies installed')
    } catch (err) {
      log(`Failed to install dependencies: ${err.message}`)
      log('You may need to install dependencies manually after')
    }
  }

  // 5. 清理不必要文件 (但保留 Scripts 目录因为 pip 已安装)
  log('Cleaning up unnecessary files...')
  const patternsToRemove = [
    'Lib/test',
    'Lib/idlelib',
    'Doc',
    'python39.chm',
    'python.html',
    'pydoc.html',
    'pydoc.py',
    'pycon.ico',
    'py.ico'
  ]

  for (const pattern of patternsToRemove) {
    const fullPath = path.join(PYTHON_DIR, pattern)
    if (exists(fullPath)) {
      try {
        if (fs.statSync(fullPath).isDirectory()) {
          fs.rmSync(fullPath, { recursive: true })
        } else {
          fs.unlinkSync(fullPath)
        }
        log(`Removed: ${pattern}`)
      } catch (err) {
        log(`Failed to remove ${pattern}: ${err.message}`)
      }
    }
  }

  // 删除 DLLs 下不必要的文件 (保留 python*.dll 和 vcruntime*)
  const dllsDir = path.join(PYTHON_DIR, 'DLLs')
  if (exists(dllsDir)) {
    try {
      const dlls = fs.readdirSync(dllsDir)
      for (const dll of dlls) {
        if (!dll.startsWith('python') && !dll.startsWith('vcruntime')) {
          fs.unlinkSync(path.join(dllsDir, dll))
          log(`Removed DLL: ${dll}`)
        }
      }
    } catch (err) {
      log(`Failed to clean DLLs: ${err.message}`)
    }
  }

  log('Embedded Python preparation complete')
  log(`Python executable: ${PYTHON_EXE}`)

  // 验证 Python 可执行
  try {
    const versionCheck = execSync(`"${PYTHON_EXE}" --version`, { encoding: 'utf8' })
    log(`Python version: ${versionCheck.trim()}`)
  } catch (err) {
    log(`Failed to verify Python: ${err.message}`)
  }
}

// 运行
prepareEmbeddedPython().catch(err => {
  console.error(`[prepare-embedded-python] Error: ${err.message}`)
  process.exit(1)
})