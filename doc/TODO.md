# TODO

## Electron 打包优化

- [ ] 使用 PyInstaller 将 Python 后端打包成独立可执行文件
- [ ] 修改 `electron/main.js`，在生产模式下使用打包后的可执行文件而非直接调用 `python` 命令
- [ ] 更新 `package.json` 中的 `build.extraResources` 配置，引入打包后的可执行文件
- [ ] 测试 Windows 和 Mac 平台下的打包与安装流程

## 自动更新（GitHub Releases + electron-updater）

- [ ] 安装 `electron-updater` 依赖
- [ ] 在 `package.json` 中添加 `publish` 配置，指定 GitHub Releases 作为更新源
- [ ] 在 `electron/main.js` 中集成自动更新逻辑（检查、下载、安装）
- [ ] 配置 GitHub Actions CI/CD，打 tag 时自动构建并发布 Release
- [ ] 测试自动更新流程
