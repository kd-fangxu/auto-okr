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
        <el-scrollbar v-loading="reportStore.loading">
          <template v-if="reportStore.reports.length > 0">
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
                :class="{ active: reportStore.currentReport?.id === report.id }"
                @click="viewReport(report)"
                :title="report.project_name"
              >
                <div class="report-item-header">
                  <div class="header-left">
                    <el-checkbox
                      :model-value="selectedForA8.includes(report.id)"
                      @click.stop
                      @change="(val: boolean) => toggleA8Selection(report, val)"
                      :disabled="report.a8_submitted"
                      style="margin-right: 6px; flex-shrink: 0"
                    />
                    <el-tag
                      v-if="report.a8_submitted"
                      type="success"
                      size="small"
                      style="margin-right: 4px"
                      >已提交</el-tag
                    >
                  </div>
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
                <div class="report-item-time" v-if="report.start_date && report.end_date">
                  {{ report.start_date }} ~ {{ report.end_date }}
                </div>
                <div class="report-item-footer">
                  <span class="report-item-date">
                    {{ formatDate(report.created_at) }}
                  </span>
                  <el-tag
                    size="small"
                    type="info"
                    class="report-type-tag"
                    >{{ reportStore.getTypeName(report.type) }}</el-tag
                  >
                </div>
              </div>
            </div>
          </template>
          <el-empty
            v-if="reportStore.reports.length === 0"
            description="暂无报告"
            :image-size="60"
          >
            <el-button type="primary" size="small" @click="showGenerateDialog">
              新建报告
            </el-button>
          </el-empty>
        </el-scrollbar>

        <!-- A8 提交底部栏 -->
        <div v-if="selectedForA8.length > 0" class="a8-bottom-bar">
          <span class="a8-selected-count">
            已选 {{ selectedForA8.length }} 份报告
          </span>
          <el-button type="primary" size="small" @click="openA8SubmitDialog">
            提交到 A8
          </el-button>
        </div>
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
        <div class="toolbar-right" v-if="reportStore.currentReport">
          <el-tag>{{
            reportStore.getTypeName(reportStore.currentReport.type)
          }}</el-tag>
          <span class="report-info"
            >{{ reportStore.currentReport.project_name }} |
            {{ formatDate(reportStore.currentReport.created_at) }}</span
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
          <div v-if="reportStore.generating" class="generating-overlay">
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
                @click="reportStore.generating = false"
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
              v-for="project in projectStore.projects"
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
              v-for="template in templateStore.templates"
              :key="template.id"
              :label="template.name"
              :value="template.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button
          type="primary"
          @click="generateReport"
          :loading="reportStore.generating"
        >
          开始生成
        </el-button>
      </template>
    </el-dialog>

    <!-- A8 提交对话框 -->
    <A8SubmitDialog
      v-model="a8DialogVisible"
      :selected-reports="getA8SelectedReports"
      @success="onA8SubmitSuccess"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted, nextTick } from "vue";
import { ElMessage } from "element-plus";
import {
  Close,
  Plus,
  Bottom,
  Top,
  RefreshRight,
  Expand,
  Select,
  CopyDocument,
  Download,
  InfoFilled,
  CircleCheck,
  Delete,
} from "@element-plus/icons-vue";
import { useReportStore } from "../../stores/report";
import { useProjectStore } from "../../stores/project";
import { useTemplateStore } from "../../stores/template";

defineOptions({
  name: "Reports",
});

import Vditor from "vditor";
import "vditor/dist/index.css";
import A8SubmitDialog from "./A8SubmitDialog.vue";

const reportStore = useReportStore();
const projectStore = useProjectStore();
const templateStore = useTemplateStore();

const generateStep = ref(0);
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

// A8 提交相关
const selectedForA8 = ref<number[]>([]);
const a8DialogVisible = ref(false);

const toggleA8Selection = (report: any, selected: boolean) => {
  if (selected) {
    if (!selectedForA8.value.includes(report.id)) {
      selectedForA8.value.push(report.id);
    }
  } else {
    selectedForA8.value = selectedForA8.value.filter((id) => id !== report.id);
  }
};

const getA8SelectedReports = computed(() => {
  return reportStore.reports
    .filter((r) => selectedForA8.value.includes(r.id))
    .map((r) => ({
      id: r.id,
      type: reportStore.getTypeName(r.type),
      projectName: r.project_name || "",
      dateRange: `${r.start_date || ""} ~ ${r.end_date || ""}`,
      totalHours: r.total_hours || 0,
      startDate: r.start_date,
      endDate: r.end_date,
      a8Submitted: r.a8_submitted,
    }));
});

const openA8SubmitDialog = () => {
  a8DialogVisible.value = true;
};

const onA8SubmitSuccess = () => {
  // 刷新列表或标记报告为已提交
  selectedForA8.value = [];
  handleSearch();
};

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

  let sortedReports = [...reportStore.reports].sort((a, b) => {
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

    await Promise.all([
      projectStore.fetchProjects(),
      templateStore.fetchTemplates(),
      reportStore.fetchReports(params),
    ]);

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
  if (reportStore.reports.length > 0) {
    viewReport(reportStore.reports[0]);
  } else {
    // 检查是否有搜索过滤条件
    const hasSearchFilter =
      searchParams.value.type ||
      (searchParams.value.dateRange &&
        searchParams.value.dateRange.length === 2);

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
    project_ids:
      projectStore.projects.length > 0 ? [projectStore.projects[0].id] : [],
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
  const matched = templateStore.templates.find((t: any) => t.type === type);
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

    const data = await reportStore.generateReport(form.value);

    addLog("success", "AI 生成完成");

    // 步骤 3: 保存
    generateStep.value = 3;
    addLog("info", "正在保存报告...");
    await new Promise((r) => setTimeout(r, 300));
    addLog("success", "报告保存成功");

    // 完成
    generateStep.value = 4;
    addLog("success", "全部完成！");

    reportStore.setCurrentReport(data);
    generateDetail.value = data.detail;
    showDetail.value = true;
    if (vditor) vditor.setValue(data.content);
  } catch (error: any) {
    addLog(
      "error",
      `生成失败: ${error.response?.data?.detail || error.message}`,
    );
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
  reportStore.setCurrentReport(row);
  if (vditor) vditor.setValue(row.content);

  // 获取报告详情
  if (row.detail) {
    // 如果列表中已有 detail，直接使用
    generateDetail.value =
      typeof row.detail === "string" ? JSON.parse(row.detail) : row.detail;
  } else {
    // 从 API 获取完整报告详情
    try {
      const data = await reportStore.fetchReportDetail(row.id);
      generateDetail.value = data.detail || null;
    } catch (error) {
      generateDetail.value = null;
    }
  }
};

const copyContent = () => {
  if (reportStore.currentReport?.content) {
    navigator.clipboard.writeText(reportStore.currentReport.content);
    ElMessage.success("已复制到剪贴板");
  }
};

const saveContent = async () => {
  if (!reportStore.currentReport || !vditor) return;
  saveStatus.value = "saving";
  try {
    const newContent = vditor.getValue();
    await reportStore.updateReportContent(
      reportStore.currentReport.id,
      newContent,
    );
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
  if (reportStore.currentReport?.content) {
    const blob = new Blob([reportStore.currentReport.content], {
      type: "text/markdown",
    });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `report_${reportStore.currentReport.id}.md`;
    a.click();
    URL.revokeObjectURL(url);
  }
};

const deleteReport = async (row: any) => {
  try {
    await reportStore.deleteReport(row.id);
    if (reportStore.currentReport === null) {
      generateDetail.value = null;
      if (vditor) vditor.setValue("");
    }
  } catch (error) {
    // Store already handles error message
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

const startResize = (e: MouseEvent) => {
  const panel = document.querySelector<HTMLElement>(".side-panel");
  if (!panel) return;

  const startX = e.clientX;
  const startWidth = panel.offsetWidth;

  const onMouseMove = (moveEvent: MouseEvent) => {
    const newWidth = startWidth + (moveEvent.clientX - startX);
    if (newWidth > 200 && newWidth < 600) {
      panel.style.width = `${newWidth}px`;
    }
  };

  const onMouseUp = () => {
    document.removeEventListener("mousemove", onMouseMove);
    document.removeEventListener("mouseup", onMouseUp);
    saveLocalState();
  };

  document.addEventListener("mousemove", onMouseMove);
  document.addEventListener("mouseup", onMouseUp);
};

onMounted(() => {
  loadLocalState();
  initEditor();
  fetchData();
});

onUnmounted(() => {
  saveLocalState();
  if (vditor) {
    vditor.destroy();
    vditor = null;
  }
});
</script>

<style scoped>
/* Vditor 大纲区域背景统一 */
:deep(.vditor-outline) {
  background: var(--bg-card) !important;
}

:deep(.vditor-outline__content) {
  background: var(--bg-card) !important;
}

/* 大纲文字提高对比度 */
:deep(.vditor-outline) {
  color: #e0e0e0 !important;
}

:deep(.vditor-outline__title) {
  color: #ffffff !important;
  font-weight: 600;
}

:deep(.vditor-outline__item) {
  color: #c8c8c8 !important;
}

:deep(.vditor-outline__item:hover) {
  color: #ffffff !important;
  background: rgba(255, 255, 255, 0.08) !important;
}

:deep(.vditor-outline__item--current) {
  color: #409eff !important;
  background: rgba(64, 158, 255, 0.15) !important;
}

/* 统一工具栏按钮样式 */
.toolbar-right .el-button {
  border-radius: 8px;
  font-weight: 500;
  transition: all 0.2s ease;
}

.toolbar-right .el-button:hover {
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

/* "调用详情"按钮样式调整 */
.toolbar-right .el-button:nth-last-child(1) {
  background: var(--bg-secondary);
  border-color: var(--border-color);
  color: var(--text-primary);
}

.toolbar-right .el-button:nth-last-child(1):hover {
  background: var(--bg-hover);
  border-color: var(--accent-primary);
  color: var(--accent-primary);
}

.reports-container {
  display: flex;
  height: calc(100vh - 32px);
  margin: 0;
  background: var(--bg-main);
  position: relative;
  overflow: hidden;
}

/* 统一左侧面板按钮圆角 */
.panel-toolbar .el-button {
  border-radius: 8px;
  transition: all 0.2s ease;
}

.panel-toolbar .el-button:hover {
  transform: translateY(-1px);
}

/* 统一 icon-btn 样式 */
.icon-btn {
  padding: 0 10px;
  flex: 1;
  justify-content: center;
  border-radius: 8px;
}

.icon-btn span {
  margin-left: 4px;
}

/* 新建报告按钮统一样式 */
.generate-btn {
  width: 100%;
  border-radius: 8px;
}

/* 左侧面板 */
.side-panel {
  width: 320px;
  min-width: 200px;
  background: var(--bg-card);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  transition: width 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  z-index: 10;
}

.side-panel.collapsed {
  width: 0;
  min-width: 0;
  border-right: none;
  overflow: hidden;
}

.panel-header {
  padding: 16px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 500;
  flex-shrink: 0;
}

.panel-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.panel-toolbar {
  padding: 12px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-main);
}

.search-form {
  display: flex;
  flex-direction: column;
  gap: 8px;
  margin-bottom: 12px;
}

.filter-inputs {
  display: flex;
  gap: 8px;
}

.filter-type {
  width: 80px;
  flex-shrink: 0;
}

.filter-date {
  flex: 1;
  width: auto !important;
}

.filter-actions {
  display: flex;
  gap: 8px;
}

/* 报告列表 */
.report-group {
  margin-bottom: 16px;
}

.group-title {
  padding: 10px 16px;
  font-size: 12px;
  color: rgba(255, 255, 255, 0.5);
  background: var(--bg-main);
  position: sticky;
  top: 0;
  z-index: 1;
  font-weight: 600;
  letter-spacing: 0.5px;
  text-transform: uppercase;
}

.report-item {
  margin: 10px 14px;
  padding: 16px 18px;
  cursor: pointer;
  border-radius: 12px;
  background: rgba(255, 255, 255, 0.03);
  border: 1px solid rgba(255, 255, 255, 0.08);
  transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.report-item:hover {
  background: rgba(255, 255, 255, 0.06);
  border-color: rgba(255, 255, 255, 0.15);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.2);
  transform: translateY(-2px);
}

.report-item.active {
  background: rgba(64, 158, 255, 0.1);
  border: 1px solid rgba(64, 158, 255, 0.5);
  box-shadow: 0 4px 20px rgba(64, 158, 255, 0.25), 0 0 0 1px rgba(64, 158, 255, 0.1);
  transform: translateY(-2px);
}

.report-item-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 14px;
}

.header-left {
  display: flex;
  align-items: center;
}

:deep(.el-checkbox__inner) {
  background-color: rgba(255, 255, 255, 0.1);
  border-color: rgba(255, 255, 255, 0.3);
}

:deep(.el-checkbox__inner:hover) {
  border-color: #409eff;
}

:deep(.el-checkbox.is-checked .el-checkbox__inner) {
  background-color: #409eff;
  border-color: #409eff;
}

.report-item-title {
  font-size: 15px;
  font-weight: 600;
  color: #ffffff;
  margin-bottom: 8px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  letter-spacing: 0.3px;
  line-height: 1.4;
}

.report-item-time {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.75);
  margin-bottom: 12px;
  font-weight: 500;
  letter-spacing: 0.3px;
}

.report-item-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}

.report-item-date {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.65);
  font-weight: 500;
}

.report-type-tag {
  flex-shrink: 0;
  background: rgba(64, 158, 255, 0.15);
  border: 1px solid rgba(64, 158, 255, 0.3);
  color: #7cb9ff;
  font-weight: 600;
  font-size: 12px;
}

.delete-btn {
  width: 24px;
  height: 24px;
  padding: 0;
  border: none;
  background: transparent;
  color: rgba(255, 255, 255, 0.4);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  border-radius: 6px;
  opacity: 0;
  transition: all 0.2s;
}

.report-item:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  color: #ff4d4f;
  background: rgba(255, 77, 79, 0.15);
}

/* 调整 el-tag 样式使其更紧凑 */
:deep(.el-tag--small) {
  padding: 0 8px;
  height: 22px;
  line-height: 20px;
  border-radius: 4px;
}

:deep(.el-tag--info) {
  background: rgba(255, 255, 255, 0.08);
  border-color: rgba(255, 255, 255, 0.15);
  color: rgba(255, 255, 255, 0.75);
}

:deep(.el-tag--success) {
  background: rgba(103, 194, 58, 0.15);
  border-color: rgba(103, 194, 58, 0.3);
  color: #67c23a;
}

/* 拖拽条 */
.resizer {
  width: 4px;
  cursor: col-resize;
  background: transparent;
  transition: background 0.2s;
  z-index: 20;
}

.resizer:hover,
.resizer:active {
  background: var(--accent-primary);
}

/* 主内容区 */
.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  min-width: 0;
  background: var(--bg-card);
}

.content-toolbar {
  height: 48px;
  padding: 0 16px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
  background: var(--bg-card);
  flex-shrink: 0;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.report-info {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.65);
  font-weight: 500;
}

.content-body {
  flex: 1;
  display: flex;
  overflow: hidden;
  position: relative;
}

.editor-area {
  flex: 1;
  height: 100%;
  position: relative;
  min-width: 0;
}

.editor-wrapper {
  height: 100%;
}

/* 详情面板 */
.detail-drawer :deep(.el-drawer__body) {
  padding: 0;
}

.detail-content {
  padding: 0 20px 20px;
}

.detail-item {
  display: flex;
  margin-bottom: 14px;
  font-size: 13px;
  align-items: center;
  color: #e0e0e0;
}

.detail-item .label {
  color: rgba(255, 255, 255, 0.55);
  width: 80px;
  flex-shrink: 0;
  font-weight: 500;
}

.project-group {
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-color);
}

.project-group:last-child {
  border-bottom: none;
}

.project-group-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.project-name {
  font-weight: 600;
  color: #ffffff;
  font-size: 14px;
}

.project-path {
  font-size: 12px;
  color: rgba(255, 255, 255, 0.55);
  margin-bottom: 12px;
  padding: 6px 10px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 6px;
  word-break: break-all;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.commits-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.commit-item {
  font-size: 12px;
  padding: 8px;
  background: var(--bg-main);
  border-radius: 4px;
}

.commit-date {
  color: rgba(255, 255, 255, 0.6);
  font-size: 12px;
  margin-bottom: 6px;
  font-weight: 500;
}

.commit-message {
  color: #e8e8e8;
  line-height: 1.5;
  margin-bottom: 6px;
  font-size: 13px;
}

.commit-hash {
  color: #7cb9ff;
  font-family: var(--font-mono);
  font-size: 12px;
}

.no-commits {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.5);
  text-align: center;
  padding: 12px;
}

.code-block {
  background: #1e1e1e;
  color: #e8e8e8;
  padding: 14px;
  border-radius: 8px;
  font-family: var(--font-mono);
  font-size: 13px;
  line-height: 1.6;
  white-space: pre-wrap;
  word-break: break-all;
  margin: 0;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.prompt-section {
  margin-bottom: 16px;
}

.prompt-label {
  font-size: 12px;
  font-weight: 600;
  margin-bottom: 10px;
  color: rgba(255, 255, 255, 0.6);
  letter-spacing: 0.3px;
}

.logs-list {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.log-item {
  font-size: 12px;
  font-family: var(--font-mono);
  padding: 5px 10px;
  border-radius: 4px;
  color: #e0e0e0;
}

.log-item.error {
  color: #ff7875;
  background: rgba(248, 81, 73, 0.15);
}

.log-item.success {
  color: #7cb9ff;
}

.log-time {
  color: rgba(255, 255, 255, 0.5);
  margin-right: 10px;
}

.log-step {
  font-weight: 600;
  color: #7cb9ff;
  margin-right: 8px;
}

.log-message {
  color: #e8e8e8;
}

/* 生成中动画覆盖层 */
.generating-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  z-index: 100;
  display: flex;
  align-items: center;
  justify-content: center;
  backdrop-filter: blur(4px);
}

.generating-card {
  width: 400px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
  padding: 32px;
  text-align: center;
  display: flex;
  flex-direction: column;
  align-items: center;
}

.generating-icon {
  width: 64px;
  height: 64px;
  margin-bottom: 16px;
}

.generating-icon.done {
  color: #67c23a;
}

.success-icon {
  font-size: 64px;
}

.spinner {
  animation: rotate 2s linear infinite;
  width: 64px;
  height: 64px;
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
  font-weight: 500;
  margin-bottom: 24px;
}

.progress-steps {
  width: 100%;
  margin-bottom: 24px;
}

.progress-step {
  display: flex;
  gap: 12px;
  text-align: left;
  position: relative;
  padding-bottom: 20px;
}

.progress-step:last-child {
  padding-bottom: 0;
}

.step-indicator {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.step-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #e4e7ed;
  z-index: 1;
}

.step-line {
  width: 2px;
  flex: 1;
  background: #e4e7ed;
  margin: 4px 0;
}

.progress-step.done .step-dot {
  background: #67c23a;
}

.progress-step.done .step-line {
  background: #67c23a;
}

.progress-step.active .step-dot {
  background: var(--accent-primary);
  box-shadow: 0 0 0 4px rgba(64, 158, 255, 0.2);
}

.step-content {
  display: flex;
  flex-direction: column;
}

.step-name {
  font-size: 14px;
  font-weight: 500;
  color: #909399;
}

.progress-step.active .step-name {
  color: var(--accent-primary);
}

.progress-step.done .step-name {
  color: #303133;
}

.step-desc {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.generating-logs {
  width: 100%;
  max-height: 140px;
  overflow-y: auto;
  background: rgba(0, 0, 0, 0.3);
  border-radius: 8px;
  padding: 14px;
  text-align: left;
  margin-bottom: 24px;
  border: 1px solid rgba(255, 255, 255, 0.08);
}

.gen-log-item {
  font-size: 12px;
  font-family: var(--font-mono);
  margin-bottom: 6px;
}

.gen-log-time {
  color: rgba(255, 255, 255, 0.45);
  margin-right: 10px;
}

.gen-log-msg {
  color: #c8c8c8;
}

.gen-log-item.success .gen-log-msg {
  color: #7cb9ff;
}

.gen-log-item.error .gen-log-msg {
  color: #ff7875;
}

/* 对话框内样式 */
.authors-input {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
}

.author-tag {
  margin-bottom: 4px;
}

.form-tip {
  font-size: 12px;
  color: var(--text-muted);
  line-height: 1.5;
  margin-top: 4px;
}

.save-status-wrapper {
  display: flex;
  align-items: center;
  gap: 8px;
}

.save-msg {
  font-size: 12px;
  animation: fadeInOut 3s forwards;
}

.save-msg.success {
  color: #3fb950;
}

.save-msg.error {
  color: #f85149;
}

@keyframes fadeInOut {
  0% {
    opacity: 0;
  }
  10% {
    opacity: 1;
  }
  90% {
    opacity: 1;
  }
  100% {
    opacity: 0;
  }
}

/* A8 提交底部栏 */
.a8-bottom-bar {
  position: sticky;
  bottom: 0;
  background: var(--bg-secondary);
  border-top: 1px solid var(--border-color);
  padding: 10px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  z-index: 10;
}

.a8-selected-count {
  font-size: 13px;
  color: rgba(255, 255, 255, 0.75);
  font-weight: 500;
}
</style>
