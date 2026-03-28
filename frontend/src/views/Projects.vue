<template>
  <div class="projects">
    <div class="page-header">
      <h2>项目管理</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>
        添加项目
      </el-button>
    </div>

    <ProjectList
      :projects="projectStore.projects"
      :loading="projectStore.loading"
      @add="showAddDialog"
      @edit="editProject"
      @delete="deleteProject"
    />

    <ProjectForm
      v-model:visible="dialogVisible"
      :project="currentProject"
      @submit="handleSubmit"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { Plus } from "@element-plus/icons-vue";
import { ElMessageBox } from "element-plus";
import { useProjectStore } from "../stores/project";
import ProjectList from "../components/projects/ProjectList.vue";
import ProjectForm from "../components/projects/ProjectForm.vue";

interface Project {
  id: number;
  name: string;
  path: string;
  git_path: string | null;
  enabled: boolean;
  created_at: string;
  updated_at: string;
}

interface ProjectFormData {
  id?: number;
  name: string;
  path: string;
  git_path: string | null;
  enabled: boolean;
}

const projectStore = useProjectStore();
const dialogVisible = ref(false);
const currentProject = ref<Project | null>(null);

const showAddDialog = () => {
  currentProject.value = null;
  dialogVisible.value = true;
};

const editProject = (project: Project) => {
  currentProject.value = project;
  dialogVisible.value = true;
};

const handleSubmit = async (formData: ProjectFormData) => {
  if (formData.id) {
    await projectStore.updateProject(formData.id, formData);
  } else {
    await projectStore.addProject(formData);
  }
  dialogVisible.value = false;
};

const deleteProject = async (project: Project) => {
  try {
    await ElMessageBox.confirm("确定要删除这个项目吗？", "提示", {
      type: "warning",
    });
    await projectStore.deleteProject(project.id);
  } catch (error) {
    // 用户取消或删除失败
  }
};

onMounted(() => {
  projectStore.fetchProjects();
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
  font-weight: 400;
  color: var(--text-primary);
  margin: 0;
}
</style>
