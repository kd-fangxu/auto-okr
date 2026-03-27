<template>
  <div class="projects">
    <div class="page-header">
      <h2>项目管理</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>
        添加项目
      </el-button>
    </div>

    <el-card>
      <el-table :data="projects" style="width: 100%">
        <template #empty>
          <el-empty description="暂无项目">
            <el-button type="primary" @click="showAddDialog">
              <el-icon><Plus /></el-icon>
              添加项目
            </el-button>
          </el-empty>
        </template>
        <el-table-column prop="name" label="项目名称" />
        <el-table-column prop="path" label="项目路径" show-overflow-tooltip />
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
              @click="editProject(row)"
              title="编辑"
            >
              <el-icon><Edit /></el-icon>
            </button>
            <button
              class="action-delete-btn"
              @click="deleteProject(row)"
              title="删除"
            >
              <el-icon><Delete /></el-icon>
            </button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑项目' : '添加项目'"
      width="500px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入项目名称" />
        </el-form-item>
        <el-form-item label="项目路径" prop="path">
          <el-input v-model="form.path" placeholder="请输入 Git 项目路径" />
        </el-form-item>
        <el-form-item label="启用" prop="enabled">
          <el-switch v-model="form.enabled" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script lang="ts">
export default {
  name: "Projects",
};
</script>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import type { FormInstance, FormRules } from "element-plus";
import { ElMessage, ElMessageBox } from "element-plus";
import api from "../api";

const projects = ref([]);
const dialogVisible = ref(false);
const isEdit = ref(false);
const editId = ref<number | null>(null);
const formRef = ref<FormInstance>();

const form = ref({
  name: "",
  path: "",
  enabled: true,
});

const rules = ref<FormRules>({
  name: [{ required: true, message: "请输入项目名称", trigger: "blur" }],
  path: [{ required: true, message: "请输入项目路径", trigger: "blur" }],
});

const fetchProjects = async () => {
  try {
    const { data } = await api.get("/projects");
    projects.value = data;
  } catch (error) {
    ElMessage.error("获取项目列表失败");
  }
};

const showAddDialog = () => {
  isEdit.value = false;
  editId.value = null;
  form.value = { name: "", path: "", enabled: true };
  dialogVisible.value = true;
};

const editProject = (row: any) => {
  isEdit.value = true;
  editId.value = row.id;
  form.value = {
    name: row.name,
    path: row.path,
    enabled: row.enabled,
  };
  dialogVisible.value = true;
};

const submitForm = async () => {
  if (!formRef.value) return;
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEdit.value && editId.value) {
          await api.put(`/projects/${editId.value}`, form.value);
          ElMessage.success("更新成功");
        } else {
          await api.post("/projects", form.value);
          ElMessage.success("添加成功");
        }
        dialogVisible.value = false;
        fetchProjects();
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || "操作失败");
      }
    }
  });
};

const deleteProject = async (row: any) => {
  try {
    await ElMessageBox.confirm("确定要删除这个项目吗？", "提示", {
      type: "warning",
    });
    await api.delete(`/projects/${row.id}`);
    ElMessage.success("删除成功");
    fetchProjects();
  } catch (error) {
    if (error !== "cancel") {
      ElMessage.error("删除失败");
    }
  }
};

onMounted(() => {
  fetchProjects();
});
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
}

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
