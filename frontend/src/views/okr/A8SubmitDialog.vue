<template>
  <el-drawer
    v-model="visible"
    title="提交到 A8 工时系统"
    direction="rtl"
    size="1200px"
    :close-on-click-modal="false"
    destroy-on-close
    class="a8-submit-drawer"
  >
    <div class="a8-submit-container">
      <!-- 步骤 1: 确认时间范围 -->
      <div v-if="step === 'confirm'" class="step-confirm">
        <div class="step-header">
          <div class="custom-steps">
            <div class="custom-step active">
              <div class="step-icon">
                <el-icon><Calendar /></el-icon>
              </div>
              <div class="step-label">确认时间范围</div>
            </div>
            <div class="step-line"></div>
            <div class="custom-step">
              <div class="step-icon">
                <el-icon><Document /></el-icon>
              </div>
              <div class="step-label">生成汇总</div>
            </div>
            <div class="step-line"></div>
            <div class="custom-step">
              <div class="step-icon">
                <el-icon><Upload /></el-icon>
              </div>
              <div class="step-label">提交确认</div>
            </div>
          </div>
        </div>

        <!-- 时间范围选择区域 -->
        <div class="time-range-section">
          <div class="section-header">
            <el-icon class="section-icon"><Calendar /></el-icon>
            <span class="section-title">选择时间范围</span>
          </div>
          <div class="date-picker-wrapper">
            <div class="date-input-group">
              <div class="date-input-item">
                <label class="date-label">开始日期</label>
                <el-date-picker
                  v-model="confirmStartDate"
                  type="date"
                  placeholder="选择开始日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                  :clearable="false"
                  class="custom-date-picker"
                />
              </div>
              <div class="date-divider">~</div>
              <div class="date-input-item">
                <label class="date-label">结束日期</label>
                <el-date-picker
                  v-model="confirmEndDate"
                  type="date"
                  placeholder="选择结束日期"
                  format="YYYY-MM-DD"
                  value-format="YYYY-MM-DD"
                  :clearable="false"
                  class="custom-date-picker"
                />
              </div>
            </div>
          </div>
        </div>

        <!-- 报告选择区域 -->
        <div class="reports-selection-section">
          <div class="section-header">
            <el-icon class="section-icon"><Document /></el-icon>
            <span class="section-title">选择报告</span>
            <span
              class="section-count"
              :class="{ 'is-active': selectedReportIds.length > 0 }"
              >{{ selectedReportIds.length }} 份已选</span
            >
          </div>
          <el-checkbox-group v-model="selectedReportIds">
            <div class="report-grid">
              <div
                v-for="report in selectedReports"
                :key="report.id"
                class="report-card"
                :class="{
                  'is-selected': selectedReportIds.includes(report.id),
                }"
              >
                <el-checkbox :value="report.id" class="report-checkbox">
                  <div class="report-card-content">
                    <div class="report-header">
                      <div class="report-type-badge">{{ report.type }}</div>
                      <div class="report-hours">{{ report.totalHours }}h</div>
                    </div>
                    <div class="report-project">{{ report.projectName }}</div>
                    <div class="report-period">
                      <el-icon><Calendar /></el-icon>
                      {{ report.dateRange }}
                    </div>
                  </div>
                </el-checkbox>
              </div>
            </div>
          </el-checkbox-group>
        </div>
      </div>

      <!-- 步骤 2: 聚合汇总 -->
      <div v-else-if="step === 'aggregate'" class="step-aggregate">
        <div class="step-header">
          <div class="custom-steps">
            <div class="custom-step finished">
              <div class="step-icon">
                <el-icon><Check /></el-icon>
              </div>
              <div class="step-label">确认时间范围</div>
            </div>
            <div class="step-line finished"></div>
            <div class="custom-step active">
              <div class="step-icon">
                <el-icon><Document /></el-icon>
              </div>
              <div class="step-label">生成汇总</div>
            </div>
            <div class="step-line"></div>
            <div class="custom-step">
              <div class="step-icon">
                <el-icon><Upload /></el-icon>
              </div>
              <div class="step-label">提交确认</div>
            </div>
          </div>
        </div>

        <!-- 缺失工作日警告 - 在 AI 补全或手动编辑时隐藏 -->
        <div
          v-if="
            missingDates.length > 0 && autoFillResults.length === 0 && !editMode
          "
          class="alert-card alert-warning"
        >
          <div class="alert-icon">
            <el-icon><Warning /></el-icon>
          </div>
          <div class="alert-content">
            <div class="alert-title">
              检测到 {{ missingDates.length }} 个缺失工作日
            </div>
            <div class="missing-dates-selector">
              <el-checkbox-group v-model="selectedMissingDates" size="small">
                <el-checkbox-button
                  v-for="date in missingDates"
                  :key="date"
                  :label="date"
                  :value="date"
                >
                  {{ date.slice(5) }}
                </el-checkbox-button>
              </el-checkbox-group>
            </div>
          </div>
          <el-button
            type="warning"
            size="small"
            @click="handleAutoFill"
            :loading="autoFilling"
            :disabled="selectedMissingDates.length === 0"
          >
            <el-icon v-if="!autoFilling"><MagicStick /></el-icon>
            AI 补全 ({{ selectedMissingDates.length }})
          </el-button>
        </div>

        <div
          v-if="
            missingDates.length === 0 &&
            autoFillResults.length === 0 &&
            !editMode
          "
          class="alert-card alert-success"
        >
          <div class="alert-icon">
            <el-icon><CircleCheck /></el-icon>
          </div>
          <div class="alert-content">
            <div class="alert-title">所有工作日已填写完整</div>
          </div>
        </div>

        <!-- AI 补全结果展示 - 优先级最高，显示时隐藏汇总表格 -->
        <div v-if="autoFillResults.length > 0" class="auto-fill-results">
          <div class="result-header">
            <span class="result-title">
              <el-icon><DocumentChecked /></el-icon>
              AI 补全结果确认
            </span>
            <span class="result-count"
              >{{ autoFillResults.length }} 条条目待确认</span
            >
          </div>
          <el-table
            :data="autoFillResults"
            stripe
            size="default"
            max-height="600"
            class="auto-fill-table"
          >
            <el-table-column prop="activity_date" label="日期" width="140" />
            <el-table-column label="任务类型" width="160">
              <template #default="{ row }">
                <el-select
                  v-model="row.job_type"
                  size="default"
                  style="width: 100%"
                >
                  <el-option label="开发" value="开发" />
                  <el-option label="Bug修复" value="Bug修复" />
                  <el-option label="需求分析" value="需求分析" />
                  <el-option label="测试" value="测试" />
                  <el-option label="代码审查" value="代码审查" />
                  <el-option label="需求评审" value="需求评审" />
                  <el-option label="会议" value="会议" />
                  <el-option label="文档" value="文档" />
                  <el-option label="其他" value="其他" />
                </el-select>
              </template>
            </el-table-column>
            <el-table-column
              label="工时(h)"
              width="170"
              align="center"
              header-align="center"
            >
              <template #default="{ row }">
                <el-input-number
                  v-model="row.cost_hours"
                  :min="0"
                  :max="12"
                  :step="0.5"
                  size="default"
                  style="width: 120px"
                  :controls="true"
                  class="centered-input-number"
                />
              </template>
            </el-table-column>
            <el-table-column prop="description" label="描述" min-width="300">
              <template #default="{ row }">
                <el-input
                  v-model="row.description"
                  type="textarea"
                  :autosize="{ minRows: 2, maxRows: 6 }"
                  size="default"
                  placeholder="请输入工作描述"
                />
              </template>
            </el-table-column>
            <el-table-column
              label="操作"
              width="120"
              align="center"
              fixed="right"
            >
              <template #default="{ row, $index }">
                <div class="action-buttons">
                  <el-button
                    type="primary"
                    size="small"
                    text
                    @click="openRegenerateDialog(row, $index)"
                    title="重新生成"
                  >
                    <el-icon><Refresh /></el-icon>
                  </el-button>
                  <el-button
                    type="danger"
                    size="small"
                    text
                    @click="removeAutoFillItem($index)"
                    title="删除"
                  >
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
          <div class="result-actions">
            <el-button @click="cancelAutoFill">取消</el-button>
            <el-button type="primary" @click="confirmAutoFill"
              >确认添加这些条目</el-button
            >
          </div>
        </div>

        <!-- 聚合汇总表格 - AI 结果处理时隐藏 -->
        <div
          v-if="autoFillResults.length === 0"
          class="summary-card"
          :class="{ 'is-editing': editMode }"
        >
          <div class="card-title">
            <span class="title-text">{{
              editMode ? "编辑工时明细" : "工时汇总"
            }}</span>
            <span class="badge">{{ aggregatedItems.length }} 条</span>
            <span class="total-hours">{{ totalHours }}h</span>
          </div>
          <el-table
            :data="aggregatedItems"
            stripe
            size="default"
            :max-height="editMode ? 600 : 400"
            class="summary-table"
          >
            <el-table-column prop="activity_date" label="日期" width="140" />
            <el-table-column prop="job_type" label="任务类型" width="160">
              <template #default="{ row }">
                <el-select
                  v-if="editMode"
                  v-model="row.job_type"
                  size="default"
                  style="width: 100%"
                >
                  <el-option label="开发" value="开发" />
                  <el-option label="Bug修复" value="Bug修复" />
                  <el-option label="需求分析" value="需求分析" />
                  <el-option label="测试" value="测试" />
                  <el-option label="代码审查" value="代码审查" />
                  <el-option label="需求评审" value="需求评审" />
                  <el-option label="会议" value="会议" />
                  <el-option label="文档" value="文档" />
                  <el-option label="其他" value="其他" />
                </el-select>
                <span v-else>{{ row.job_type }}</span>
              </template>
            </el-table-column>
            <el-table-column
              prop="cost_time"
              label="工时(h)"
              width="150"
              align="center"
              header-align="center"
            >
              <template #default="{ row }">
                <el-input-number
                  v-if="editMode"
                  v-model="row.cost_time"
                  :min="0"
                  :max="12"
                  :step="0.5"
                  size="default"
                  style="width: 100px"
                  :controls="false"
                  class="centered-input-number"
                />
                <span v-else class="hours-text">{{ row.cost_time }}h</span>
              </template>
            </el-table-column>
            <el-table-column prop="description" label="描述" min-width="400">
              <template #default="{ row }">
                <div v-if="!editMode" class="desc-text">
                  {{ row.description }}
                </div>
                <el-input
                  v-else
                  v-model="row.description"
                  type="textarea"
                  :autosize="{ minRows: 2, maxRows: 6 }"
                  size="default"
                  placeholder="请输入工作描述"
                />
              </template>
            </el-table-column>
            <el-table-column
              v-if="editMode"
              label="操作"
              width="120"
              align="center"
              fixed="right"
            >
              <template #default="{ row }">
                <div class="action-buttons">
                  <el-button
                    type="primary"
                    size="small"
                    text
                    @click="openRegenerateDialogForAggregated(row)"
                    title="重新生成"
                  >
                    <el-icon><Refresh /></el-icon>
                  </el-button>
                  <el-button
                    type="danger"
                    size="small"
                    text
                    @click="removeItem(row)"
                    title="删除"
                  >
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </template>
            </el-table-column>
          </el-table>
        </div>

        <!-- 新增条目（编辑模式且非 AI 补全时） -->
        <div
          v-if="editMode && autoFillResults.length === 0"
          class="add-item-card"
        >
          <div class="card-title">新增工时条目</div>
          <div class="add-item-form">
            <el-date-picker
              v-model="newItem.date"
              type="date"
              placeholder="日期"
              size="default"
              style="width: 160px"
              format="MM-DD"
              value-format="YYYY-MM-DD"
            />
            <el-select
              v-model="newItem.jobType"
              placeholder="类型"
              size="default"
              style="width: 150px"
            >
              <el-option label="开发" value="开发" />
              <el-option label="Bug修复" value="Bug修复" />
              <el-option label="需求分析" value="需求分析" />
              <el-option label="测试" value="测试" />
              <el-option label="代码审查" value="代码审查" />
              <el-option label="需求评审" value="需求评审" />
              <el-option label="会议" value="会议" />
              <el-option label="文档" value="文档" />
              <el-option label="其他" value="其他" />
            </el-select>
            <el-input-number
              v-model="newItem.costHours"
              :min="0"
              :max="12"
              :step="0.5"
              size="default"
              style="width: 100px"
              :controls="false"
            />
            <span class="unit">h</span>
            <el-input
              v-model="newItem.description"
              placeholder="工作描述"
              size="default"
              style="flex: 1; min-width: 300px"
            />
            <el-button type="primary" size="default" @click="addItem"
              >添加</el-button
            >
          </div>
        </div>
      </div>

      <!-- 步骤 3: 提交确认 -->
      <div v-else-if="step === 'submit'" class="step-submit">
        <div class="step-header">
          <div class="custom-steps">
            <div class="custom-step finished">
              <div class="step-icon">
                <el-icon><Check /></el-icon>
              </div>
              <div class="step-label">确认时间范围</div>
            </div>
            <div class="step-line finished"></div>
            <div class="custom-step finished">
              <div class="step-icon">
                <el-icon><Check /></el-icon>
              </div>
              <div class="step-label">生成汇总</div>
            </div>
            <div class="step-line finished"></div>
            <div class="custom-step active">
              <div class="step-icon">
                <el-icon><Upload /></el-icon>
              </div>
              <div class="step-label">提交确认</div>
            </div>
          </div>
        </div>

        <div class="confirm-card">
          <!-- 模板选择 -->
          <div class="template-selection">
            <div class="section-header">
              <el-icon class="section-icon"><Document /></el-icon>
              <span class="section-title">选择 A8 模板</span>
            </div>
            <el-select
              v-model="selectedTemplateId"
              placeholder="请选择模板"
              style="width: 100%"
              :loading="templateLoading"
              @focus="loadTemplates"
            >
              <el-option
                v-for="t in templateList"
                :key="t.id"
                :label="t.name"
                :value="t.id"
              />
            </el-select>
            <div v-if="templateError" class="template-error">
              <el-icon><Warning /></el-icon>
              {{ templateError }}
              <el-button size="small" @click="loadTemplates">重试</el-button>
            </div>
            <div
              v-if="
                templateList.length === 0 && !templateLoading && !templateError
              "
              class="template-empty"
            >
              当前账号下未找到可用模板，请联系管理员
            </div>
          </div>

          <div class="confirm-item">
            <span class="confirm-label">时间范围</span>
            <span class="confirm-value"
              >{{ confirmStartDate }} ~ {{ confirmEndDate }}</span
            >
          </div>
          <div class="confirm-item">
            <span class="confirm-label">报告数量</span>
            <span class="confirm-value">{{ selectedReportIds.length }} 份</span>
          </div>
          <div class="confirm-item">
            <span class="confirm-label">工时条目</span>
            <span class="confirm-value">{{ aggregatedItems.length }} 条</span>
          </div>
          <div class="confirm-item">
            <span class="confirm-label">总工时</span>
            <span class="confirm-value highlight">{{ totalHours }}h</span>
          </div>
        </div>
      </div>
    </div>
    <!-- end a8-submit-container -->

    <!-- 底部操作栏 -->
    <template #footer>
      <div class="drawer-footer">
        <template v-if="step === 'confirm'">
          <el-button @click="visible = false">取消</el-button>
          <el-button type="primary" @click="handleConfirm" :loading="loading">
            下一步：生成汇总
            <el-icon class="el-icon--right"><ArrowRight /></el-icon>
          </el-button>
        </template>
        <template v-else-if="step === 'aggregate'">
          <el-button @click="step = 'confirm'">上一步</el-button>
          <el-button @click="visible = false">取消</el-button>
          <el-button v-if="!editMode" @click="editMode = true">编辑</el-button>
          <el-button v-if="editMode" @click="cancelEdit">取消编辑</el-button>
          <el-button v-if="editMode" type="primary" @click="finishEdit"
            >完成编辑</el-button
          >
          <el-button v-if="!editMode" @click="step = 'submit'"
            >确认提交</el-button
          >
        </template>
        <template v-else-if="step === 'submit'">
          <el-button @click="step = 'aggregate'">上一步</el-button>
          <el-button @click="visible = false">取消</el-button>
          <el-button :loading="submitting" @click="handleSaveDraft"
            >保存草稿</el-button
          >
          <el-button
            type="primary"
            :loading="submitting"
            :disabled="aggregatedItems.length === 0"
            @click="handleSubmit"
            >确认提交</el-button
          >
        </template>
      </div>
    </template>
  </el-drawer>

  <!-- 重新生成对话框 -->
  <el-dialog
    v-model="regenerateDialogVisible"
    title="重新生成工时条目"
    width="500px"
    :close-on-click-modal="false"
    append-to-body
  >
    <div class="regenerate-dialog-content">
      <div class="current-item">
        <div class="label">当前条目</div>
        <div class="value">
          <span class="date">{{ currentItem?.activity_date }}</span>
          <span class="type">{{ currentItem?.job_type }}</span>
          <span class="hours"
            >{{ currentItem?.cost_time || currentItem?.cost_hours }}h</span
          >
        </div>
        <div class="desc">{{ currentItem?.description }}</div>
      </div>
      <div class="prompt-input">
        <label>调整提示词（可选）</label>
        <el-input
          v-model="regeneratePrompt"
          type="textarea"
          :rows="3"
          placeholder="例如：改成测试工作、增加会议时间、调整描述风格等"
        />
        <div class="hint">输入提示词可以让 AI 按你的要求重新生成描述</div>
      </div>
    </div>
    <template #footer>
      <el-button @click="regenerateDialogVisible = false">取消</el-button>
      <el-button
        type="primary"
        @click="handleRegenerateItem"
        :loading="regenerating"
      >
        <el-icon><MagicStick /></el-icon>
        重新生成
      </el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { ElMessage } from "element-plus";
import {
  Warning,
  CircleCheck,
  DocumentChecked,
  Delete,
  MagicStick,
  ArrowRight,
  Calendar,
  Document,
  Upload,
  Check,
  Refresh,
} from "@element-plus/icons-vue";
import { a8Api } from "../../api/a8";

const props = defineProps<{
  modelValue: boolean;
  selectedReports: Array<{
    id: number;
    type: string;
    dateRange: string;
    totalHours: number;
    startDate: string;
    endDate: string;
    projectName: string;
  }>;
}>();

const emit = defineEmits(["update:modelValue", "success"]);

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit("update:modelValue", val),
});

// 步骤状态
type Step = "confirm" | "aggregate" | "submit";
const step = ref<Step>("confirm");

// 确认步骤的数据
const confirmStartDate = ref("");
const confirmEndDate = ref("");
const selectedReportIds = ref<number[]>([]);

// 聚合步骤的数据
const aggregatedItems = ref<
  Array<{
    activity_date: string;
    job_type: string;
    cost_time: number;
    description: string;
  }>
>([]);
const missingDates = ref<string[]>([]);
const selectedMissingDates = ref<string[]>([]);
const totalHours = computed(() =>
  aggregatedItems.value
    .reduce((sum, item) => sum + Number(item.cost_time || 0), 0)
    .toFixed(1),
);

const loading = ref(false);
const submitting = ref(false);
const editMode = ref(false);
const autoFilling = ref(false);

// 模板选择
const templateList = ref<Array<{ id: string; name: string }>>([]);
const selectedTemplateId = ref("");
const templateLoading = ref(false);
const templateError = ref("");

const loadTemplates = async () => {
  if (templateList.value.length > 0) return; // 已加载则跳过
  templateLoading.value = true;
  templateError.value = "";
  try {
    const { data } = await a8Api.getTemplates();
    if (data.success) {
      templateList.value = data.data || [];
      // 如果之前配置过模板，默认选中
      const savedTemplateId = localStorage.getItem("a8_last_template_id");
      if (
        savedTemplateId &&
        templateList.value.some((t) => t.id === savedTemplateId)
      ) {
        selectedTemplateId.value = savedTemplateId;
      }
    } else {
      templateError.value = data.message || "加载模板失败";
    }
  } catch (e: any) {
    templateError.value = e.message || "加载模板失败";
  } finally {
    templateLoading.value = false;
  }
};

// AI 补全
const autoFillResults = ref<
  Array<{
    activity_date: string;
    job_type: string;
    cost_hours: number;
    description: string;
  }>
>([]);

// 新增条目
const newItem = ref({
  date: "",
  jobType: "开发",
  costHours: 8,
  description: "",
});

let backupItems: typeof aggregatedItems.value = [];

// 重新生成相关
const regenerateDialogVisible = ref(false);
const regeneratePrompt = ref("");
const currentItem = ref<any>(null);
const currentItemSource = ref<"autoFill" | "aggregated">("aggregated");
const currentItemIndex = ref(-1);
const regenerating = ref(false);

watch(visible, (val) => {
  if (val) {
    step.value = "confirm";
    selectedReportIds.value = props.selectedReports.map((r) => r.id);
    const startDates = props.selectedReports
      .map((r) => r.startDate)
      .filter(Boolean);
    const endDates = props.selectedReports
      .map((r) => r.endDate)
      .filter(Boolean);
    if (startDates.length > 0) confirmStartDate.value = startDates.sort()[0];
    if (endDates.length > 0)
      confirmEndDate.value = endDates.sort()[endDates.length - 1];
    editMode.value = false;
    autoFillResults.value = [];
    // 重置模板选择状态
    templateList.value = [];
    selectedTemplateId.value = "";
    templateError.value = "";
    // 尝试恢复上次选择的模板
    const savedTemplateId = localStorage.getItem("a8_last_template_id");
    if (savedTemplateId) {
      selectedTemplateId.value = savedTemplateId;
    }
    // 立即加载模板列表
    loadTemplates();
  }
});

watch(
  () => props.selectedReports,
  (reports) => {
    selectedReportIds.value = reports.map((r) => r.id);
  },
);

const handleConfirm = async () => {
  if (!confirmStartDate.value || !confirmEndDate.value) {
    ElMessage.warning("请选择时间范围");
    return;
  }
  if (selectedReportIds.value.length === 0) {
    ElMessage.warning("请选择至少一份报告");
    return;
  }

  loading.value = true;
  try {
    const { data } = await a8Api.previewSubmit({
      report_ids: selectedReportIds.value,
      start_date: confirmStartDate.value,
      end_date: confirmEndDate.value,
    });

    if (data.success) {
      // 不再自动生成工时条目，只显示报告内容和缺失工作日
      const existingDates = data.data.existing_dates || []; // 报告中有提交的日期
      const allMissing = data.data.missing_dates || []; // 时间范围内所有缺失
      // 缺失工作日 = 所有缺失 - 报告中有提交的日期
      missingDates.value = allMissing.filter((d) => !existingDates.includes(d));
      // 默认全选所有缺失工作日
      selectedMissingDates.value = [...missingDates.value];
      step.value = "aggregate";
    } else {
      ElMessage.error(data.message || "生成汇总失败");
    }
  } catch (e: any) {
    ElMessage.error(e.message || "生成汇总失败");
  } finally {
    loading.value = false;
  }
};

const handleAutoFill = async () => {
  if (selectedReportIds.value.length === 0) {
    ElMessage.warning("请选择至少一份报告");
    return;
  }

  if (selectedMissingDates.value.length === 0) {
    ElMessage.warning("请至少选择一个缺失工作日");
    return;
  }

  autoFilling.value = true;
  try {
    const { data } = await a8Api.autoFill({
      report_ids: selectedReportIds.value,
      start_date: confirmStartDate.value,
      end_date: confirmEndDate.value,
      missing_dates: selectedMissingDates.value,
    });

    if (data.success && data.data.length > 0) {
      autoFillResults.value = data.data.map((item: any) => ({
        activity_date: item.activity_date,
        job_type: "开发",
        cost_hours: Number(item.cost_hours || 0),
        description: item.description || "",
      }));
      ElMessage.success(
        `AI 已生成 ${autoFillResults.value.length} 条工时条目，请确认`,
      );
    } else {
      ElMessage.info(data.message || "AI 未能生成补全内容");
    }
  } catch (e: any) {
    ElMessage.error(e.message || "AI 自动补全失败");
  } finally {
    autoFilling.value = false;
  }
};

const confirmAutoFill = () => {
  for (const item of autoFillResults.value) {
    const existIndex = aggregatedItems.value.findIndex(
      (a) => a.activity_date === item.activity_date,
    );
    if (existIndex >= 0) {
      aggregatedItems.value[existIndex].cost_time += item.cost_hours;
      aggregatedItems.value[existIndex].description +=
        `\n; ${item.description}`;
      aggregatedItems.value[existIndex].job_type = "开发";
    } else {
      aggregatedItems.value.push({
        activity_date: item.activity_date,
        job_type: "开发",
        cost_time: item.cost_hours,
        description: item.description,
      });
    }
  }
  autoFillResults.value = [];
  missingDates.value = [];
  ElMessage.success("已添加 AI 生成的工时条目");
};

const cancelAutoFill = () => {
  autoFillResults.value = [];
};

const removeAutoFillItem = (index: number) => {
  autoFillResults.value.splice(index, 1);
};

// 打开重新生成对话框（AI补全结果）
const openRegenerateDialog = (row: any, index: number) => {
  currentItem.value = row;
  currentItemSource.value = "autoFill";
  currentItemIndex.value = index;
  regeneratePrompt.value = "";
  regenerateDialogVisible.value = true;
};

// 打开重新生成对话框（工时汇总）
const openRegenerateDialogForAggregated = (row: any) => {
  currentItem.value = row;
  currentItemSource.value = "aggregated";
  currentItemIndex.value = aggregatedItems.value.indexOf(row);
  regeneratePrompt.value = "";
  regenerateDialogVisible.value = true;
};

// 重新生成单个条目
const handleRegenerateItem = async () => {
  if (!currentItem.value) return;

  regenerating.value = true;
  try {
    const { data } = await a8Api.regenerateItem({
      report_ids: selectedReportIds.value,
      start_date: confirmStartDate.value,
      end_date: confirmEndDate.value,
      item: {
        activity_date: currentItem.value.activity_date,
        job_type: currentItem.value.job_type,
        cost_hours: currentItem.value.cost_hours || currentItem.value.cost_time,
        description: currentItem.value.description,
      },
      prompt: regeneratePrompt.value,
    });

    if (data.success && data.data) {
      const newItem = {
        activity_date: data.data.activity_date,
        job_type: "开发",
        cost_hours: Number(
          data.data.cost_hours ||
            currentItem.value.cost_hours ||
            currentItem.value.cost_time,
        ),
        description: data.data.description || "",
      };

      if (currentItemSource.value === "autoFill") {
        autoFillResults.value[currentItemIndex.value] = newItem;
      } else {
        aggregatedItems.value[currentItemIndex.value] = {
          activity_date: newItem.activity_date,
          job_type: newItem.job_type,
          cost_time: newItem.cost_hours,
          description: newItem.description,
        };
      }

      ElMessage.success("重新生成成功");
      regenerateDialogVisible.value = false;
    } else {
      ElMessage.error(data.message || "重新生成失败");
    }
  } catch (e: any) {
    // 如果后端API不存在，使用本地模拟
    if (regeneratePrompt.value) {
      const prompt = regeneratePrompt.value.toLowerCase();
      if (prompt.includes("测试") || prompt.includes("test")) {
        currentItem.value.description = `根据要求调整为测试工作：${currentItem.value.description}`;
      } else if (prompt.includes("会议") || prompt.includes("meeting")) {
        currentItem.value.description = `根据要求调整为会议时间：${currentItem.value.description}`;
      } else if (prompt.includes("bug") || prompt.includes("修复")) {
        currentItem.value.description = `根据要求调整为Bug修复：${currentItem.value.description}`;
      } else {
        currentItem.value.description = `${regeneratePrompt.value} - ${currentItem.value.description}`;
      }
      currentItem.value.job_type = "开发";

      if (currentItemSource.value === "aggregated") {
        aggregatedItems.value[currentItemIndex.value] = {
          ...currentItem.value,
          cost_time:
            currentItem.value.cost_hours || currentItem.value.cost_time,
        };
      }

      ElMessage.success("已根据提示词调整条目");
      regenerateDialogVisible.value = false;
    } else {
      ElMessage.error(e.message || "重新生成失败");
    }
  } finally {
    regenerating.value = false;
  }
};

const cancelEdit = () => {
  aggregatedItems.value = backupItems;
  editMode.value = false;
};

const finishEdit = () => {
  editMode.value = false;
};

const removeItem = (item: any) => {
  const index = aggregatedItems.value.indexOf(item);
  if (index >= 0) aggregatedItems.value.splice(index, 1);
};

const addItem = () => {
  if (!newItem.value.date) {
    ElMessage.warning("请选择日期");
    return;
  }
  if (!newItem.value.description) {
    ElMessage.warning("请输入工作描述");
    return;
  }
  aggregatedItems.value.push({
    activity_date: newItem.value.date,
    job_type: newItem.value.jobType,
    cost_time: newItem.value.costHours,
    description: newItem.value.description,
  });
  newItem.value = { date: "", jobType: "开发", costHours: 8, description: "" };
};

const handleSaveDraft = async () => {
  if (!selectedTemplateId.value) {
    ElMessage.warning("请选择 A8 模板");
    return;
  }
  submitting.value = true;
  try {
    localStorage.setItem("a8_last_template_id", selectedTemplateId.value);

    const { data } = await a8Api.saveDraft({
      report_ids: selectedReportIds.value,
      summary: `工时报告-${selectedReportIds.value.length}份`,
      template_id: selectedTemplateId.value,
      category_map: {},
      work_items: aggregatedItems.value.map((item) => ({
        activity_date: item.activity_date,
        job_type: item.job_type,
        cost_time: Number(item.cost_time || 0),
        description: item.description || "",
      })),
    });
    if (data.success) {
      ElMessage.success("草稿保存成功");
      visible.value = false;
      emit("success");
    } else {
      ElMessage.error(data.message || "保存失败");
    }
  } catch (e: any) {
    ElMessage.error(e.message || "保存失败");
  } finally {
    submitting.value = false;
  }
};

const handleSubmit = async () => {
  if (!selectedTemplateId.value) {
    ElMessage.warning("请选择 A8 模板");
    return;
  }
  submitting.value = true;
  try {
    // 保存选择的模板到 localStorage
    localStorage.setItem("a8_last_template_id", selectedTemplateId.value);

    const { data } = await a8Api.submitReport({
      report_ids: selectedReportIds.value,
      summary: `工时报告-${selectedReportIds.value.length}份`,
      template_id: selectedTemplateId.value,
      category_map: {},
      work_items: aggregatedItems.value.map((item) => ({
        activity_date: item.activity_date,
        job_type: item.job_type,
        cost_time: Number(item.cost_time || 0),
        description: item.description || "",
      })),
    });
    if (data.success) {
      ElMessage.success("提交成功");
      visible.value = false;
      emit("success");
    } else if (data.need_confirm) {
      ElMessage.warning(data.message);
    } else {
      ElMessage.error(data.message || "提交失败");
    }
  } catch (e: any) {
    ElMessage.error(e.message || "提交失败");
  } finally {
    submitting.value = false;
  }
};
</script>

<style scoped>
/* ========================================================================= 
   NEW DARK THEME / HIGH FIDELITY STYLES
   ========================================================================= */
.a8-submit-container {
  --bg-base: #0b0f19;
  --bg-modal: #131b2c;
  --bg-card: #1a2438;
  --bg-card-hover: #1e293b;
  --border-subtle: rgba(255, 255, 255, 0.08);
  --border-medium: rgba(255, 255, 255, 0.15);
  --accent-primary: #3b82f6;
  --accent-primary-hover: #2563eb;
  --accent-glow: rgba(59, 130, 246, 0.25);
  --accent-success: #10b981;
  --accent-success-hover: #059669;
  --text-primary: #f8fafc;
  --text-secondary: #94a3b8;
  --text-tertiary: #64748b;
  --text-muted: #64748b;
  --shadow-card-active:
    0 0 0 1px var(--accent-primary), 0 8px 24px var(--accent-glow);
  --transition-smooth: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
  color: var(--text-primary);
}

:global(.a8-submit-drawer) {
  background-color: #131b2c !important;
  border-left: 1px solid rgba(255, 255, 255, 0.08) !important;
}
:global(.a8-submit-drawer .el-drawer__header) {
  border-bottom: 1px solid rgba(255, 255, 255, 0.08) !important;
  margin-bottom: 0 !important;
  padding: 1.25rem 1.5rem !important;
  color: #f8fafc !important;
  background: rgba(19, 27, 44, 0.8) !important;
  backdrop-filter: blur(8px) !important;
}
:global(.a8-submit-drawer .el-drawer__title) {
  font-size: 1rem !important;
  font-weight: 500 !important;
}
:global(.a8-submit-drawer .el-drawer__body) {
  background-color: #0b0f19 !important;
  background-image: radial-gradient(
    circle at 50% 0%,
    rgba(59, 130, 246, 0.05) 0%,
    transparent 50%
  ) !important;
  padding: 24px 40px !important;
  color: #f8fafc !important;
}
:global(.a8-submit-drawer .el-drawer__footer) {
  border-top: 1px solid rgba(255, 255, 255, 0.08) !important;
  background: rgba(19, 27, 44, 0.8) !important;
  backdrop-filter: blur(8px) !important;
  padding: 1.5rem 2.5rem !important;
}

/* ========================================================================= 
   1. Stepper 进度条重构
   ========================================================================= */
.step-header {
  margin-bottom: 32px;
}

.custom-steps {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 0;
  padding: 20px 40px;
  background: transparent;
  border-radius: 16px;
  max-width: 800px;
  margin: 0 auto;
}

.custom-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  position: relative;
  width: 120px;
  z-index: 1;
}

.step-icon {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: var(--bg-card) !important;
  border: 1px solid var(--border-medium) !important;
  color: var(--text-secondary) !important;
  font-size: 20px !important;
  transition: var(--transition-smooth) !important;
}

.custom-step.active .step-icon {
  background: var(--accent-primary) !important;
  border-color: var(--accent-primary) !important;
  color: #fff !important;
  box-shadow: 0 0 20px var(--accent-glow) !important;
}

.custom-step.finished .step-icon {
  background: var(--accent-success) !important;
  border-color: var(--accent-success) !important;
  color: #fff !important;
}

.step-label {
  font-size: 0.875rem !important;
  color: var(--text-tertiary) !important;
  font-weight: 500 !important;
  white-space: nowrap !important;
  transition: var(--transition-smooth) !important;
}

.custom-step.active .step-label {
  color: var(--accent-primary) !important;
  text-shadow: 0 0 10px rgba(59, 130, 246, 0.3) !important;
  font-weight: 600 !important;
}

.custom-step.finished .step-label {
  color: var(--accent-success) !important;
  font-weight: 600 !important;
}

.step-line {
  flex: 1 !important;
  height: 2px !important;
  background: var(--border-subtle) !important;
  margin: 0 10px !important;
  margin-bottom: 28px !important;
  position: relative !important;
  transition: background 0.3s ease !important;
}

.step-line.finished {
  background: var(--accent-success) !important;
}

/* ========================================================================= 
   2. Section Headers
   ========================================================================= */
.section-header {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding-bottom: 1rem;
  border-bottom: 1px solid var(--border-subtle) !important;
  margin-bottom: 1.5rem !important;
}

.section-title {
  font-size: 1rem !important;
  font-weight: 500 !important;
  color: var(--text-primary) !important;
}

.section-icon {
  color: var(--accent-primary) !important;
  font-size: 20px !important;
}

.section-count {
  margin-left: auto;
  background: transparent !important;
  color: var(--text-tertiary) !important;
  border: 1px solid var(--border-medium) !important;
  padding: 0.25rem 0.75rem !important;
  border-radius: 20px !important;
  font-size: 0.75rem !important;
  font-weight: 600 !important;
  transition: var(--transition-smooth) !important;
}

.section-count.is-active {
  background: rgba(59, 130, 246, 0.15) !important;
  color: var(--accent-primary) !important;
  border-color: rgba(59, 130, 246, 0.3) !important;
}

/* ========================================================================= 
   3. 时间范围选择区重构
   ========================================================================= */
.time-range-section {
  background: var(--bg-card) !important;
  border-radius: 16px !important;
  padding: 24px !important;
  margin-bottom: 2.5rem !important;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08) !important;
}

.date-picker-wrapper {
  padding: 0 !important;
}

.date-input-group {
  display: flex;
  align-items: center;
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-subtle);
  border-radius: 12px;
  padding: 0.5rem;
  max-width: 600px;
  transition: var(--transition-smooth);
}

.date-input-group:focus-within {
  border-color: var(--accent-primary);
  box-shadow: 0 0 0 3px var(--accent-glow);
}

.date-input-item {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 0.25rem;
  padding: 0.5rem 1rem;
  border-radius: 8px;
  transition: background 0.2s;
  min-width: 140px;
}

.date-input-item:hover {
  background: rgba(255, 255, 255, 0.03);
}

.date-label {
  font-size: 0.75rem !important;
  color: var(--text-tertiary) !important;
  font-weight: 500 !important;
}

.date-divider {
  color: var(--text-tertiary) !important;
  padding: 0 0.5rem !important;
  font-size: 1.2rem !important;
  font-weight: 300 !important;
}

.custom-date-picker {
  width: 100% !important;
}

.custom-date-picker :deep(.el-input__wrapper) {
  background: transparent !important;
  border: none !important;
  box-shadow: none !important;
  padding: 0 !important;
}

.custom-date-picker :deep(.el-input__inner) {
  color: var(--text-primary) !important;
  font-size: 1rem !important;
  font-weight: 500 !important;
  padding: 0 !important;
}

.custom-date-picker :deep(.el-input__prefix) {
  display: none !important;
}

/* ========================================================================= 
   4. 报告选择卡片重构
   ========================================================================= */
.reports-selection-section {
  background: var(--bg-card) !important;
  border-radius: 16px !important;
  padding: 24px !important;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08) !important;
}

.report-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr)) !important;
  gap: 1.25rem !important;
}

.report-card {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: 12px !important;
  cursor: pointer !important;
  position: relative !important;
  transition: var(--transition-smooth) !important;
  min-height: 140px !important;
}

.report-card:hover {
  background: var(--bg-hover) !important;
  transform: translateY(-2px) !important;
  border-color: var(--accent-primary) !important;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15) !important;
}

.report-card.is-selected {
  background: rgba(59, 130, 246, 0.05) !important;
  box-shadow: var(--shadow-card-active) !important;
  border-color: var(--accent-primary) !important;
}

.report-checkbox {
  display: block !important;
  width: 100% !important;
}

.report-checkbox :deep(.el-checkbox__input) {
  position: absolute !important;
  top: 1.25rem !important;
  right: 1.25rem !important;
  z-index: 10 !important;
}

.report-checkbox :deep(.el-checkbox__inner) {
  width: 20px !important;
  height: 20px !important;
  border-radius: 6px !important;
}

.report-checkbox :deep(.el-checkbox__label) {
  display: block !important;
  width: 100% !important;
  padding: 0 !important;
  color: transparent !important;
}

.report-checkbox :deep(.el-checkbox__label .report-card-content) {
  color: var(--text-primary) !important;
}

.report-card-content {
  padding: 1.25rem !important;
  display: flex !important;
  flex-direction: column !important;
  gap: 1rem !important;
}

.report-header {
  display: flex !important;
  justify-content: space-between !important;
  align-items: flex-start !important;
  padding-right: 30px !important;
}

.report-type-badge {
  background: var(--accent-primary) !important;
  color: white !important;
  font-size: 12px !important;
  padding: 4px 10px !important;
  border-radius: 6px !important;
  font-weight: 600 !important;
}

.report-hours {
  font-size: 1.125rem !important;
  font-weight: 700 !important;
  color: var(--accent-primary) !important;
}

.report-project {
  font-size: 14px !important;
  font-weight: 500 !important;
  color: var(--text-primary) !important;
  margin-top: 0.25rem !important;
  white-space: nowrap !important;
  overflow: hidden !important;
  text-overflow: ellipsis !important;
}

.report-period {
  display: flex !important;
  align-items: center !important;
  gap: 0.5rem !important;
  color: var(--text-muted) !important;
  font-size: 0.75rem !important;
  margin-top: 0.5rem !important;
}

/* ========================================================================= 
   5. Footer Buttons
   ========================================================================= */
.drawer-footer {
  display: flex;
  justify-content: flex-end;
  gap: 16px;
}

.drawer-footer :deep(.el-button) {
  padding: 0.75rem 1.5rem !important;
  border-radius: 8px !important;
  font-size: 0.95rem !important;
  font-weight: 500 !important;
  transition: var(--transition-smooth) !important;
  height: auto !important;
}

.drawer-footer :deep(.el-button--default) {
  background: transparent !important;
  color: var(--text-primary) !important;
  border: 1px solid var(--border-medium) !important;
}

.drawer-footer :deep(.el-button--primary) {
  background: var(--accent-success) !important;
  color: white !important;
  border: none !important;
  box-shadow: 0 4px 12px rgba(16, 185, 129, 0.2) !important;
}

.drawer-footer :deep(.el-button--primary:hover) {
  background: var(--accent-success-hover) !important;
  transform: translateY(-1px) !important;
}

/* ========================================================================= 
   6. Step 2 & 3 Styles
   ========================================================================= */
.step-aggregate {
  display: flex;
  flex-direction: column;
  gap: 0;
}

.form-card,
.alert-card,
.summary-card,
.add-item-card,
.auto-fill-results,
.confirm-card {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-subtle) !important;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.summary-card.is-editing {
  border-color: var(--accent-primary) !important;
  box-shadow: 0 0 20px var(--accent-glow) !important;
}

.card-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  gap: 10px;
}

.badge {
  background: var(--accent-primary);
  color: #fff;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 13px;
  font-weight: normal;
}

.total-hours {
  margin-left: auto;
  color: var(--accent-primary);
  font-weight: 700;
  font-size: 18px;
  background: rgba(59, 130, 246, 0.1);
  padding: 6px 12px;
  border-radius: 8px;
}

.alert-warning {
  border-color: rgba(230, 162, 60, 0.3) !important;
  background: rgba(230, 162, 60, 0.08) !important;
  display: flex;
  align-items: center;
  gap: 20px;
}

.alert-success {
  border-color: rgba(103, 194, 58, 0.3) !important;
  background: rgba(103, 194, 58, 0.08) !important;
  display: flex;
  align-items: center;
  gap: 20px;
}

.alert-icon {
  font-size: 24px;
}

.alert-warning .alert-icon {
  color: #e6a23c;
}
.alert-success .alert-icon {
  color: #67c23a;
}

.alert-content {
  flex: 1;
}

.alert-title {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 16px;
}

.missing-dates-selector {
  margin-top: 12px;
}

.missing-dates-selector :deep(.el-checkbox-group) {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.missing-dates-selector :deep(.el-checkbox-button__inner) {
  background: var(--bg-secondary);
  border: 1px solid var(--border-subtle);
  color: var(--text-secondary);
  border-radius: 6px;
  padding: 6px 12px;
}

.missing-dates-selector
  :deep(.el-checkbox-button.is-checked .el-checkbox-button__inner) {
  background: var(--accent-primary);
  border-color: var(--accent-primary);
  color: white;
}

.auto-fill-results {
  border-color: var(--accent-primary) !important;
  background: rgba(59, 130, 246, 0.02) !important;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3) !important;
}

.auto-fill-table,
.summary-table {
  border-radius: 8px;
  overflow: hidden;
  background: transparent !important;
}

/* 修复暗色模式下表格条纹颜色 */
.auto-fill-table :deep(.el-table__row--striped) td,
.summary-table :deep(.el-table__row--striped) td {
  background: rgba(255, 255, 255, 0.02) !important;
}

/* 增强 Hover 效果兼容暗色模式 */
.auto-fill-table :deep(.el-table__body tr:hover) > td,
.summary-table :deep(.el-table__body tr:hover) > td {
  background-color: var(--bg-card-hover) !important;
}

/* 强制覆盖 Element Plus 默认的白色背景 */
:deep(.el-table) {
  --el-table-bg-color: transparent;
  --el-table-tr-bg-color: transparent;
}

:deep(.el-table__row--striped) {
  background-color: rgba(255, 255, 255, 0.02) !important;
}

.summary-table :deep(.el-table__header th),
.auto-fill-table :deep(.el-table__header th) {
  background: rgba(0, 0, 0, 0.2) !important;
  color: var(--text-secondary) !important;
  border-bottom: 1px solid var(--border-subtle) !important;
}

.summary-table :deep(.el-table__body tr),
.auto-fill-table :deep(.el-table__body tr) {
  background: var(--bg-card) !important;
}

/* 居中输入框文字并确保输入框本身居中 */
:deep(.centered-input-number) {
  margin: 0 auto;
  display: flex !important;
}

:deep(.centered-input-number .el-input__inner) {
  text-align: center !important;
  padding: 0 !important;
}

.summary-table :deep(.el-table__body td),
.auto-fill-table :deep(.el-table__body td) {
  border-bottom: 1px solid var(--border-subtle) !important;
  padding: 12px 16px !important;
}

.result-actions {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
  margin-top: 24px;
  padding-top: 16px;
  border-top: 1px solid var(--border-subtle);
}

.desc-text {
  font-size: 0.875rem;
  line-height: 1.6;
  color: var(--text-secondary);
  white-space: pre-wrap;
}

.hours-text {
  color: var(--accent-primary);
  font-weight: 700;
  font-size: 16px;
}

.add-item-form {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
  padding: 10px 0;
}

.action-buttons {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
}

.template-selection {
  margin-bottom: 24px;
}

.template-error {
  display: flex;
  align-items: center;
  gap: 8px;
  color: #e6a23c;
  margin-top: 8px;
  font-size: 13px;
}

.template-empty {
  color: var(--text-tertiary);
  margin-top: 8px;
  font-size: 13px;
}

.confirm-card {
  padding: 32px;
}

.confirm-item {
  display: flex;
  justify-content: space-between;
  padding: 20px 0;
  border-bottom: 1px solid var(--border-subtle);
}

.confirm-item:last-child {
  border-bottom: none;
}

.confirm-label {
  color: var(--text-secondary);
  font-size: 15px;
}

.confirm-value {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 15px;
}

.confirm-value.highlight {
  color: var(--accent-primary);
  font-size: 20px;
  font-weight: 700;
}

.regenerate-dialog-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.current-item {
  padding: 16px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.current-item .label {
  font-size: 12px;
  color: var(--text-muted);
  margin-bottom: 8px;
}

.current-item .value {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 8px;
}

.current-item .date {
  font-weight: 600;
  color: var(--text-primary);
}

.current-item .type {
  padding: 2px 8px;
  background: var(--accent-primary);
  color: #fff;
  border-radius: 4px;
  font-size: 12px;
}

.current-item .hours {
  color: var(--accent-primary);
  font-weight: 700;
}

.current-item .desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.prompt-input {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.prompt-input label {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.prompt-input .hint {
  font-size: 12px;
  color: var(--text-muted);
}

.unit {
  color: var(--text-muted);
  font-size: 13px;
}
</style>
