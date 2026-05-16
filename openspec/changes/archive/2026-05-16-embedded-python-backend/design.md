## Context

### 背景

当前后端使用 PyInstaller 打包成单文件 `auto-okr-backend.exe` (69MB)，存在启动问题：进程 exit code 0 但无输出，应用假死。PyInstaller 在处理 FastAPI 的 async lifespan 事件时存在兼容性问题。

### 当前状态

- **打包方式**：PyInstaller 单文件打包
- **启动方式**：`spawn(backendExe, args)` 直接运行 exe
- **问题**：exit code 0 无输出，后端服务未启动

### 约束

- 后端需要 FastAPI + uvicorn + 多个 AI 相关依赖（langchain 等）
- Electron 应用运行在 Windows 上
- 目标用户是办公人员，需要"开箱即用"

## Goals / Non-Goals

**Goals:**
- 解决 PyInstaller 打包后端启动失败的问题
- 实现稳定的嵌入式 Python 分发方案
- 保持回退机制，确保兼容性

**Non-Goals:**
- 不改变后端的功能逻辑
- 不优化后端代码或性能
- 不支持 macOS/Linux 的嵌入式 Python（仅 Windows）

## Decisions

### Decision 1: 嵌入式 Python 方案优于系统 Python 检测

**选择**：采用嵌入式 Python 作为主要方案

**理由**：
- 桌面应用不应强制要求用户安装 Python
- 嵌入式 Python 版本固定，稳定可控
- PyInstaller exe 作为最终回退

**替代方案考虑**：
- 系统 Python 优先：用户体验差（需预装），版本不可控
- 仅用 PyInstaller：存在启动问题，无法修复

### Decision 2: 目录分发优于单文件打包

**选择**：后端以目录形式分发

**结构**：
```
resources/backend/
├── python39/          # 嵌入式 Python (~25-30MB)
├── app/                # 后端源码 (~5MB)
├── run_backend.py      # 启动脚本
└── data/               # 用户数据
```

**理由**：
- 嵌入式 Python 需要目录结构
- 无需 PyInstaller 的复杂配置
- 易于调试和故障排查

### Decision 3: 启动优先级检测

**选择**：嵌入式 Python → PyInstaller exe

**检测逻辑**：
```javascript
// 1. 优先使用嵌入式 Python
const embeddedPython = path.join(backendDir, 'python39', 'python.exe')
if (fs.existsSync(embeddedPython)) {
  // 使用嵌入式 Python
}

// 2. 回退到 PyInstaller exe
const pyInstallerExe = path.join(backendDir, 'auto-okr-backend.exe')
if (fs.existsSync(pyInstallerExe)) {
  // 使用 PyInstaller exe
}
```

**理由**：
- 嵌入式 Python 更稳定（无 PyInstaller 启动问题）
- PyInstaller exe 作为兼容性兜底

### Decision 4: 使用 run_backend.py 作为入口

**选择**：嵌入式 Python 调用 `run_backend.py` 而非直接调用 `app.main`

**理由**：
- `run_backend.py` 已经实现了命令行参数解析和 uvicorn 启动
- 可以复用于开发模式
- 统一入口便于维护

## Risks / Trade-offs

| Risk | Impact | Mitigation |
|------|--------|------------|
| 嵌入式 Python 体积较大 (~30MB) | 用户下载时间增加 | Python 版本 3.9.13 精简后约 25-30MB，可接受 |
| 第三方依赖安装失败 | 环境无法准备 | 使用预配置的虚拟环境备份 |
| 嵌入式 Python 启动失败 | 应用无法使用后端 | 回退到 PyInstaller exe |
| 打包流程复杂度增加 | 构建时间延长 | npm script 自动化处理 |

## Migration Plan

### Phase 1: 修改 Electron 启动逻辑
1. 修改 `electron/main.js` 的 `startBackend()` 函数
2. 添加嵌入式 Python 检测逻辑
3. 保留 PyInstaller exe 回退机制

### Phase 2: 创建嵌入式 Python 准备脚本
1. 创建 `scripts/prepare-embedded-python.js`
2. 实现 Python embeddable 下载和配置
3. 实现依赖安装和清理

### Phase 3: 修改打包配置
1. 修改 `package.json` 的 `extraResources`
2. 移除单文件 exe，改为目录分发
3. 添加 `prepare:python` npm script

### Phase 4: 测试验证
1. 运行 `npm run prepare:python` 准备环境
2. 运行 `npm run dev:electron` 验证开发模式
3. 运行 `npm run build:win` 打包
4. 测试打包后的 exe 启动

## Open Questions

1. **Python 版本选择**：是否使用 Python 3.9.13 或更高版本？
2. **依赖清理策略**：哪些标准库模块可以安全删除？
3. **回退触发条件**：如何判断嵌入式 Python 启动失败并触发回退？