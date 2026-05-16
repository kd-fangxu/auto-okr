## Why

当前 PyInstaller 打包的 `auto-okr-backend.exe` (69MB) 存在启动问题：进程 exit code 0 但无输出，应用假死。根本原因是 PyInstaller 无法正确处理 FastAPI 的 async lifespan 事件，导致 uvicorn 服务器启动失败。

需要将后端打包方案从 PyInstaller 单文件改为嵌入式 Python + 目录分发，以获得更好的稳定性和启动速度。

## What Changes

- **新增**：嵌入式 Python 环境准备脚本 `scripts/prepare-embedded-python.js`
- **新增**：后端启动优先级检测逻辑（嵌入式 Python > PyInstaller exe）
- **修改**：`electron/main.js` 的 `startBackend()` 函数，添加嵌入式 Python 检测和回退机制
- **修改**：`package.json` 的打包配置，复制完整的后端目录结构而非单文件
- **保留**：PyInstaller exe 作为最终回退方案

## Capabilities

### New Capabilities

- **embedded-python-backend**：嵌入式 Python 后端分发
  - Python embeddable 发行版环境准备
  - 后端源码目录结构设计
  - Electron 启动逻辑优先级检测
  - 打包配置目录结构更新

### Modified Capabilities

- 无（当前修改不涉及现有功能的行为变更）

## Impact

- **代码**：
  - `electron/main.js` - 修改 `startBackend()` 函数
  - `package.json` - 修改 `extraResources` 配置
  - 新建 `scripts/prepare-embedded-python.js`
- **依赖**：无新增外部依赖
- **打包流程**：`npm run build:win` 行为不变，但 extraResources 配置改变
- **后端分发**：从单文件 exe 改为目录分发（约 70-90MB）