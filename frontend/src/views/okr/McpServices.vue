<template>
  <div class="mcp-services">
    <div class="page-header">
      <h2>MCP 服务管理</h2>
      <el-button type="primary" @click="showAddDialog">
        <el-icon><Plus /></el-icon>
        添加服务
      </el-button>
    </div>

    <McpServiceList
      :services="services"
      @edit="editService"
      @delete="deleteService"
      @toggle="toggleService"
    />

    <McpServiceForm
      v-model:visible="dialogVisible"
      :service="currentService"
      @submit="handleSubmit"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from "vue";
import { Plus } from "@element-plus/icons-vue";
import { ElMessage, ElMessageBox } from "element-plus";
import api from "../../api";
import McpServiceList from "../../components/mcp/McpServiceList.vue";
import McpServiceForm from "../../components/mcp/McpServiceForm.vue";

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
  created_at: string;
  updated_at: string;
}

interface McpServiceFormData {
  id?: number;
  name: string;
  display_name: string;
  description: string;
  enabled: boolean;
  port: number;
  config: string;
}

const services = ref<McpService[]>([]);
const dialogVisible = ref(false);
const currentService = ref<McpService | null>(null);

const fetchServices = async () => {
  try {
    const { data } = await api.get("/mcp-services");
    services.value = data;
  } catch (error) {
    ElMessage.error("获取服务列表失败");
  }
};

const showAddDialog = () => {
  ElMessage.info("添加服务功能暂未开放，请通过开发方式添加");
};

const editService = (service: McpService) => {
  ElMessage.info("编辑服务功能暂未开放");
};

const handleSubmit = async (formData: McpServiceFormData) => {
  try {
    const submitData = {
      name: formData.name,
      display_name: formData.display_name,
      description: formData.description || null,
      enabled: formData.enabled,
      port: formData.port,
      config: formData.config ? JSON.stringify(JSON.parse(formData.config)) : null,
    };

    if (formData.id) {
      await api.put(`/mcp-services/${formData.id}`, submitData);
      ElMessage.success("更新成功");
    } else {
      await api.post("/mcp-services", submitData);
      ElMessage.success("添加成功");
    }
    dialogVisible.value = false;
    fetchServices();
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || "操作失败");
  }
};

const toggleService = async (service: McpService) => {
  try {
    await api.put(`/mcp-services/${service.id}`, {
      enabled: !service.enabled,
    });
    ElMessage.success(service.enabled ? "已禁用" : "已启用");
    fetchServices();
  } catch (error: any) {
    ElMessage.error(error.response?.data?.detail || "操作失败");
  }
};

const deleteService = async (service: McpService) => {
  ElMessage.info("删除服务功能暂未开放");
};

onMounted(() => {
  fetchServices();
});
</script>

<style scoped>
.mcp-services {
  padding: 24px;
  height: 100%;
  box-sizing: border-box;
  overflow-y: auto;
}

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
</style>
