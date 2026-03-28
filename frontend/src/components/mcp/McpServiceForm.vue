<template>
  <el-dialog
    v-model="dialogVisible"
    :title="isEdit ? '编辑服务' : '添加服务'"
    width="600px"
    @close="handleClose"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
      <el-form-item label="服务名称" prop="display_name">
        <el-input v-model="form.display_name" placeholder="如: Jira Sync" />
      </el-form-item>
      <el-form-item label="标识符" prop="name">
        <el-input v-model="form.name" placeholder="如: jira-sync" :disabled="isEdit" />
      </el-form-item>
      <el-form-item label="端口" prop="port">
        <el-input-number v-model="form.port" :min="8090" :max="8099" />
      </el-form-item>
      <el-form-item label="描述" prop="description">
        <el-input v-model="form.description" type="textarea" :rows="2" />
      </el-form-item>
      <el-form-item label="启用" prop="enabled">
        <el-switch v-model="form.enabled" />
      </el-form-item>
      <el-form-item label="配置 (JSON)" prop="config">
        <el-input
          v-model="form.config"
          type="textarea"
          :rows="4"
          placeholder='{"JIRA_API_URL": "http://...", "JIRA_TOKEN": "..."}'
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button type="primary" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch, computed } from "vue";
import type { FormInstance, FormRules } from "element-plus";

interface McpService {
  id?: number;
  name: string;
  display_name: string;
  description: string | null;
  enabled: number | boolean;
  port: number;
  config: string | null;
}

const props = defineProps<{
  visible: boolean;
  service?: McpService | null;
}>();

const emit = defineEmits<{
  "update:visible": [value: boolean];
  submit: [data: any];
}>();

const formRef = ref<FormInstance>();
const isEdit = computed(() => !!props.service?.id);

const form = ref({
  name: "",
  display_name: "",
  description: "",
  enabled: true,
  port: 8091,
  config: "",
});

const rules = ref<FormRules>({
  name: [{ required: true, message: "请输入标识符", trigger: "blur" }],
  display_name: [{ required: true, message: "请输入服务名称", trigger: "blur" }],
  port: [{ required: true, message: "请输入端口", trigger: "blur" }],
});

const dialogVisible = ref(false);

watch(
  () => props.visible,
  (newVal) => {
    dialogVisible.value = newVal;
    if (newVal && props.service) {
      let configStr = "";
      if (props.service.config) {
        try {
          configStr = JSON.stringify(JSON.parse(props.service.config), null, 2);
        } catch {
          configStr = props.service.config;
        }
      }
      form.value = {
        name: props.service.name,
        display_name: props.service.display_name,
        description: props.service.description || "",
        enabled: !!props.service.enabled,
        port: props.service.port,
        config: configStr,
      };
    } else if (newVal) {
      form.value = {
        name: "",
        display_name: "",
        description: "",
        enabled: true,
        port: 8091,
        config: "",
      };
    }
  }
);

watch(dialogVisible, (newVal) => {
  emit("update:visible", newVal);
});

const handleClose = () => {
  dialogVisible.value = false;
  formRef.value?.resetFields();
};

const handleSubmit = async () => {
  if (!formRef.value) return;
  await formRef.value.validate((valid) => {
    if (valid) {
      emit("submit", {
        id: props.service?.id,
        ...form.value,
      });
      handleClose();
    }
  });
};
</script>
