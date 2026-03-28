<template>
  <el-card>
    <el-table :data="projects" style="width: 100%">
      <template #empty>
        <el-empty description="暂无项目">
          <el-button type="primary" @click="$emit('add')">
            <el-icon><Plus /></el-icon>
            添加项目
          </el-button>
        </el-empty>
      </template>
      <el-table-column prop="name" label="项目名称" />
      <el-table-column prop="path" label="项目路径" show-overflow-tooltip />
      <el-table-column prop="git_path" label="Git 路径" show-overflow-tooltip />
      <el-table-column prop="enabled" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.enabled ? 'success' : 'info'">
            {{ row.enabled ? "启用" : "禁用" }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column label="操作" width="120">
        <template #default="{ row }">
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

interface Project {
  id: number;
  name: string;
  path: string;
  git_path: string | null;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

defineProps<{
  projects: Project[];
}>();

defineEmits<{
  add: [];
  edit: [project: Project];
  delete: [project: Project];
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

.action-edit-btn:active,
.action-delete-btn:active {
  transform: scale(0.95);
}
</style>
