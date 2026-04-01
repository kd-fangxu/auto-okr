<template>
  <el-card>
    <el-table :data="services" style="width: 100%">
      <template #empty>
        <el-empty description="暂无 MCP 服务">
          <el-button type="primary" @click="$emit('add')">
            <el-icon><Plus /></el-icon>
            添加服务
          </el-button>
        </el-empty>
      </template>
      <el-table-column prop="display_name" label="服务名称" />
      <el-table-column prop="name" label="标识符" />
      <el-table-column prop="enabled" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.enabled ? 'success' : 'info'">
            {{ row.enabled ? "启用" : "禁用" }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column label="操作" width="240">
        <template #default="{ row }">
          <el-switch
            :model-value="!!row.enabled"
            @change="$emit('toggle', row)"
            style="margin-right: 8px"
          />
          <button
            class="action-config-btn"
            @click="showConfig(row)"
            title="查看配置"
          >
            <el-icon><Setting /></el-icon>
          </button>
          <button
            class="action-edit-btn"
            @click="$emit('edit', row)"
            title="编辑"
          >
            <el-icon><Edit /></el-icon>
          </button>
          <button
            class="action-delete-btn"
            @click="$emit('delete', row)"
            title="删除"
          >
            <el-icon><Delete /></el-icon>
          </button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>

  <el-dialog v-model="configDialogVisible" title="MCP 配置" width="600px">
    <div v-if="currentService">
      <p style="margin-bottom: 16px;">
        将以下配置添加到 Trae 或其他 MCP 客户端的配置文件中：
      </p>
      <el-input
        v-model="configCommand"
        type="textarea"
        :rows="8"
        readonly
        style="font-family: monospace;"
      />
      <div style="margin-top: 16px; text-align: right;">
        <el-button type="primary" @click="copyConfig">
          <el-icon><CopyDocument /></el-icon>
          复制配置
        </el-button>
      </div>
    </div>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref } from "vue";
import { Plus, Edit, Delete, Setting, CopyDocument } from "@element-plus/icons-vue";
import { ElMessage } from "element-plus";

interface McpService {
  id: number;
  name: string;
  display_name: string;
  description: string | null;
  enabled: number;
  port: number;
  config_schema: string | null;
  config: string | null;
  command: string | null;
}

defineProps<{
  services: McpService[];
}>();

defineEmits<{
  add: [];
  edit: [service: McpService];
  delete: [service: McpService];
  toggle: [service: McpService];
}>();

const configDialogVisible = ref(false);
const currentService = ref<McpService | null>(null);
const configCommand = ref("");

const showConfig = async (service: McpService) => {
  currentService.value = service;
  
  const isElectron = window.electronAPI !== undefined;
  
  if (isElectron && window.electronAPI.invoke) {
    const result = await window.electronAPI.invoke('mcp:get-config', service.name, service.config);
    if (result.success) {
      configCommand.value = JSON.stringify(result.config, null, 2);
    } else {
      ElMessage.error(`生成配置失败: ${result.message}`);
      return;
    }
  } else {
    let envConfig: Record<string, string> = {};
    if (service.config) {
      try {
        envConfig = JSON.parse(service.config);
      } catch (e) {
        console.error('Failed to parse config:', e);
      }
    }
    
    const config = {
      command: "npx",
      args: ["tsx", `<你的项目路径>/mcp/${service.name}/src/index.ts`],
      env: envConfig
    };
    
    configCommand.value = JSON.stringify({
      mcpServers: {
        [service.name]: config
      }
    }, null, 2);
  }
  
  configDialogVisible.value = true;
};

const copyConfig = () => {
  navigator.clipboard.writeText(configCommand.value);
  ElMessage.success("配置已复制到剪贴板");
};
</script>

<style scoped>
.action-config-btn,
.action-edit-btn,
.action-delete-btn {
  width: 32px;
  height: 32px;
  border: 1px solid var(--border-color);
  border-radius: 6px;
  background: transparent;
  color: var(--text-muted);
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  margin-left: 8px;
  transition: all 0.2s ease;
}

.action-config-btn:first-child {
  margin-left: 0;
}

.action-config-btn:hover {
  background: rgba(163, 113, 247, 0.15);
  border-color: var(--accent-purple);
  color: var(--accent-purple);
}

.action-edit-btn:hover {
  background: rgba(88, 166, 255, 0.15);
  border-color: var(--accent-primary);
  color: var(--accent-primary);
}

.action-delete-btn:hover {
  background: rgba(248, 81, 73, 0.15);
  border-color: var(--accent-danger);
  color: var(--accent-danger);
}
</style>
