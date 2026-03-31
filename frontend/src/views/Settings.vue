<template>
  <div class="settings">
    <div class="page-header">
      <h2>设置</h2>
    </div>

    <el-card v-loading="settingStore.loading">
      <template #header>
        <div class="card-header">
          <span>AI 模型配置</span>
          <el-tag v-if="settingStore.configSaved" type="success" size="small"
            >已配置</el-tag
          >
          <el-tag v-else type="warning" size="small">未配置</el-tag>
        </div>
      </template>
      <el-form :model="form" label-width="100px" style="max-width: 650px">
        <el-form-item label="模型提供商">
          <el-select
            v-model="form.provider"
            placeholder="选择提供商"
            style="width: 100%"
            @change="onProviderChange"
          >
            <el-option
              v-for="p in providers"
              :key="p.value"
              :label="p.name"
              :value="p.value"
            >
              <span>{{ p.name }}</span>
              <span
                style="float: right; color: var(--text-muted); font-size: 12px"
                >{{ p.desc }}</span
              >
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="API Key">
          <el-input
            v-model="form.api_key"
            type="password"
            show-password
            :placeholder="currentProvider?.keyPlaceholder || '请输入 API Key'"
          />
          <div class="form-tip" v-if="currentProvider?.keyTip">
            {{ currentProvider.keyTip }}
          </div>
        </el-form-item>
        <el-form-item label="Base URL" v-if="form.provider === 'compatible'">
          <el-input
            v-model="form.base_url"
            placeholder="例如: https://api.openai.com/v1"
          />
        </el-form-item>
        <el-form-item label="模型">
          <el-select
            v-model="form.model_name"
            filterable
            allow-create
            placeholder="选择模型"
            style="width: 100%"
          >
            <el-option
              v-for="m in currentModels"
              :key="m.value"
              :label="m.label"
              :value="m.value"
            >
              <span>{{ m.label }}</span>
              <span
                style="float: right; color: var(--text-muted); font-size: 12px"
                >{{ m.desc }}</span
              >
            </el-option>
          </el-select>
        </el-form-item>
        <el-form-item label="温度">
          <el-slider
            v-model="form.temperature"
            :min="0"
            :max="2"
            :step="0.1"
            :show-tooltip="true"
          />
        </el-form-item>
        <el-form-item label="最大 Token">
          <el-input-number
            v-model="form.max_tokens"
            :min="100"
            :max="8000"
            :step="100"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveConfig">保存配置</el-button>
          <el-button @click="testConnection" :loading="settingStore.testing">
            测试连接
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <div class="card-header">
          <span>Jira 配置</span>
          <el-tag v-if="jiraConfigured" type="success" size="small">已配置</el-tag>
          <el-tag v-else type="warning" size="small">未配置</el-tag>
        </div>
      </template>
      <el-form :model="jiraForm" label-width="100px" style="max-width: 650px">
        <el-form-item label="Jira URL">
          <el-input
            v-model="jiraForm.url"
            placeholder="例如: http://172.18.169.8:6899"
          />
        </el-form-item>
        <el-form-item label="用户名">
          <el-input
            v-model="jiraForm.username"
            placeholder="Jira 用户名"
          />
        </el-form-item>
        <el-form-item label="密码">
          <el-input
            v-model="jiraForm.password"
            type="password"
            show-password
            placeholder="Jira 密码"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="saveJiraConfig" :loading="jiraSaving">
            保存配置
          </el-button>
          <el-button @click="testJiraConnection" :loading="jiraTesting">
            测试连接
          </el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <el-card style="margin-top: 20px">
      <template #header>
        <span>关于</span>
      </template>
      <div class="about">
        <p><strong>Auto-OKR</strong> - AI 驱动的工作报告生成工具</p>
        <p>自动从 Git 提交记录生成日报、周报、月报。</p>
        <p>版本: 1.0.0</p>
      </div>
      <el-divider />
      <div class="roadmap">
        <h4>v2.0 规划</h4>
        <div class="roadmap-section">
          <div class="roadmap-title">模板 Skill 化</div>
          <ul>
            <li>模板抽象为可复用的 Skill</li>
            <li>支持参数化和多步骤执行</li>
            <li>内置和自定义 Skill</li>
          </ul>
        </div>
        <div class="roadmap-section">
          <div class="roadmap-title">数据源插件化</div>
          <ul>
            <li>Git（已有）、GitHub、GitLab</li>
            <li>Jira、禅道、飞书、钉钉</li>
            <li>自定义数据源支持</li>
          </ul>
        </div>
        <div class="roadmap-section">
          <div class="roadmap-title">报告操作插件化</div>
          <ul>
            <li>邮件发送、飞书/钉钉消息</li>
            <li>Confluence、Notion 发布</li>
            <li>自定义 Webhook</li>
          </ul>
        </div>
      </div>
    </el-card>
  </div>
</template>

<script lang="ts">
export default {
  name: "Settings",
};
</script>

<script setup lang="ts">
import { ref, computed, onMounted, watch } from "vue";
import { ElMessage } from "element-plus";
import { useSettingStore } from "../stores/setting";
import { jiraApi } from "../api/jira";

const settingStore = useSettingStore();

// Jira 配置
const jiraConfigured = ref(false);
const jiraSaving = ref(false);
const jiraTesting = ref(false);
const jiraForm = ref({
  url: "",
  username: "",
  password: "",
});

const loadJiraConfig = async () => {
  try {
    const { data } = await jiraApi.getConfig();
    jiraConfigured.value = data.configured || false;
    if (data.configured) {
      jiraForm.value.url = data.url || "";
      jiraForm.value.username = data.username || "";
      // password is masked, don't fill it
    }
  } catch {
    jiraConfigured.value = false;
  }
};

const saveJiraConfig = async () => {
  if (!jiraForm.value.url || !jiraForm.value.username || !jiraForm.value.password) {
    ElMessage.warning("请填写完整的 Jira 配置信息");
    return;
  }
  jiraSaving.value = true;
  try {
    await jiraApi.saveConfig(jiraForm.value);
    jiraConfigured.value = true;
    ElMessage.success("Jira 配置保存成功");
  } catch (err: any) {
    ElMessage.error(err?.response?.data?.detail || "保存失败");
  } finally {
    jiraSaving.value = false;
  }
};

const testJiraConnection = async () => {
  if (!jiraForm.value.url || !jiraForm.value.username || !jiraForm.value.password) {
    ElMessage.warning("请填写完整的 Jira 配置信息");
    return;
  }
  jiraTesting.value = true;
  try {
    const { data } = await jiraApi.testConnection(jiraForm.value);
    ElMessage.success(data.message || "连接成功");
  } catch (err: any) {
    ElMessage.error(err?.response?.data?.detail || "连接失败");
  } finally {
    jiraTesting.value = false;
  }
};

// 模型提供商配置
const providers = [
  {
    value: "openai",
    name: "OpenAI",
    desc: "GPT 系列",
    baseUrl: "https://api.openai.com/v1",
    keyPlaceholder: "sk-...",
    keyTip: "在 platform.openai.com 获取",
    models: [
      { label: "GPT-4o", value: "gpt-4o", desc: "最新旗舰" },
      { label: "GPT-4o-mini", value: "gpt-4o-mini", desc: "性价比高" },
      { label: "GPT-4-Turbo", value: "gpt-4-turbo", desc: "高性能" },
      { label: "GPT-3.5-Turbo", value: "gpt-3.5-turbo", desc: "快速便宜" },
    ],
  },
  {
    value: "dashscope",
    name: "阿里云 DashScope",
    desc: "通义千问",
    baseUrl: "https://dashscope.aliyuncs.com/compatible-mode/v1",
    keyPlaceholder: "sk-...",
    keyTip: "在 dashscope.aliyunc.com 获取",
    models: [
      { label: "Qwen-Plus", value: "qwen-plus", desc: "推荐" },
      { label: "Qwen-Turbo", desc: "快速", value: "qwen-turbo" },
      { label: "Qwen-Max", value: "qwen-max", desc: "最强" },
      { label: "Qwen-Long", value: "qwen-long", desc: "长文本" },
      { label: "Qwen-VL-Max", value: "qwen-vl-max", desc: "多模态" },
    ],
  },
  {
    value: "zhipu",
    name: "智谱 AI",
    desc: "GLM 系列",
    baseUrl: "https://open.bigmodel.cn/api/paas/v4",
    keyPlaceholder: "...",
    keyTip: "在 open.bigmodel.cn 获取",
    models: [
      { label: "GLM-4", value: "glm-4", desc: "旗舰" },
      { label: "GLM-4-Flash", value: "glm-4-flash", desc: "快速免费" },
      { label: "GLM-4-Plus", value: "glm-4-plus", desc: "增强版" },
      { label: "GLM-4-Air", value: "glm-4-air", desc: "轻量" },
    ],
  },
  {
    value: "moonshot",
    name: "月之暗面 Kimi",
    desc: "Moonshot",
    baseUrl: "https://api.moonshot.cn/v1",
    keyPlaceholder: "sk-...",
    keyTip: "在 platform.moonshot.cn 获取",
    models: [
      { label: "Moonshot-v1-8k", value: "moonshot-v1-8k", desc: "短文本" },
      { label: "Moonshot-v1-32k", value: "moonshot-v1-32k", desc: "中等" },
      { label: "Moonshot-v1-128k", value: "moonshot-v1-128k", desc: "长文本" },
    ],
  },
  {
    value: "deepseek",
    name: "DeepSeek",
    desc: "深度求索",
    baseUrl: "https://api.deepseek.com/v1",
    keyPlaceholder: "sk-...",
    keyTip: "在 platform.deepseek.com 获取",
    models: [
      { label: "DeepSeek-Chat", value: "deepseek-chat", desc: "对话" },
      { label: "DeepSeek-Coder", value: "deepseek-coder", desc: "代码" },
    ],
  },
  {
    value: "baidu",
    name: "百度千帆",
    desc: "文心一言",
    baseUrl: "https://aip.baidubce.com/rpc/2.0/ai_custom/v1/wenxinworkshop",
    keyPlaceholder: "API Key",
    keyTip: "在 cloud.baidu.com 获取",
    models: [
      { label: "ERNIE-4.0-8K", value: "ernie-4.0-8k-latest", desc: "旗舰" },
      { label: "ERNIE-3.5-8K", value: "ernie-3.5-8k", desc: "标准" },
      { label: "ERNIE-Speed-8K", value: "ernie-speed-8k", desc: "快速" },
      { label: "ERNIE-Lite-8K", value: "ernie-lite-8k", desc: "轻量" },
    ],
  },
  {
    value: "bytedance",
    name: "字节豆包",
    desc: "火山引擎",
    baseUrl: "https://ark.cn-beijing.volces.com/api/v3",
    keyPlaceholder: "...",
    keyTip: "在火山引擎控制台获取",
    models: [
      { label: "Doubao-pro-128k", value: "doubao-pro-128k", desc: "旗舰" },
      { label: "Doubao-lite-128k", value: "doubao-lite-128k", desc: "轻量" },
      { label: "Doubao-pro-32k", value: "doubao-pro-32k", desc: "标准" },
    ],
  },
  {
    value: "compatible",
    name: "自定义兼容 API",
    desc: "OpenAI 兼容",
    baseUrl: "",
    keyPlaceholder: "API Key",
    keyTip: "支持 OpenAI API 格式的任意服务",
    models: [],
  },
];

const form = ref({
  provider: "openai",
  api_key: "",
  base_url: "",
  model_name: "",
  temperature: 0.7,
  max_tokens: 2000,
});

const currentProvider = computed(() => {
  return providers.find((p) => p.value === form.value.provider);
});

const currentModels = computed(() => {
  return currentProvider.value?.models || [];
});

const onProviderChange = (provider: string) => {
  const p = providers.find((item) => item.value === provider);
  if (p) {
    form.value.base_url = p.baseUrl;
    form.value.model_name = p.models[0]?.value || "";
  }
};

const saveConfig = async () => {
  if (!form.value.api_key) {
    ElMessage.warning("请输入 API Key");
    return;
  }
  try {
    await settingStore.saveConfig(form.value);
  } catch (error: any) {
    // Error already handled by store
  }
};

const testConnection = async () => {
  if (!form.value.api_key) {
    ElMessage.warning("请先输入 API Key");
    return;
  }
  await settingStore.testConnection(form.value);
};

onMounted(async () => {
  await settingStore.fetchConfig();
  // 同步 store 数据到本地表单
  form.value = { ...settingStore.config };
  // 加载 Jira 配置
  await loadJiraConfig();
});

// 监听 store 配置变化（例如从后端加载后）
watch(
  () => settingStore.config,
  (newVal) => {
    form.value = { ...newVal };
  },
  { deep: true },
);
</script>

<style scoped>
.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.form-tip {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

.about p {
  margin: 10px 0;
  color: var(--text-secondary);
}

.roadmap {
  margin-top: 10px;
}

.roadmap h4 {
  margin: 0 0 16px 0;
  font-size: 15px;
  color: var(--text-primary);
}

.roadmap-section {
  margin-bottom: 16px;
}

.roadmap-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--accent-primary);
  margin-bottom: 6px;
}

.roadmap ul {
  margin: 0;
  padding-left: 20px;
}

.roadmap li {
  font-size: 12px;
  color: var(--text-secondary);
  line-height: 1.8;
}
</style>
