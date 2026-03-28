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
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-switch
            :model-value="!!row.enabled"
            @change="$emit('toggle', row)"
            style="margin-right: 8px"
          />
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
</template>

<script setup lang="ts">
import { Plus, Edit, Delete } from "@element-plus/icons-vue";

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
</script>

<style scoped>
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

.action-edit-btn:first-child {
  margin-left: 0;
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
