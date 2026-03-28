const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

class McpServiceManager {
  constructor(electronApp) {
    this.electronApp = electronApp;
    this.processes = new Map();
    this.configDir = null;
  }

  async initialize() {
    const userDataPath = this.electronApp.getPath('userData');
    this.configDir = path.join(userDataPath, 'mcp-config');
    
    if (!fs.existsSync(this.configDir)) {
      fs.mkdirSync(this.configDir, { recursive: true });
    }
    
    console.log('[MCP] Manager initialized, config dir:', this.configDir);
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

  async startService(service) {
    if (this.processes.has(service.id)) {
      console.log(`[MCP] Service ${service.name} already running`);
      return { success: true, message: 'Service already running' };
    }

    const serviceDir = path.join(__dirname, '../../mcp', service.name);
    
    if (!fs.existsSync(serviceDir)) {
      console.error(`[MCP] Service directory not found: ${serviceDir}`);
      return { success: false, message: 'Service directory not found' };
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

    const distPath = path.join(serviceDir, 'dist/index.js');
    if (!fs.existsSync(distPath)) {
      return { success: false, message: 'Service not built. Run npm run build in mcp directory.' };
    }

    const args = [distPath];
    
    const env = {
      ...process.env,
      MCP_CONFIG_PATH: configPath,
    };

    const child = spawn('node', args, {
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
    });

    console.log(`[MCP] Service ${service.name} started on port ${service.port}`);
    return { success: true, message: `Service started on port ${service.port}` };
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
