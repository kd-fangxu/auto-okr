<template>
  <div class="reports-container">
    <!-- 左侧面板：历史报告 -->
    <div class="side-panel" :class="{ collapsed: !showSidebar }">
      <div class="panel-header">
        <span>历史报告</span>
        <el-button link @click="showSidebar = false">
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
      <div class="panel-content">
        <div class="panel-toolbar">
          <div class="search-form">
            <!-- 第一行：选择器 -->
            <div class="filter-inputs">
              <el-select
                v-model="searchParams.type"
                placeholder="类型"
                clearable
                size="small"
                class="filter-type"
                @change="handleSearch"
              >
                <el-option label="日报" value="daily" />
                <el-option label="周报" value="weekly" />
                <el-option label="月报" value="monthly" />
              </el-select>

              <el-date-picker
                v-model="searchParams.dateRange"
                type="daterange"
                range-separator="至"
                start-placeholder="开始日期"
                end-placeholder="结束日期"
                size="small"
                value-format="YYYY-MM-DD"
                class="filter-date"
                @change="handleSearch"
              />
            </div>

            <!-- 第二行：操作按钮 -->
            <div class="filter-actions">
              <el-button
                size="small"
                @click="toggleSort"
                :title="sortOrder === 'desc' ? '按时间降序' : '按时间升序'"
                class="icon-btn"
              >
                <el-icon>
                  <Bottom v-if="sortOrder === 'desc'" />
                  <Top v-else />
                </el-icon>
                <span>{{ sortOrder === "desc" ? "降序" : "升序" }}</span>
              </el-button>

              <el-button
                size="small"
                @click="handleSearch"
                title="刷新列表"
                class="icon-btn"
              >
                <el-icon><RefreshRight /></el-icon>
                <span>刷新</span>
              </el-button>
            </div>
          </div>

          <el-button
            type="primary"
            size="small"
            @click="showGenerateDialog"
            class="generate-btn"
          >
            <el-icon><Plus /></el-icon>
            新建报告
          </el-button>
        </div>
        <el-scrollbar>
          <template v-if="reports.length > 0">
            <div
              v-for="group in displayGroups"
              :key="group.key"
              class="report-group"
            >
              <div class="group-title">{{ group.label }}</div>
              <div
                v-for="report in group.items"
                :key="report.id"
                class="report-item"
                :class="{ active: currentReport?.id === report.id }"
                @click="viewReport(report)"
                :title="report.project_name"
              >
                <div class="report-item-header">
                  <el-tag size="small" :type="getTypeTag(report.type)">{{
                    getTypeName(report.type)
                  }}</el-tag>
                  <el-popconfirm
                    title="确定要删除吗？"
                    @confirm="deleteReport(report)"
                    width="160"
                    placement="top"
                    confirm-button-text="删除"
                    cancel-button-text="取消"
                    confirm-button-type="danger"
                  >
                    <template #reference>
                      <button class="delete-btn" @click.stop title="删除">
                        <el-icon><Delete /></el-icon>
                      </button>
                    </template>
                  </el-popconfirm>
                </div>
                <div class="report-item-title">{{ report.project_name }}</div>
                <div class="report-item-date">
                  {{ formatDate(report.created_at) }}
                </div>
              </div>
            </div>
          </template>
          <el-empty
            v-if="reports.length === 0"
            description="暂无报告"
            :image-size="60"
          >
            <el-button type="primary" size="small" @click="showGenerateDialog">
              新建报告
            </el-button>
          </el-empty>
        </el-scrollbar>
      </div>
    </div>

    <!-- 拖拽分割线 -->
    <div class="resizer" v-if="showSidebar" @mousedown="startResize"></div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 工具栏 -->
      <div class="content-toolbar">
        <el-button v-if="!showSidebar" size="small" @click="showSidebar = true">
          <el-icon><Expand /></el-icon>
        </el-button>
        <div class="toolbar-right" v-if="currentReport">
          <el-tag>{{ getTypeName(currentReport.type) }}</el-tag>
          <span class="report-info"
            >{{ currentReport.project_name }} |
            {{ formatDate(currentReport.created_at) }}</span
          >
          <div class="save-status-wrapper">
            <el-button
              type="success"
              size="small"
              :loading="saveStatus === 'saving'"
              @click="saveContent"
            >
              <el-icon v-if="saveStatus !== 'saving'"><Select /></el-icon>
              保存
            </el-button>
            <span v-if="saveStatus === 'saved'" class="save-msg success"
              >已保存</span
            >
            <span
              v-if="saveStatus === 'error'"
              class="save-msg error"
              :title="saveErrorMsg"
            >
              保存失败
              <el-button link type="primary" size="small" @click="saveContent"
                >重试</el-button
              >
            </span>
          </div>
          <el-button size="small" @click="copyContent">
            <el-icon><CopyDocument /></el-icon>
            复制
          </el-button>
          <el-button size="small" @click="downloadReport">
            <el-icon><Download /></el-icon>
            下载
          </el-button>
          <el-button size="small" @click="toggleDetail">
            <el-icon><InfoFilled /></el-icon>
            {{ showDetail ? "隐藏详情" : "调用详情" }}
          </el-button>
        </div>
      </div>

      <!-- 内容区域：编辑器 + 详情面板 -->
      <div class="content-body">
        <!-- 编辑器 -->
        <div class="editor-area">
          <div v-if="generating" class="generating-overlay">
            <div class="generating-card">
              <!-- 旋转图标 -->
              <div class="generating-icon" :class="{ done: generateStep >= 4 }">
                <svg
                  v-if="generateStep < 4"
                  class="spinner"
                  viewBox="0 0 50 50"
                >
                  <circle
                    class="path"
                    cx="25"
                    cy="25"
                    r="20"
                    fill="none"
                    stroke-width="4"
                  ></circle>
                </svg>
                <el-icon v-else class="success-icon"><CircleCheck /></el-icon>
              </div>

              <!-- 状态文本 -->
              <p class="generating-title">
                {{ generateStep >= 4 ? "生成完成" : "正在生成报告..." }}
              </p>

              <!-- 步骤进度 -->
              <div class="progress-steps">
                <div
                  v-for="(step, idx) in generateSteps"
                  :key="idx"
                  class="progress-step"
                  :class="{
                    active: generateStep === idx,
                    done: generateStep > idx,
                    current: generateStep === idx,
                  }"
                >
                  <div class="step-indicator">
                    <div class="step-dot"></div>
                    <div
                      v-if="idx < generateSteps.length - 1"
                      class="step-line"
                    ></div>
                  </div>
                  <div class="step-content">
                    <span class="step-name">{{ step.name }}</span>
                    <span v-if="generateStep === idx" class="step-desc">{{
                      step.desc
                    }}</span>
                  </div>
                </div>
              </div>

              <!-- 实时日志 -->
              <div class="generating-logs">
                <div
                  v-for="(log, idx) in generateLogs"
                  :key="idx"
                  class="gen-log-item"
                  :class="log.status"
                >
                  <span class="gen-log-time">{{
                    formatLogTime(log.timestamp)
                  }}</span>
                  <span class="gen-log-msg">{{ log.message }}</span>
                </div>
              </div>

              <el-button
                v-if="generateStep >= 4"
                type="primary"
                @click="generating = false"
              >
                查看报告
              </el-button>
            </div>
          </div>
          <div ref="editorRef" class="editor-wrapper"></div>
        </div>

        <!-- 右侧详情面板 (现已改为抽屉 Drawer) -->
        <el-drawer
          v-model="showDetail"
          title="生成详情"
          size="400px"
          :with-header="true"
          direction="rtl"
          class="detail-drawer"
        >
          <template v-if="generateDetail">
            <el-scrollbar class="detail-content">
              <!-- 基本信息 -->
              <el-collapse v-model="activeCollapse">
                <el-collapse-item title="基本信息" name="info">
                  <div class="detail-item">
                    <span class="label">模板：</span>
                    <span>{{ generateDetail.template_name }}</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">模型：</span>
                    <span>{{ generateDetail.model }}</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">提交人：</span>
                    <span v-if="generateDetail.authors?.length">
                      <el-tag
                        v-for="a in generateDetail.authors"
                        :key="a"
                        size="small"
                        class="author-tag-small"
                        >{{ a }}</el-tag
                      >
                    </span>
                    <span v-else>全部</span>
                  </div>
                  <div class="detail-item">
                    <span class="label">项目数量：</span>
                    <el-tag size="small"
                      >{{ generateDetail.projects?.length || 1 }} 个</el-tag
                    >
                  </div>
                  <div class="detail-item">
                    <span class="label">总提交数：</span>
                    <el-tag size="small"
                      >{{
                        generateDetail.total_commits ||
                        generateDetail.commits_count
                      }}
                      条</el-tag
                    >
                  </div>
                </el-collapse-item>

                <!-- Git 提交记录 - 按项目分组 -->
                <el-collapse-item title="Git 提交记录" name="commits">
                  <div
                    v-if="generateDetail.projects?.length"
                    class="projects-commits"
                  >
                    <div
                      v-for="project in generateDetail.projects"
                      :key="project.id"
                      class="project-group"
                    >
                      <div class="project-group-header">
                        <span class="project-name">{{ project.name }}</span>
                        <el-tag size="small"
                          >{{ project.commits_count }} 条</el-tag
                        >
                      </div>
                      <div class="project-path mono">{{ project.path }}</div>
                      <div v-if="project.commits?.length" class="commits-list">
                        <div
                          v-for="(commit, idx) in project.commits"
                          :key="idx"
                          class="commit-item"
                        >
                          <div class="commit-date">
                            {{ commit.date?.slice(0, 10) }}
                          </div>
                          <div class="commit-message">{{ commit.message }}</div>
                          <div class="commit-hash">
                            {{ commit.hash?.slice(0, 8) }}
                          </div>
                        </div>
                      </div>
                      <div v-else class="no-commits">无提交记录</div>
                    </div>
                  </div>
                  <!-- 兼容单项目旧格式 -->
                  <div
                    v-else-if="generateDetail.commits?.length"
                    class="commits-list"
                  >
                    <div
                      v-for="(commit, idx) in generateDetail.commits"
                      :key="idx"
                      class="commit-item"
                    >
                      <div class="commit-date">
                        {{ commit.date?.slice(0, 10) }}
                      </div>
                      <div class="commit-message">{{ commit.message }}</div>
                      <div class="commit-hash">
                        {{ commit.hash?.slice(0, 8) }}
                      </div>
                    </div>
                  </div>
                  <el-empty v-else description="无提交记录" :image-size="40" />
                </el-collapse-item>

                <!-- 提示词模板 -->
                <el-collapse-item title="提示词模板" name="template">
                  <pre class="code-block">{{
                    generateDetail.template_prompt
                  }}</pre>
                </el-collapse-item>

                <!-- 发送给 AI 的内容 -->
                <el-collapse-item title="发送给 AI 的 Prompt" name="prompt">
                  <div class="prompt-section">
                    <div class="prompt-label">System Prompt:</div>
                    <pre class="code-block">{{
                      generateDetail.system_prompt
                    }}</pre>
                  </div>
                  <div class="prompt-section">
                    <div class="prompt-label">User Prompt:</div>
                    <pre class="code-block">{{
                      generateDetail.user_prompt
                    }}</pre>
                  </div>
                </el-collapse-item>

                <!-- 调用日志 -->
                <el-collapse-item title="调用日志" name="logs">
                  <div v-if="generateDetail.logs?.length" class="logs-list">
                    <div
                      v-for="(log, idx) in generateDetail.logs"
                      :key="idx"
                      class="log-item"
                      :class="log.status"
                    >
                      <span class="log-time">{{
                        formatLogTime(log.timestamp)
                      }}</span>
                      <span class="log-step">[{{ log.step }}]</span>
                      <span class="log-message">{{ log.message }}</span>
                    </div>
                  </div>
                  <el-empty v-else description="无日志" :image-size="40" />
                </el-collapse-item>
              </el-collapse>
            </el-scrollbar>
          </template>
        </el-drawer>
      </div>
    </div>

    <!-- 生成报告对话框 -->
    <el-dialog
      v-model="dialogVisible"
      title="生成报告"
      width="520px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" label-width="80px">
        <el-form-item label="项目">
          <el-select
            v-model="form.project_ids"
            multiple
            placeholder="选择项目（可多选）"
            style="width: 100%"
            collapse-tags
            collapse-tags-tooltip
          >
            <el-option
              v-for="project in projects"
              :key="project.id"
              :label="project.name"
              :value="project.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="提交人">
          <div class="authors-input">
            <el-tag
              v-for="(author, idx) in form.authors"
              :key="idx"
              closable
              @close="removeAuthor(idx)"
              class="author-tag"
            >
              {{ author }}
            </el-tag>
            <el-input
              v-model="newAuthor"
              placeholder="输入后按回车添加"
              size="small"
              style="width: 150px"
              @keyup.enter="addAuthor"
              @blur="addAuthor"
            />
          </div>
          <div class="form-tip">留空则查询所有提交人的记录</div>
        </el-form-item>
        <el-form-item label="报告类型">
          <el-select
            v-model="form.type"
            placeholder="选择类型"
            style="width: 100%"
            @change="onTypeChange"
          >
            <el-option label="日报" value="daily" />
            <el-option label="周报" value="weekly" />
            <el-option label="月报" value="monthly" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始日期">
          <el-date-picker
            v-model="form.start_date"
            type="date"
            placeholder="选择日期"
            style="width: 100%"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="结束日期">
          <el-date-picker
            v-model="form.end_date"
            type="date"
            placeholder="选择日期"
            style="width: 100%"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="模板">
          <el-select
            v-model="form.template_id"
            placeholder="选择模板"
            style="width: 100%"
          >
            <el-option
              v-for="template in templates"
              :key="template.id"
              :label="template.name"
              :value="template.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="generateReport" :loading="generating">
          开始生成
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import {
  ref,
  computed,
  onMounted,
  onActivated,
  onUnmounted,
  nextTick,
} from "vue";
import { ElMessage, ElMessageBox } from "element-plus";

defineOptions({
  name: "Reports",
});

import Vditor from "vditor";
import "vditor/dist/index.css";
import api from "../api";

const projects = ref<any[]>([]);
const templates = ref<any[]>([]);
const reports = ref<any[]>([]);
const currentReport = ref<any>(null);
const generating = ref(false);
const generateStep = ref(0);
const generateStatusText = ref("");
const generateLogs = ref<any[]>([]);
const dialogVisible = ref(false);
const showSidebar = ref(true);
const showDetail = ref(false);
const generateDetail = ref<any>(null);
const activeCollapse = ref(["info", "commits"]);
const editorRef = ref<HTMLElement | null>(null);
const newAuthor = ref("");
let vditor: Vditor | null = null;

const saveStatus = ref<"idle" | "saving" | "saved" | "error">("idle");
const saveErrorMsg = ref("");
const sortOrder = ref<"desc" | "asc">("desc");

const toggleSort = () => {
  sortOrder.value = sortOrder.value === "desc" ? "asc" : "desc";
};

const displayGroups = computed(() => {
  const groups = [
    { label: "今天", key: "today", items: [] as any[] },
    { label: "本周", key: "thisWeek", items: [] as any[] },
    { label: "更早", key: "earlier", items: [] as any[] },
  ];

  const now = new Date();
  const todayStart = new Date(
    now.getFullYear(),
    now.getMonth(),
    now.getDate(),
  ).getTime();
  const day = now.getDay() || 7;
  const weekStart = new Date(
    todayStart - (day - 1) * 24 * 60 * 60 * 1000,
  ).getTime();

  let sortedReports = [...reports.value].sort((a, b) => {
    const ta = new Date(a.created_at).getTime();
    const tb = new Date(b.created_at).getTime();
    return sortOrder.value === "desc" ? tb - ta : ta - tb;
  });

  sortedReports.forEach((report) => {
    const time = new Date(report.created_at).getTime();
    if (time >= todayStart) {
      groups[0].items.push(report);
    } else if (time >= weekStart) {
      groups[1].items.push(report);
    } else {
      groups[2].items.push(report);
    }
  });

  return groups.filter((g) => g.items.length > 0);
});

const searchParams = ref({
  type: "",
  dateRange: [] as [string, string] | [],
});

const generateSteps = [
  { name: "初始化", desc: "加载配置信息..." },
  { name: "获取提交", desc: "查询 Git 提交记录..." },
  { name: "AI 生成", desc: "正在调用模型生成..." },
  { name: "保存报告", desc: "正在保存到数据库..." },
];

const form = ref({
  project_ids: [] as number[],
  template_id: null as number | null,
  type: "weekly",
  start_date: "",
  end_date: "",
  authors: [] as string[],
});

const addAuthor = () => {
  const author = newAuthor.value.trim();
  if (author && !form.value.authors.includes(author)) {
    form.value.authors.push(author);
  }
  newAuthor.value = "";
};

const removeAuthor = (idx: number) => {
  form.value.authors.splice(idx, 1);
};

const getTypeTag = (type: string) => {
  const map: Record<string, string> = {
    daily: "success",
    weekly: "warning",
    monthly: "danger",
  };
  return map[type] || "info";
};

const getTypeName = (type: string) => {
  const map: Record<string, string> = {
    daily: "日报",
    weekly: "周报",
    monthly: "月报",
  };
  return map[type] || type;
};

const formatDate = (dateStr: string) => {
  if (!dateStr) return "";
  // 返回 YYYY-MM-DD HH:mm
  return dateStr.substring(0, 16);
};

const formatLogTime = (timestamp: string) => {
  if (!timestamp) return "";
  const date = new Date(timestamp);
  return date.toLocaleTimeString("zh-CN", { hour12: false });
};

const initEditor = () => {
  vditor = new Vditor(editorRef.value!, {
    height: "100%",
    mode: "wysiwyg",
    ctrl: {
      s: () => {
        // Vditor 内部也有快捷键拦截，确保在这里也调用保存
        if (currentReport.value) saveContent();
      },
    },
    toolbar: [
      "headings",
      "bold",
      "italic",
      "strike",
      "|",
      "list",
      "ordered-list",
      "check",
      "|",
      "quote",
      "line",
      "code",
      "inline-code",
      "|",
      "undo",
      "redo",
      "|",
      "preview",
      "fullscreen",
    ],
    outline: {
      enable: true,
      position: "right",
    },
    cache: { enable: false },
    placeholder: "点击左上角「新建报告」生成报告，或选择左侧历史报告查看",
  });
};

const fetchData = async () => {
  try {
    const params: any = {};
    if (searchParams.value.type) params.type = searchParams.value.type;
    if (
      searchParams.value.dateRange &&
      searchParams.value.dateRange.length === 2
    ) {
      params.start_date = searchParams.value.dateRange[0];
      params.end_date = searchParams.value.dateRange[1];
    }

    const [p, t, r] = await Promise.all([
      api.get("/projects"),
      api.get("/templates"),
      api.get("/reports", { params }),
    ]);
    projects.value = p.data;
    templates.value = t.data;
    reports.value = r.data;

    await nextTick();
    checkDefaultSelection();
  } catch (error) {
    ElMessage.error("获取数据失败");
  }
};

const handleSearch = () => {
  fetchData();
};

const checkDefaultSelection = () => {
  if (reports.value.length > 0) {
    viewReport(reports.value[0]);
  } else {
    // 检查是否有搜索过滤条件
    const hasSearchFilter =
      searchParams.value.type ||
      (searchParams.value.dateRange && searchParams.value.dateRange.length === 2);

    if (hasSearchFilter) {
      // 有搜索过滤条件但无结果，重置搜索条件并重新获取数据
      searchParams.value = {
        type: "",
        dateRange: [],
      };
      fetchData();
    }
  }
};

const showGenerateDialog = () => {
  form.value = {
    project_ids: projects.value.length > 0 ? [projects.value[0].id] : [],
    template_id: null,
    type: "weekly",
    start_date: "",
    end_date: "",
    authors: [],
  };
  onTypeChange("weekly");
  dialogVisible.value = true;
};

const onTypeChange = (type: string) => {
  const today = new Date();
  const endDate = today.toISOString().split("T")[0];
  let startDate = "";
  if (type === "daily") {
    startDate = endDate;
  } else if (type === "weekly") {
    const d = new Date(today);
    d.setDate(d.getDate() - d.getDay() + 1);
    startDate = d.toISOString().split("T")[0];
  } else if (type === "monthly") {
    startDate = new Date(today.getFullYear(), today.getMonth(), 1)
      .toISOString()
      .split("T")[0];
  }
  form.value.start_date = startDate;
  form.value.end_date = endDate;
  const matched = templates.value.find((t: any) => t.type === type);
  if (matched) form.value.template_id = matched.id;
};

const addLog = (status: string, message: string) => {
  generateLogs.value.push({
    timestamp: new Date().toISOString(),
    status,
    message,
  });
};

const generateReport = async () => {
  if (
    !form.value.project_ids.length ||
    !form.value.template_id ||
    !form.value.type
  ) {
    ElMessage.warning("请填写完整信息");
    return;
  }

  generating.value = true;
  generateStep.value = 0;
  generateLogs.value = [];
  dialogVisible.value = false;

  try {
    // 步骤 0: 初始化
    generateStep.value = 0;
    addLog("info", "开始生成报告...");
    addLog("info", `选择项目: ${form.value.project_ids.length} 个`);
    addLog("info", `报告类型: ${form.value.type}`);
    await new Promise((r) => setTimeout(r, 600));

    // 步骤 1: 获取提交
    generateStep.value = 1;
    addLog("info", "正在获取 Git 提交记录...");
    await new Promise((r) => setTimeout(r, 400));

    // 步骤 2: AI 生成
    generateStep.value = 2;
    addLog("info", "正在调用 AI 模型生成报告...");
    addLog("info", "请稍候，这可能需要几秒钟...");

    const { data } = await api.post("/reports/generate", form.value);

    addLog("success", "AI 生成完成");

    // 步骤 3: 保存
    generateStep.value = 3;
    addLog("info", "正在保存报告...");
    await new Promise((r) => setTimeout(r, 300));
    addLog("success", "报告保存成功");

    // 完成
    generateStep.value = 4;
    addLog("success", "全部完成！");

    currentReport.value = data;
    generateDetail.value = data.detail;
    showDetail.value = true;
    if (vditor) vditor.setValue(data.content);

    ElMessage.success("报告生成成功");
    await fetchData();
  } catch (error: any) {
    addLog(
      "error",
      `生成失败: ${error.response?.data?.detail || error.message}`,
    );
    ElMessage.error(error.response?.data?.detail || "生成失败");
  }
};

const toggleDetail = () => {
  if (showDetail.value) {
    showDetail.value = false;
  } else if (generateDetail.value) {
    showDetail.value = true;
  } else {
    ElMessage.info("该报告暂无调用详情");
  }
};

const viewReport = async (row: any) => {
  currentReport.value = row;
  if (vditor) vditor.setValue(row.content);

  // 获取报告详情
  if (row.detail) {
    // 如果列表中已有 detail，直接使用
    generateDetail.value =
      typeof row.detail === "string" ? JSON.parse(row.detail) : row.detail;
  } else {
    // 从 API 获取完整报告详情
    try {
      const { data } = await api.get(`/reports/${row.id}`);
      generateDetail.value = data.detail || null;
    } catch (error) {
      generateDetail.value = null;
    }
  }
};

const copyContent = () => {
  if (currentReport.value?.content) {
    navigator.clipboard.writeText(currentReport.value.content);
    ElMessage.success("已复制到剪贴板");
  }
};

const saveContent = async () => {
  if (!currentReport.value || !vditor) return;
  saveStatus.value = "saving";
  try {
    const newContent = vditor.getValue();
    await api.put(`/reports/${currentReport.value.id}`, {
      content: newContent,
    });
    // 更新本地状态中的 content 以保持同步
    currentReport.value.content = newContent;
    saveStatus.value = "saved";
    setTimeout(() => {
      if (saveStatus.value === "saved") saveStatus.value = "idle";
    }, 3000);
  } catch (error: any) {
    saveStatus.value = "error";
    saveErrorMsg.value = error.response?.data?.detail || "保存失败";
  }
};

const downloadReport = () => {
  if (currentReport.value?.content) {
    const blob = new Blob([currentReport.value.content], {
      type: "text/markdown",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `report_${currentReport.value.id}.md`;
    a.click();
    URL.revokeObjectURL(url);
  }
};

const deleteReport = async (row: any) => {
  try {
    await api.delete(`/reports/${row.id}`);
    ElMessage.success("删除成功");
    if (currentReport.value?.id === row.id) {
      currentReport.value = null;
      generateDetail.value = null;
      if (vditor) vditor.setValue("");
    }
    await fetchData();
  } catch (error) {
    ElMessage.error("删除失败");
  }
};

const LOCAL_STORAGE_KEY = "auto-okr-reports-state";

const loadLocalState = () => {
  try {
    const savedState = localStorage.getItem(LOCAL_STORAGE_KEY);
    if (savedState) {
      const state = JSON.parse(savedState);
      if (state.showSidebar !== undefined)
        showSidebar.value = state.showSidebar;
      if (state.showDetail !== undefined) showDetail.value = state.showDetail;
      if (state.sidebarWidth) {
        nextTick(() => {
          const panel = document.querySelector<HTMLElement>(".side-panel");
          if (panel) panel.style.width = state.sidebarWidth;
        });
      }
      if (state.searchParams) {
        searchParams.value = state.searchParams;
      }
      if (state.sortOrder) {
        sortOrder.value = state.sortOrder;
      }
    }
  } catch (e) {
    console.error("Failed to load local state", e);
  }
};

const saveLocalState = () => {
  try {
    const panel = document.querySelector<HTMLElement>(".side-panel");
    const state = {
      showSidebar: showSidebar.value,
      showDetail: showDetail.value,
      sidebarWidth: panel ? panel.style.width : "",
      searchParams: searchParams.value,
      sortOrder: sortOrder.value,
    };
    localStorage.setItem(LOCAL_STORAGE_KEY, JSON.stringify(state));
  } catch (e) {
    console.error("Failed to save local state", e);
  }
};

// 监听状态变化并保存
import { watch } from "vue";
watch(
  [showSidebar, showDetail, searchParams, sortOrder],
  () => {
    saveLocalState();
  },
  { deep: true },
);
// 拖拽调整宽度/高度
let isResizing = false;
const startResize = (e: MouseEvent) => {
  isResizing = true;
  const isVertical = window.innerWidth <= 768;
  const startX = e.clientX;
  const startY = e.clientY;
  const panel = document.querySelector<HTMLElement>(".side-panel")!;
  const startWidth = panel.offsetWidth;
  const startHeight = panel.offsetHeight;

  const onMouseMove = (e: MouseEvent) => {
    if (!isResizing) return;
    if (isVertical) {
      const delta = e.clientY - startY;
      const newHeight = Math.max(
        100,
        Math.min(window.innerHeight * 0.8, startHeight + delta),
      );
      panel.style.height = newHeight + "px";
    } else {
      const delta = e.clientX - startX;
      const newWidth = Math.max(200, Math.min(500, startWidth + delta));
      panel.style.width = newWidth + "px";
    }
  };
  const onMouseUp = () => {
    isResizing = false;
    document.removeEventListener("mousemove", onMouseMove);
    document.removeEventListener("mouseup", onMouseUp);
    saveLocalState();
  };
  document.addEventListener("mousemove", onMouseMove);
  document.addEventListener("mouseup", onMouseUp);
};

let initialized = false;

const handleKeydown = (e: KeyboardEvent) => {
  // 拦截 Ctrl+S / Cmd+S 触发保存
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "s") {
    e.preventDefault();
    if (currentReport.value && vditor) {
      saveContent();
    }
    return;
  }

  // 拦截 Ctrl+N / Cmd+N 触发新建
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "n") {
    e.preventDefault();
    if (!dialogVisible.value) {
      showGenerateDialog();
    }
  }
};

onMounted(() => {
  console.log("[Reports] onMounted triggered, initialized:", initialized);
  window.addEventListener("keydown", handleKeydown);
  if (!initialized) {
    loadLocalState();
    nextTick(() => initEditor());
    fetchData();
    initialized = true;
  }
});

onUnmounted(() => {
  window.removeEventListener("keydown", handleKeydown);
});

onActivated(() => {
  console.log("[Reports] onActivated triggered");
  // 组件被激活时，默认选中最新报告或提醒
  if (initialized) {
    checkDefaultSelection();
  }
});
</script>

<style scoped>
.reports-container {
  display: flex;
  height: calc(100vh - 32px); /* 适配新的布局高度 */
  background: var(--bg-card);
  border-left: none; /* 移除左侧边框以贴合侧边栏 */
  border-top: none;
  border-bottom: none;
  border-right: none;
  border-radius: 0; /* 移除圆角以贴合侧边栏 */
  overflow: hidden;
}

/* 响应式调整分栏为上下布局 */
@media (max-width: 768px) {
  .reports-container {
    flex-direction: column;
  }
  .side-panel {
    width: 100% !important;
    max-width: none;
    height: 40%;
    border-right: none;
    border-bottom: 1px solid var(--border-color);
  }
  .resizer {
    width: 100%;
    height: 4px;
    cursor: row-resize;
  }
  .content-body {
    flex-direction: column;
  }
  /* Drawer 会自动处理响应式，无需在此设置 */
}

/* 左侧面板 */
.side-panel {
  width: 280px;
  min-width: 200px;
  max-width: 500px;
  background: var(--bg-secondary);
  display: flex;
  flex-direction: column;
  border-right: 1px solid var(--border-color);
  transition: width 0.2s;
}
.side-panel.collapsed {
  width: 0;
  min-width: 0;
  overflow: hidden;
  border-right: none;
}

.panel-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 12px;
  background: var(--bg-tertiary);
  color: var(--text-primary);
  font-size: 14px;
  font-weight: 600;
  border-bottom: 1px solid var(--border-color);
}

.panel-toolbar {
  padding: 12px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.search-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.filter-inputs {
  display: flex;
  gap: 8px;
  align-items: center;
}

.filter-type {
  width: 90px;
  flex-shrink: 0;
}

.filter-date {
  flex: 1;
  min-width: 0 !important;
}

/* 覆盖日期选择器内部输入框的最小宽度限制 */
:deep(.filter-date.el-date-editor) {
  --el-date-editor-daterange-width: 100%;
}
:deep(.filter-date .el-range-input) {
  width: 40%;
}

.filter-actions {
  display: flex;
  gap: 8px;
  justify-content: flex-end;
}

.icon-btn {
  display: flex;
  align-items: center;
  gap: 4px;
}

.refresh-btn {
  padding: 8px;
}

.generate-btn {
  width: 100%;
}

.panel-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.report-group {
  margin-bottom: 8px;
}

.group-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  padding: 8px 12px;
  background: var(--bg-primary);
  position: sticky;
  top: 0;
  z-index: 1;
  border-bottom: 1px solid var(--border-color);
  border-top: 1px solid var(--border-color);
}

.report-group:first-child .group-title {
  border-top: none;
}

.report-item {
  padding: 10px 12px;
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
  transition: background 0.15s;
}
.report-item:hover {
  background: var(--bg-tertiary);
}
.report-item.active {
  background: rgba(88, 166, 255, 0.1);
  border-left: 3px solid var(--accent-primary);
}

.report-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 4px;
}

.delete-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 4px;
  background: transparent;
  color: var(--text-muted);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s ease;
  opacity: 0;
}

.report-item:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  background: rgba(248, 81, 73, 0.2);
  color: var(--accent-danger);
}

.delete-btn:active {
  transform: scale(0.9);
}
.report-item-title {
  font-size: 13px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  font-weight: 500;
}
.report-item-date {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 2px;
}

/* 拖拽分割线 */
.resizer {
  width: 4px;
  cursor: col-resize;
  background: var(--border-color);
  transition: background 0.15s;
}
.resizer:hover {
  background: var(--accent-primary);
}

/* 主内容区 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  background: var(--bg-primary);
}

.content-toolbar {
  display: flex;
  align-items: center;
  padding: 8px 12px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
  gap: 8px;
  flex-shrink: 0;
}
.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-left: auto;
}
.report-info {
  color: var(--text-muted);
  font-size: 12px;
}

.save-status-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
  position: relative;
}

.save-msg {
  font-size: 12px;
  animation: fadeIn 0.3s ease;
  white-space: nowrap;
}

.save-msg.success {
  color: var(--accent-success);
}

.save-msg.error {
  color: var(--accent-danger);
  display: flex;
  align-items: center;
  gap: 4px;
}

/* 内容区域 */
.content-body {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.editor-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
}

.editor-wrapper {
  flex: 1;
  overflow: hidden;
}

/* 详情抽屉覆盖样式 */
:deep(.detail-drawer) {
  background: var(--bg-secondary) !important;
  border-left: 1px solid var(--border-color);
}

:deep(.detail-drawer .el-drawer__header) {
  margin-bottom: 0;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
  color: var(--text-primary);
  font-weight: 600;
}

:deep(.detail-drawer .el-drawer__body) {
  padding: 0;
  overflow: hidden;
  display: flex;
  flex-direction: column;
}

.detail-content {
  flex: 1;
  padding: 16px 20px;
}

.detail-item {
  display: flex;
  margin-bottom: 8px;
  font-size: 13px;
}
.detail-item .label {
  color: var(--text-muted);
  width: 70px;
  flex-shrink: 0;
}
.detail-item .mono {
  font-family: monospace;
  font-size: 12px;
  word-break: break-all;
  color: var(--text-secondary);
}

.commits-list {
  max-height: 300px;
  overflow-y: auto;
}

/* 项目分组 */
.projects-commits {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.project-group {
  border: 1px solid var(--border-color);
  border-radius: 6px;
  overflow: hidden;
}

.project-group-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: var(--bg-tertiary);
  border-bottom: 1px solid var(--border-color);
}

.project-name {
  font-weight: 600;
  color: var(--text-primary);
}

.project-path {
  padding: 6px 12px;
  font-size: 11px;
  color: var(--text-muted);
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
}

.no-commits {
  padding: 12px;
  text-align: center;
  color: var(--text-muted);
  font-size: 12px;
}

.author-tag-small {
  margin-right: 4px;
  background: rgba(88, 166, 255, 0.2) !important;
  color: var(--accent-primary) !important;
  border: none !important;
}

.commit-item {
  padding: 8px;
  border-bottom: 1px solid var(--border-color);
  font-size: 12px;
}
.commit-item:last-child {
  border-bottom: none;
}
.commit-date {
  color: var(--text-muted);
  margin-bottom: 2px;
}
.commit-message {
  color: var(--text-primary);
  margin-bottom: 2px;
}
.commit-hash {
  color: var(--accent-primary);
  font-family: monospace;
}

.code-block {
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 4px;
  padding: 10px;
  font-size: 12px;
  font-family: monospace;
  white-space: pre-wrap;
  word-break: break-all;
  max-height: 200px;
  overflow-y: auto;
  margin: 0;
  color: var(--text-secondary);
}

.prompt-section {
  margin-bottom: 12px;
}
.prompt-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

/* 调用日志 */
.logs-list {
  max-height: 400px;
  overflow-y: auto;
  font-family: monospace;
  font-size: 12px;
}

.log-item {
  padding: 6px 8px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  gap: 8px;
  align-items: flex-start;
}

.log-item:last-child {
  border-bottom: none;
}

.log-time {
  color: var(--text-muted);
  flex-shrink: 0;
  width: 70px;
}

.log-step {
  color: var(--accent-primary);
  flex-shrink: 0;
  width: 60px;
}

.log-message {
  color: var(--text-primary);
  word-break: break-all;
}

.log-item.success .log-message {
  color: var(--accent-success);
}

.log-item.error .log-message {
  color: var(--accent-danger);
}

.log-item.warning .log-message {
  color: var(--accent-warning);
}

.log-item.info .log-message {
  color: var(--text-secondary);
}

/* 生成进度覆盖层 */
.generating-overlay {
  position: absolute;
  inset: 0;
  background: rgba(13, 17, 23, 0.95);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  backdrop-filter: blur(4px);
}

.generating-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  padding: 40px;
  border-radius: 12px;
  width: 480px;
  text-align: center;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.3);
}

/* 旋转图标 */
.generating-icon {
  width: 60px;
  height: 60px;
  margin: 0 auto 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.generating-icon.done .success-icon {
  font-size: 48px;
  color: var(--accent-success);
  animation: popIn 0.3s ease;
}

@keyframes popIn {
  0% {
    transform: scale(0);
  }
  70% {
    transform: scale(1.2);
  }
  100% {
    transform: scale(1);
  }
}

.spinner {
  animation: rotate 2s linear infinite;
  width: 48px;
  height: 48px;
}

.spinner .path {
  stroke: var(--accent-primary);
  stroke-linecap: round;
  animation: dash 1.5s ease-in-out infinite;
}

@keyframes rotate {
  100% {
    transform: rotate(360deg);
  }
}

@keyframes dash {
  0% {
    stroke-dasharray: 1, 150;
    stroke-dashoffset: 0;
  }
  50% {
    stroke-dasharray: 90, 150;
    stroke-dashoffset: -35;
  }
  100% {
    stroke-dasharray: 90, 150;
    stroke-dashoffset: -124;
  }
}

.generating-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 24px;
}

/* 进度步骤 */
.progress-steps {
  display: flex;
  flex-direction: column;
  gap: 0;
  margin-bottom: 24px;
  text-align: left;
}

.progress-step {
  display: flex;
  gap: 12px;
  min-height: 40px;
}

.step-indicator {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 20px;
  flex-shrink: 0;
}

.step-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: var(--bg-tertiary);
  border: 2px solid var(--border-color);
  transition: all 0.3s;
  flex-shrink: 0;
}

.progress-step.current .step-dot {
  background: var(--accent-primary);
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 4px rgba(88, 166, 255, 0.2);
  animation: pulse 1.5s infinite;
}

.progress-step.done .step-dot {
  background: var(--accent-success);
  border-color: var(--accent-success);
}

@keyframes pulse {
  0%,
  100% {
    box-shadow: 0 0 0 4px rgba(88, 166, 255, 0.2);
  }
  50% {
    box-shadow: 0 0 0 8px rgba(88, 166, 255, 0.1);
  }
}

.step-line {
  width: 2px;
  flex: 1;
  background: var(--border-color);
  margin: 4px 0;
  transition: background 0.3s;
}

.progress-step.done .step-line {
  background: var(--accent-success);
}

.step-content {
  flex: 1;
  padding-bottom: 12px;
}

.step-name {
  font-size: 14px;
  color: var(--text-muted);
  transition: color 0.3s;
}

.progress-step.current .step-name,
.progress-step.done .step-name {
  color: var(--text-primary);
}

.step-desc {
  display: block;
  font-size: 12px;
  color: var(--accent-primary);
  margin-top: 2px;
}

/* 实时日志 */
.generating-logs {
  background: var(--bg-tertiary);
  border-radius: 6px;
  padding: 12px;
  max-height: 150px;
  overflow-y: auto;
  text-align: left;
  margin-bottom: 20px;
}

.gen-log-item {
  display: flex;
  gap: 8px;
  font-size: 12px;
  padding: 4px 0;
  animation: fadeIn 0.3s ease;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(-5px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.gen-log-time {
  color: var(--text-muted);
  font-family: monospace;
  flex-shrink: 0;
}

.gen-log-msg {
  color: var(--text-secondary);
}

.gen-log-item.success .gen-log-msg {
  color: var(--accent-success);
}

.gen-log-item.error .gen-log-msg {
  color: var(--accent-danger);
}

.form-tip {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 4px;
}

/* 提交人输入 */
.authors-input {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  padding: 4px 8px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 4px;
  min-height: 32px;
}

.author-tag {
  background: rgba(88, 166, 255, 0.2) !important;
  color: var(--accent-primary) !important;
  border: none !important;
}

.authors-input .el-input__wrapper {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
}

:deep(.el-collapse-item__header) {
  font-size: 13px;
  font-weight: 600;
}
:deep(.el-collapse-item__content) {
  padding-bottom: 10px;
}
</style>
