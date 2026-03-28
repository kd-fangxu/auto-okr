<template>
  <el-dialog
    v-model="dialogVisible"
    :title="isEdit ? '编辑项目' : '添加项目'"
    width="500px"
    @close="handleClose"
  >
    <el-form ref="formRef" :model="form" :rules="rules" label-width="80px">
      <el-form-item label="项目名称" prop="name">
        <el-input v-model="form.name" placeholder="请输入项目名称" />
      </el-form-item>
      <el-form-item label="项目路径" prop="path">
        <el-input v-model="form.path" placeholder="请输入 Git 项目路径" />
      </el-form-item>
      <el-form-item label="Git 路径" prop="git_path">
        <el-input v-model="form.git_path" placeholder="请输入 Git 路径（可选）" />
      </el-form-item>
      <el-form-item label="启用" prop="enabled">
        <el-switch v-model="form.enabled" />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="handleClose">取消</el-button>
      <el-button type="primary" @click="handleSubmit">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, watch } from "vue";
import type { FormInstance, FormRules } from "element-plus";

interface Project {
  id?: number;
  name: string;
  path: string;
  git_path: string | null;
  enabled: boolean;
}

const props = defineProps<{
  visible: boolean;
  project?: Project | null;
}>();

const emit = defineEmits<{
  "update:visible": [value: boolean];
  submit: [data: Project];
}>();

const formRef = ref<FormInstance>();
const isEdit = ref(false);

const form = ref<Project>({
  name: "",
  path: "",
  git_path: "",
  enabled: true,
});

const rules = ref<FormRules>({
  name: [{ required: true, message: "请输入项目名称", trigger: "blur" }],
  path: [{ required: true, message: "请输入项目路径", trigger: "blur" }],
});

const dialogVisible = ref(false);

watch(
  () => props.visible,
  (newVal) => {
    dialogVisible.value = newVal;
    if (newVal && props.project) {
      isEdit.value = true;
      form.value = {
        id: props.project.id,
        name: props.project.name,
        path: props.project.path,
        git_path: props.project.git_path || "",
        enabled: props.project.enabled,
      };
    } else if (newVal) {
      isEdit.value = false;
      form.value = {
        name: "",
        path: "",
        git_path: "",
        enabled: true,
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
        ...form.value,
        git_path: form.value.git_path || null,
      });
      handleClose();
    }
  });
};
</script>
