<template>
  <div class="templates">
    <div class="page-header">
      <h2>模板管理</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>
        新建模板
      </el-button>
    </div>

    <div class="template-list">
      <el-row :gutter="20">
        <el-col
          :xs="24"
          :sm="12"
          :md="8"
          :lg="6"
          v-for="row in templates"
          :key="row.id"
          style="margin-bottom: 20px"
        >
          <el-card class="template-card" shadow="hover">
            <div class="template-card-header">
              <h3 class="template-name" :title="row.name">{{ row.name }}</h3>
              <div class="template-actions">
                <button
                  class="action-edit-btn"
                  @click="editTemplate(row)"
                  title="编辑"
                >
                  <el-icon><Edit /></el-icon>
                </button>
                <button
                  class="action-delete-btn"
                  @click="deleteTemplate(row)"
                  title="删除"
                >
                  <el-icon><Delete /></el-icon>
                </button>
              </div>
            </div>
            <div class="template-card-body">
              <div class="template-meta">
                <el-tag size="small" :type="getTypeTag(row.type)">{{
                  getTypeName(row.type)
                }}</el-tag>
                <el-tag
                  v-if="row.is_default"
                  size="small"
                  type="success"
                  style="margin-left: 8px"
                  >默认</el-tag
                >
              </div>
              <p class="template-prompt">{{ row.prompt }}</p>
            </div>
            <div class="template-card-footer">
              <span class="template-date"
                >创建于 {{ formatDate(row.created_at) }}</span
              >
            </div>
          </el-card>
        </el-col>
      </el-row>
      <el-empty v-if="templates.length === 0" description="暂无模板">
        <el-button type="primary" @click="showAddDialog">
          <el-icon><Plus /></el-icon>
          新建模板
        </el-button>
      </el-empty>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑模板' : '新建模板'"
      width="700px"
    >
      <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
        <el-form-item label="模板名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入模板名称" />
        </el-form-item>
        <el-form-item label="模板类型" prop="type">
          <el-select
            v-model="form.type"
            placeholder="选择类型"
            style="width: 100%"
          >
            <el-option label="日报" value="daily" />
            <el-option label="周报" value="weekly" />
            <el-option label="月报" value="monthly" />
            <el-option label="自定义" value="custom" />
          </el-select>
        </el-form-item>
        <el-form-item label="提示词" prop="prompt">
          <el-input
            v-model="form.prompt"
            type="textarea"
            :rows="10"
            placeholder="请输入提示词模板，支持以下变量：{project_name}, {start_date}, {end_date}, {commits}"
          />
        </el-form-item>
        <el-form-item label="设为默认" prop="is_default">
          <el-switch v-model="form.is_default" />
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
  name: "Templates",
};
</script>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import type { FormInstance, FormRules } from "element-plus";
import { ElMessage, ElMessageBox } from "element-plus";
import api from "../api";

const templates = ref([]);
const dialogVisible = ref(false);
const isEdit = ref(false);
const editId = ref<number | null>(null);
const formRef = ref<FormInstance>();

const form = ref({
  name: "",
  type: "daily",
  prompt: "",
  is_default: false,
});

const rules = ref<FormRules>({
  name: [{ required: true, message: "请输入模板名称", trigger: "blur" }],
  type: [{ required: true, message: "请选择模板类型", trigger: "change" }],
  prompt: [{ required: true, message: "请输入提示词", trigger: "blur" }],
});

const getTypeTag = (type: string) => {
  const map: Record<string, string> = {
    daily: "success",
    weekly: "warning",
    monthly: "danger",
    custom: "info",
  };
  return map[type] || "info";
};

const getTypeName = (type: string) => {
  const map: Record<string, string> = {
    daily: "日报",
    weekly: "周报",
    monthly: "月报",
    custom: "自定义",
  };
  return map[type] || type;
};

const formatDate = (dateStr: string) => {
  if (!dateStr) return "";
  return dateStr.split(" ")[0];
};

const fetchTemplates = async () => {
  try {
    const { data } = await api.get("/templates");
    templates.value = data;
  } catch (error) {
    ElMessage.error("获取模板列表失败");
  }
};

const showAddDialog = () => {
  isEdit.value = false;
  editId.value = null;
  form.value = {
    name: "",
    type: "daily",
    prompt: "",
    is_default: false,
  };
  dialogVisible.value = true;
};

const editTemplate = (row: any) => {
  isEdit.value = true;
  editId.value = row.id;
  form.value = {
    name: row.name,
    type: row.type,
    prompt: row.prompt,
    is_default: row.is_default,
  };
  dialogVisible.value = true;
};

const submitForm = async () => {
  if (!formRef.value) return;
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        if (isEdit.value && editId.value) {
          await api.put(`/templates/${editId.value}`, form.value);
          ElMessage.success("更新成功");
        } else {
          await api.post("/templates", form.value);
          ElMessage.success("创建成功");
        }
        dialogVisible.value = false;
        fetchTemplates();
      } catch (error: any) {
        ElMessage.error(error.response?.data?.detail || "操作失败");
      }
    }
  });
};

const deleteTemplate = async (row: any) => {
  try {
    await ElMessageBox.confirm("确定要删除这个模板吗？", "提示", {
      type: "warning",
    });
    await api.delete(`/templates/${row.id}`);
    ElMessage.success("删除成功");
    fetchTemplates();
  } catch (error) {
    if (error !== "cancel") {
      ElMessage.error("删除失败");
    }
  }
};

onMounted(() => {
  fetchTemplates();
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

.template-list {
  margin-top: 20px;
}

.template-card {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-card);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  transition: all 0.3s ease;
}

.template-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  border-color: var(--accent-primary);
}

:deep(.template-card .el-card__body) {
  padding: 16px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.template-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.template-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  flex: 1;
  padding-right: 12px;
}

.template-actions {
  display: flex;
  flex-shrink: 0;
}

.template-card-body {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.template-meta {
  margin-bottom: 12px;
  display: flex;
  align-items: center;
}

.template-prompt {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 0;
  display: -webkit-box;
  -webkit-line-clamp: 3;
  -webkit-box-orient: vertical;
  overflow: hidden;
  word-break: break-all;
}

.template-card-footer {
  margin-top: 16px;
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.template-date {
  font-size: 12px;
  color: var(--text-muted);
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
