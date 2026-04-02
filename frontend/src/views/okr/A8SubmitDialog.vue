<template>
  <el-dialog
    v-model="visible"
    title="提交到 A8 工时系统"
    width="800px"
    :close-on-click-modal="false"
    destroy-on-close
  >
    <!-- 缺失工作日警告 -->
    <el-alert
      v-if="missingDates.length > 0"
      type="warning"
      :closable="false"
      show-icon
      style="margin-bottom: 16px"
    >
      <template #title>
        检测到 {{ missingDates.length }} 个缺失工作日：
        {{ missingDates.join("、") }}
      </template>
      <template #default>
        <el-button type="warning" size="small" @click="handleAutoFill">
          AI 自动补全
        </el-button>
      </template>
    </el-alert>

    <!-- 已选报告列表 -->
    <div class="selected-reports">
      <div class="section-title">
        已选 {{ selectedReports.length }} 份报告
        <el-button
          v-if="selectedReports.length > 0"
          text
          size="small"
          @click="selectAll"
        >
          {{ allSelected ? "取消全选" : "全选" }}
        </el-button>
      </div>
      <el-checkbox-group v-model="selectedReportIds">
        <div
          v-for="report in selectedReports"
          :key="report.id"
          class="report-item"
        >
          <el-checkbox :value="report.id">
            <span class="report-type">{{ report.type }}</span>
            <span class="report-period">{{ report.dateRange }}</span>
            <span class="report-hours">{{ report.totalHours }}h</span>
          </el-checkbox>
        </div>
      </el-checkbox-group>
    </div>

    <!-- 聚合汇总表格 -->
    <div class="aggregated-section">
      <div class="section-title">
        聚合汇总（共 {{ aggregatedItems.length }} 条工时条目）
      </div>
      <el-table
        :data="aggregatedItems"
        stripe
        border
        size="small"
        max-height="300"
        v-loading="loading"
      >
        <el-table-column prop="activity_date" label="日期" width="110" />
        <el-table-column prop="job_type" label="任务类型" width="120">
          <template #default="{ row }">
            <el-select
              v-if="editMode"
              v-model="row.job_type"
              size="small"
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
        <el-table-column prop="cost_time" label="工时(h)" width="90">
          <template #default="{ row }">
            <el-input-number
              v-if="editMode"
              v-model="row.cost_time"
              :min="0"
              :max="12"
              :step="0.5"
              size="small"
              style="width: 80px"
            />
            <span v-else>{{ row.cost_time }}h</span>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述">
          <template #default="{ row }">
            <span v-if="!editMode" class="desc-text">{{ row.description }}</span>
            <el-input
              v-else
              v-model="row.description"
              type="textarea"
              :rows="2"
              size="small"
            />
          </template>
        </el-table-column>
        <el-table-column v-if="editMode" label="操作" width="60">
          <template #default="{ row }">
            <el-button
              type="danger"
              size="small"
              text
              @click="removeItem(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="total-hours">总计：{{ totalHours }}h</div>
    </div>

    <!-- 新增条目（编辑模式） -->
    <div v-if="editMode" class="add-item-section">
      <el-divider>新增工时条目</el-divider>
      <div class="add-item-form">
        <el-date-picker
          v-model="newItem.date"
          type="date"
          placeholder="选择日期"
          size="small"
          style="width: 130px"
          format="MM-DD"
          value-format="YYYY-MM-DD"
        />
        <el-select
          v-model="newItem.jobType"
          placeholder="任务类型"
          size="small"
          style="width: 120px"
        >
          <el-option label="开发" value="开发" />
          <el-option label="Bug修复" value="Bug修复" />
          <el-option label="需求分析" value="需求分析" />
          <el-option label="测试" value="测试" />
          <el-option label="代码审查" value="代码审查" />
          <el-option label="其他" value="其他" />
        </el-select>
        <el-input-number
          v-model="newItem.costHours"
          :min="0"
          :max="12"
          :step="0.5"
          size="small"
          style="width: 100px"
        />
        <span>h</span>
        <el-input
          v-model="newItem.description"
          placeholder="工作描述"
          size="small"
          style="flex: 1"
        />
        <el-button size="small" @click="addItem">添加</el-button>
      </div>
    </div>

    <!-- AI 补全结果展示 -->
    <div v-if="autoFillResults.length > 0" class="auto-fill-results">
      <el-divider>AI 补全结果（可编辑确认）</el-divider>
      <el-table
        :data="autoFillResults"
        stripe
        border
        size="small"
        max-height="200"
      >
        <el-table-column prop="activity_date" label="日期" width="110" />
        <el-table-column label="任务类型" width="120">
          <template #default="{ row }">
            <el-select v-model="row.job_type" size="small" style="width: 100%">
              <el-option label="开发" value="开发" />
              <el-option label="Bug修复" value="Bug修复" />
              <el-option label="需求分析" value="需求分析" />
              <el-option label="测试" value="测试" />
              <el-option label="代码审查" value="代码审查" />
            </el-select>
          </template>
        </el-table-column>
        <el-table-column label="工时(h)" width="90">
          <template #default="{ row }">
            <el-input-number
              v-model="row.cost_hours"
              :min="0"
              :max="12"
              :step="0.5"
              size="small"
              style="width: 80px"
            />
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述">
          <template #default="{ row }">
            <el-input v-model="row.description" type="textarea" :rows="2" size="small" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="60">
          <template #default="{ row, $index }">
            <el-button
              type="danger"
              size="small"
              text
              @click="removeAutoFillItem($index)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div style="margin-top: 12px; text-align: right">
        <el-button @click="cancelAutoFill">取消</el-button>
        <el-button type="primary" @click="confirmAutoFill">
          确认添加
        </el-button>
      </div>
    </div>

    <!-- 操作按钮 -->
    <template #footer>
      <div class="dialog-footer">
        <el-button @click="visible = false">取消</el-button>
        <el-button v-if="!editMode" @click="editMode = true">
          修改聚合
        </el-button>
        <el-button v-if="editMode" @click="cancelEdit">取消</el-button>
        <el-button
          v-if="editMode"
          type="primary"
          @click="finishEdit"
        >
          完成聚合
        </el-button>
        <el-button
          v-if="!editMode"
          :loading="submitting"
          @click="handleSaveDraft"
        >
          保存草稿
        </el-button>
        <el-button
          v-if="!editMode"
          type="primary"
          :loading="submitting"
          @click="handleSubmit"
        >
          确认提交
        </el-button>
      </div>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import { ref, computed, watch } from "vue";
import { ElMessage } from "element-plus";
import { a8Api } from "@/api/a8";

const props = defineProps<{
  modelValue: boolean;
  selectedReports: Array<{
    id: number;
    type: string;
    dateRange: string;
    totalHours: number;
    startDate: string;
    endDate: string;
  }>;
}>();

const emit = defineEmits(["update:modelValue", "success"]);

const visible = computed({
  get: () => props.modelValue,
  set: (val) => emit("update:modelValue", val),
});

// 状态
const selectedReportIds = ref<number[]>([]);
const allSelected = ref(true);
const aggregatedItems = ref<
  Array<{
    activity_date: string;
    job_type: string;
    cost_time: number;
    description: string;
  }>
>([]);
const missingDates = ref<string[]>([]);
const totalHours = computed(() =>
  aggregatedItems.value
    .reduce((sum, item) => sum + Number(item.cost_time || 0), 0)
    .toFixed(1)
);

const loading = ref(false);
const submitting = ref(false);
const editMode = ref(false);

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

// 编辑前的备份
let backupItems: typeof aggregatedItems.value = [];

// 监听 - 打开时加载预览数据
watch(visible, async (val) => {
  if (val) {
    selectedReportIds.value = props.selectedReports.map((r) => r.id);
    await loadPreview();
  }
});

watch(
  () => props.selectedReports,
  (reports) => {
    selectedReportIds.value = reports.map((r) => r.id);
  }
);

const loadPreview = async () => {
  if (selectedReportIds.value.length === 0) {
    ElMessage.warning("请选择至少一份报告");
    return;
  }

  loading.value = true;
  try {
    const { data } = await a8Api.previewSubmit({
      report_ids: selectedReportIds.value,
    });

    if (data.success) {
      aggregatedItems.value = data.data.items.map((item: any) => ({
        activity_date: item.activity_date,
        job_type: item.job_type || "开发",
        cost_time: Number(item.cost_time || 0),
        description: item.description || "",
      }));
      missingDates.value = data.data.missing_dates || [];
    } else {
      ElMessage.error(data.message || "加载预览失败");
    }
  } catch (e: any) {
    ElMessage.error(e.message || "加载预览失败");
  } finally {
    loading.value = false;
  }
};

const handleAutoFill = async () => {
  if (selectedReportIds.value.length === 0) {
    ElMessage.warning("请选择至少一份报告");
    return;
  }

  loading.value = true;
  try {
    const { data } = await a8Api.autoFill({
      report_ids: selectedReportIds.value,
    });

    if (data.success && data.data.length > 0) {
      autoFillResults.value = data.data.map((item: any) => ({
        activity_date: item.activity_date,
        job_type: item.job_type || "开发",
        cost_hours: Number(item.cost_hours || 0),
        description: item.description || "",
      }));
      ElMessage.success(
        `AI 已生成 ${autoFillResults.value.length} 条工时条目，请确认`
      );
    } else {
      ElMessage.info(data.message || "AI 未能生成补全内容");
    }
  } catch (e: any) {
    ElMessage.error(e.message || "AI 自动补全失败");
  } finally {
    loading.value = false;
  }
};

const confirmAutoFill = () => {
  // 合并到聚合列表
  for (const item of autoFillResults.value) {
    const existIndex = aggregatedItems.value.findIndex(
      (a) => a.activity_date === item.activity_date && a.job_type === item.job_type
    );
    if (existIndex >= 0) {
      // 合并工时
      aggregatedItems.value[existIndex].cost_time += item.cost_hours;
      aggregatedItems.value[existIndex].description +=
        "\n; " + item.description;
    } else {
      aggregatedItems.value.push({ ...item, cost_time: item.cost_hours });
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

// 编辑模式
const selectAll = () => {
  if (allSelected.value) {
    selectedReportIds.value = [];
    allSelected.value = false;
  } else {
    selectedReportIds.value = props.selectedReports.map((r) => r.id);
    allSelected.value = true;
  }
};

const editModeEnter = () => {
  backupItems = JSON.parse(JSON.stringify(aggregatedItems.value));
  editMode.value = true;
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
  if (index >= 0) {
    aggregatedItems.value.splice(index, 1);
  }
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

  // 重置表单
  newItem.value = {
    date: "",
    jobType: "开发",
    costHours: 8,
    description: "",
  };
};

const handleSaveDraft = async () => {
  submitting.value = true;
  try {
    const { data } = await a8Api.saveDraft({
      report_ids: selectedReportIds.value,
      summary: `工时报告-${props.selectedReports.length}份`,
      category_map: {},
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
  submitting.value = true;
  try {
    const { data } = await a8Api.submitReport({
      report_ids: selectedReportIds.value,
      summary: `工时报告-${props.selectedReports.length}份`,
      category_map: {},
    });

    if (data.success) {
      ElMessage.success("提交成功");
      visible.value = false;
      emit("success");
    } else if (data.need_confirm) {
      // 需要确认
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
.selected-reports {
  margin-bottom: 20px;
}

.section-title {
  font-size: 14px;
  font-weight: 500;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.report-item {
  display: flex;
  align-items: center;
  padding: 6px 8px;
  border-radius: 4px;
}

.report-item:hover {
  background: var(--bg-tertiary);
}

.report-type {
  font-weight: 500;
  margin-right: 8px;
}

.report-period {
  color: var(--text-secondary);
  font-size: 13px;
  margin-right: 8px;
}

.report-hours {
  color: var(--accent-primary);
  font-weight: 500;
}

.aggregated-section {
  margin-bottom: 16px;
}

.desc-text {
  font-size: 13px;
  color: var(--text-secondary);
  overflow: hidden;
  text-overflow: ellipsis;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
}

.total-hours {
  margin-top: 8px;
  text-align: right;
  font-weight: 500;
  color: var(--accent-primary);
}

.add-item-section {
  margin-bottom: 16px;
}

.add-item-form {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.auto-fill-results {
  margin-bottom: 16px;
  background: var(--bg-secondary);
  padding: 12px;
  border-radius: 8px;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
}
</style>
