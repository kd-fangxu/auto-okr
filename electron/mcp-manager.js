const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

class McpServiceManager {
  constructor(electronApp) {
    this.electronApp = electronApp;
    this.processes = new Map();
    this.configDir = null;
    this.mcpBaseDir = null;
  }

  async initialize() {
    const userDataPath = this.electronApp.getPath('userData');
    this.configDir = path.join(userDataPath, 'mcp-config');
    
    if (!fs.existsSync(this.configDir)) {
      fs.mkdirSync(this.configDir, { recursive: true });
    }
    
    // 确定 MCP 基础目录：开发模式 vs 生产模式
    const isDev = process.env.NODE_ENV === 'development' || !this.electronApp.isPackaged;
    
    if (isDev) {
      // 开发模式：项目根目录
      this.mcpBaseDir = path.join(__dirname, '../../mcp');
    } else {
      // 生产模式：extraResources 中的 mcp 目录
      this.mcpBaseDir = path.join(process.resourcesPath, 'mcp');
    }
    
    console.log('[MCP] Manager initialized');
    console.log('[MCP] Config dir:', this.configDir);
    console.log('[MCP] MCP base dir:', this.mcpBaseDir);
  }

  generateConfigFile(serviceName, config) {
    const configPath = path.join(this.configDir, `${serviceName}.env`);
    
    let content = '';
    if (config && typeof config === 'object') {
      for (const [key, value] of Object.entries(config)) {
        content += `${key}=${value}\n`;
      }
    }
    
    fs.writeFileSync(configPath, content);
    return configPath;
  }

  getServiceDir(serviceName) {
    return path.join(this.mcpBaseDir, serviceName);
  }

  getServiceType(serviceDir) {
    if (fs.existsSync(path.join(serviceDir, 'dist/index.js'))) {
      return 'node';
    }
    if (fs.existsSync(path.join(serviceDir, 'src/index.ts'))) {
      return 'node-ts';
    }
    if (fs.existsSync(path.join(serviceDir, 'src/server.py'))) {
      return 'python';
    }
    return null;
  }

  async installDependencies(serviceDir) {
    if (!fs.existsSync(path.join(serviceDir, 'package.json'))) {
      return;
    }
    if (fs.existsSync(path.join(serviceDir, 'node_modules'))) {
      return;
    }

    console.log(`[MCP] Installing dependencies in ${serviceDir}...`);
    return new Promise((resolve, reject) => {
      const child = spawn('npm', ['install'], {
        cwd: serviceDir,
        stdio: ['ignore', 'pipe', 'pipe'],
        shell: true,
      });

      let stdout = '';
      let stderr = '';
      child.stdout.on('data', (data) => { stdout += data.toString(); });
      child.stderr.on('data', (data) => { stderr += data.toString(); });

      child.on('close', (code) => {
        if (code === 0) {
          console.log(`[MCP] Dependencies installed successfully`);
          resolve();
        } else {
          console.error(`[MCP] Failed to install dependencies: ${stderr}`);
          reject(new Error(`npm install failed with code ${code}`));
        }
      });

      child.on('error', (err) => {
        console.error(`[MCP] npm install error:`, err);
        reject(err);
      });
    });
  }

  generateClientConfig(serviceName, serviceConfig) {
    const serviceDir = this.getServiceDir(serviceName);
    
    if (!fs.existsSync(serviceDir)) {
      return null;
    }

    let envConfig = {};
    if (serviceConfig) {
      try {
        envConfig = typeof serviceConfig === 'string' ? JSON.parse(serviceConfig) : serviceConfig;
      } catch (e) {
        console.error(`[MCP] Failed to parse config for ${serviceName}:`, e);
      }
    }

    let command, args;

    if (fs.existsSync(path.join(serviceDir, 'dist/index.js'))) {
      command = 'node';
      args = [path.join(serviceDir, 'dist/index.js')];
    } else if (fs.existsSync(path.join(serviceDir, 'src/index.ts'))) {
      command = 'npx';
      args = ['--prefix', serviceDir, 'tsx', path.join(serviceDir, 'src/index.ts')];
    } else if (fs.existsSync(path.join(serviceDir, 'src/server.py'))) {
      command = 'python3.11';
      args = ['-m', 'src.server'];
    } else {
      return null;
    }

    return {
      mcpServers: {
        [serviceName]: {
          command,
          args,
          env: envConfig
        }
      }
    };
  }

  async startService(service) {
    if (this.processes.has(service.id)) {
      console.log(`[MCP] Service ${service.name} already running`);
      return { success: true, message: 'Service already running' };
    }

    const serviceDir = this.getServiceDir(service.name);
    
    if (!fs.existsSync(serviceDir)) {
      console.error(`[MCP] Service directory not found: ${serviceDir}`);
      return { success: false, message: 'Service directory not found' };
    }

    const serviceType = this.getServiceType(serviceDir);
    if (!serviceType) {
      return { success: false, message: 'No valid MCP server found (dist/index.js, src/index.ts or src/server.py)' };
    }

    if (serviceType === 'node-ts') {
      try {
        await this.installDependencies(serviceDir);
      } catch (e) {
        return { success: false, message: `Failed to install dependencies: ${e.message}` };
      }
    }

    let config = {};
    try {
      if (service.config) {
        config = JSON.parse(service.config);
      }
    } catch (e) {
      console.error(`[MCP] Failed to parse config for ${service.name}:`, e);
    }

    const configPath = this.generateConfigFile(service.name, config);

    let command, args;
    if (serviceType === 'node' || serviceType === 'node-ts') {
      if (serviceType === 'node-ts') {
        const localTsx = path.join(serviceDir, 'node_modules', '.bin', 'tsx.cmd');
        if (fs.existsSync(localTsx)) {
          command = localTsx;
          args = [path.join(serviceDir, 'src/index.ts')];
        } else {
          command = 'npx';
          args = ['tsx', path.join(serviceDir, 'src/index.ts')];
        }
      } else {
        command = 'node';
        args = [path.join(serviceDir, 'dist/index.js')];
      }
    } else {
      command = 'python3.11';
      args = ['-m', 'src.server'];
    }
    
    const env = {
      ...process.env,
      MCP_CONFIG_PATH: configPath,
    };

    const child = spawn(command, args, {
      cwd: serviceDir,
      env,
      stdio: ['ignore', 'pipe', 'pipe'],
    });

    child.stdout.on('data', (data) => {
      console.log(`[MCP ${service.name}] ${data}`);
    });

    child.stderr.on('data', (data) => {
      console.error(`[MCP ${service.name} Error] ${data}`);
    });

    child.on('close', (code) => {
      console.log(`[MCP] Service ${service.name} exited with code ${code}`);
      this.processes.delete(service.id);
    });

    child.on('error', (err) => {
      console.error(`[MCP] Service ${service.name} error:`, err);
      this.processes.delete(service.id);
    });

    this.processes.set(service.id, {
      process: child,
      service: service,
      startedAt: new Date(),
      type: serviceType,
    });

    console.log(`[MCP] Service ${service.name} started (${serviceType})`);
    return { success: true, message: `Service started (${serviceType})` };
  }

  async stopService(serviceId) {
    const serviceInfo = this.processes.get(serviceId);
    if (!serviceInfo) {
      return { success: false, message: 'Service not running' };
    }

    serviceInfo.process.kill();
    this.processes.delete(serviceId);
    
    console.log(`[MCP] Service ${serviceInfo.service.name} stopped`);
    return { success: true, message: 'Service stopped' };
  }

  getServiceStatus(serviceId) {
    const serviceInfo = this.processes.get(serviceId);
    return {
      running: !!serviceInfo,
      startedAt: serviceInfo?.startedAt?.toISOString() || null,
      pid: serviceInfo?.process?.pid || null,
    };
  }

  getAllServiceStatus() {
    const status = {};
    for (const [id, info] of this.processes) {
      status[id] = {
        running: true,
        startedAt: info.startedAt?.toISOString() || null,
        pid: info.process?.pid || null,
      };
    }
    return status;
  }

  async stopAll() {
    for (const [id] of this.processes) {
      await this.stopService(id);
    }
  }
}

module.exports = { McpServiceManager };
