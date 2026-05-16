## 1. 修改 Electron 启动逻辑

- [x] 1.1 修改 `electron/main.js` 的 `startBackend()` 函数，添加嵌入式 Python 检测逻辑
- [x] 1.2 实现嵌入式 Python 优先、PyInstaller exe 回退的启动策略
- [x] 1.3 添加启动命令日志输出便于调试

## 2. 创建嵌入式 Python 准备脚本

- [x] 2.1 创建 `scripts/prepare-embedded-python.js` 脚本
- [x] 2.2 实现 Python 3.9.13 embeddable 下载功能
- [x] 2.3 实现 pip.ini 配置（启用包安装）
- [x] 2.4 实现依赖安装（requirements.txt）
- [x] 2.5 实现不必要文件清理（Lib/test, Scripts, Doc 等）

## 3. 修改打包配置

- [x] 3.1 修改 `package.json` 的 `extraResources` 配置
- [x] 3.2 移除单文件 exe 复制，改为目录分发
- [x] 3.3 添加 `prepare:python` npm script
- [x] 3.4 更新 `build:win` script 包含 prepare:python 步骤

## 4. 测试验证

- [x] 4.1 运行 `npm run prepare:python` 准备嵌入式 Python 环境
- [x] 4.2 运行 `npm run dev:electron` 验证开发模式启动
- [x] 4.3 运行 `npm run build:win` 打包应用
- [x] 4.4 测试打包后 exe 的后端启动和 API 响应