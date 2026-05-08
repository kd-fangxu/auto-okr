# 启动Jira MCP服务器的PowerShell脚本

# 切换到脚本所在目录
Set-Location -Path $PSScriptRoot

# 执行npm run mcp:start命令
npm run mcp:start

# npx @modelcontextprotocol/inspector npm run mcp:start
