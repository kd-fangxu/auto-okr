<template>
  <div class="help-page">
    <h1>使用帮助</h1>
    
    <div class="help-section">
      <h2>快速开始</h2>
      <div class="help-card">
        <h3>1. 配置 AI 模型</h3>
        <p>进入「设置」页面，选择 AI 模型提供商（OpenAI、通义千问、智谱 AI、Kimi 等），填写 API Key 并测试连接。</p>
      </div>
      
      <div class="help-card">
        <h3>2. 添加 Git 项目</h3>
        <p>进入「项目」页面，点击「添加项目」，填写项目名称和本地 Git 仓库路径。</p>
      </div>
      
      <div class="help-card">
        <h3>3. 配置 Jira（可选）</h3>
        <p>进入「设置」页面，配置 Jira URL、用户名和密码，测试连接成功后即可在 Jira 看板中管理问题。</p>
      </div>
      
      <div class="help-card">
        <h3>4. 生成报告</h3>
        <p>进入「报告」页面，选择项目、报告类型（日报/周报/月报）和时间范围，点击「生成报告」。</p>
      </div>
    </div>

    <div class="help-section">
      <h2>功能说明</h2>
      
      <div class="help-card">
        <h3>仪表盘</h3>
        <p>查看项目统计、最近生成的报告和系统状态概览。</p>
      </div>
      
      <div class="help-card">
        <h3>Jira 看板</h3>
        <p>管理 Jira 问题，支持快捷搜索（我的待办、我的问题、未完成 Bug）、状态筛选、优先级排序。</p>
        <p>右键菜单可快速变更状态、创建 AI 流水线、复制 Jira 地址、关联本地项目。</p>
      </div>
      
      <div class="help-card">
        <h3>项目管理</h3>
        <p>管理 Git 项目，支持添加、编辑、删除和启用/禁用项目。</p>
      </div>
      
      <div class="help-card">
        <h3>报告生成</h3>
        <p>基于 Git 提交记录，AI 自动生成日报、周报或月报。支持 Markdown 编辑和导出。</p>
      </div>
      
      <div class="help-card">
        <h3>模板管理</h3>
        <p>自定义 AI 提示词模板，控制报告生成的风格和内容结构。</p>
      </div>
      
      <div class="help-card">
        <h3>后台运行</h3>
        <p>关闭主窗口后程序保持后台运行，可通过系统托盘图标快速访问。在「设置」中可配置后台运行行为。</p>
      </div>
    </div>

    <div class="help-section">
      <h2>常见问题</h2>
      
      <div class="help-card">
        <h3>Q: Jira 测试连接返回 "Not Found"？</h3>
        <p>A: 请检查 Jira URL 是否正确（不要带末尾斜杠），用户名和密码是否正确。支持 Jira 6.x 及以上版本。</p>
      </div>
      
      <div class="help-card">
        <h3>Q: 为什么生成报告时提示"无提交记录"？</h3>
        <p>A: 请检查：1) 项目路径是否正确；2) 指定时间范围内是否有 Git 提交；3) Git 仓库是否可访问。</p>
      </div>
      
      <div class="help-card">
        <h3>Q: 如何修改默认模板？</h3>
        <p>A: 进入「模板管理」，可以编辑默认模板或创建新的自定义模板。</p>
      </div>
      
      <div class="help-card">
        <h3>Q: 数据存储在哪里？</h3>
        <p>A: 数据存储在用户目录下，重装软件不会丢失数据。路径：C:\Users\用户名\AppData\Roaming\auto-okr\data</p>
      </div>
      
      <div class="help-card">
        <h3>Q: 关闭程序后如何重新打开？</h3>
        <p>A: 如果启用了后台运行，双击系统托盘图标即可恢复窗口。如需完全退出，请在托盘菜单中选择"退出"。</p>
      </div>
    </div>

    <div class="help-section">
      <h2>快捷键</h2>
      <div class="shortcuts">
        <div class="shortcut-item">
          <kbd>Ctrl</kbd> + <kbd>S</kbd>
          <span>保存报告</span>
        </div>
        <div class="shortcut-item">
          <kbd>F12</kbd>
          <span>开发者工具</span>
        </div>
        <div class="shortcut-item">
          <kbd>F11</kbd>
          <span>全屏切换</span>
        </div>
      </div>
    </div>

    <div class="help-footer">
      <p>版本：v1.1.0</p>
      <p>如有问题，请查看项目文档或提交 Issue。</p>
    </div>
  </div>
</template>

<script lang="ts">
export default {
  name: 'Help',
}
</script>

<script setup lang="ts">
</script>

<style scoped>
.help-page {
  max-width: 800px;
  margin: 0 auto;
}

.help-page h1 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 24px;
}

.help-section {
  margin-bottom: 32px;
}

.help-section h2 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--border-color);
}

.help-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 12px;
}

.help-card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--accent-primary);
  margin: 0 0 8px 0;
}

.help-card p {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0;
  line-height: 1.6;
}

.shortcuts {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 16px;
}

.shortcut-item {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.shortcut-item:last-child {
  margin-bottom: 0;
}

.shortcut-item span {
  font-size: 13px;
  color: var(--text-secondary);
}

kbd {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 4px;
  padding: 2px 8px;
  font-size: 12px;
  font-family: monospace;
  color: var(--text-primary);
}

.help-footer {
  margin-top: 32px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
  text-align: center;
}

.help-footer p {
  font-size: 12px;
  color: var(--text-muted);
  margin: 4px 0;
}
</style>
