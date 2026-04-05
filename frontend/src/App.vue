<template>
  <el-config-provider :locale="zhCn">
    <TitleBar />
    <Loading v-show="!isReady" @ready="isReady = true" />
    <el-container v-show="isReady" class="app-container">
      <el-aside :width="sidebarCollapsed ? '56px' : '180px'">
        <Sidebar
          :collapsed="sidebarCollapsed"
          @toggle="sidebarCollapsed = !sidebarCollapsed"
        />
      </el-aside>
      <el-main>
        <router-view v-slot="{ Component, route }">
          <keep-alive>
            <component :is="Component" :key="route.name" />
          </keep-alive>
        </router-view>
      </el-main>
    </el-container>
  </el-config-provider>
</template>

<script setup lang="ts">
import { ref, onMounted, onUnmounted } from "vue";
import zhCn from "element-plus/es/locale/lang/zh-cn";
import TitleBar from "./components/TitleBar.vue";
import Loading from "./components/Loading.vue";
import Sidebar from "./components/Sidebar.vue";

const isReady = ref(false);
const sidebarCollapsed = ref(false);

const handleResize = () => {
  if (window.innerWidth <= 768) {
    sidebarCollapsed.value = true;
  } else {
    sidebarCollapsed.value = false;
  }
};

onMounted(() => {
  handleResize();
  window.addEventListener("resize", handleResize);
});

onUnmounted(() => {
  window.removeEventListener("resize", handleResize);
});
</script>

<style>
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap");

* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

:root {
  --bg-primary: #0d1117;
  --bg-secondary: #161b22;
  --bg-tertiary: #21262d;
  --bg-card: #161b22;
  --border-color: #484f58; /* 提升边框对比度 (原 #30363d) */
  --text-primary: #f0f6fc; /* 提升主要文字亮度 (原 #e6edf3) */
  --text-secondary: #9ea7b3; /* 提升次要文字亮度 (原 #8b949e) */
  --text-muted: #8b949e; /* 提升弱化文字亮度 (原 #6e7681) */
  --accent-primary: #58a6ff;
  --accent-success: #3fb950;
  --accent-warning: #d29922;
  --accent-danger: #f85149;
  --accent-purple: #a371f7;
}

html,
body,
#app {
  height: 100%;
  font-family:
    "Inter",
    -apple-system,
    BlinkMacSystemFont,
    "Segoe UI",
    sans-serif;
  background: var(--bg-primary);
  color: var(--text-primary);
}

.app-container {
  height: calc(100vh - 32px);
  background: var(--bg-primary);
}

.el-aside {
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-color);
}

.el-main {
  background: var(--bg-primary);
  padding: 0;
}

/* 为除了 Reports 之外的页面添加统一内边距 */
.projects,
.templates,
.tasks,
.settings,
.dashboard,
.help {
  padding: 24px;
  height: 100%;
  box-sizing: border-box;
  overflow-y: auto;
}

/* Element Plus 暗黑覆盖 */
.el-card {
  background: var(--bg-card) !important;
  border: 1px solid var(--border-color) !important;
  color: var(--text-primary) !important;
}

.el-card__header {
  border-bottom: 1px solid var(--border-color) !important;
  color: var(--text-primary) !important;
}

.el-table {
  background: transparent !important;
  color: var(--text-primary) !important;
}

.el-table tr {
  background: var(--bg-secondary) !important;
}

.el-table th.el-table__cell {
  background: var(--bg-tertiary) !important;
  color: var(--text-secondary) !important;
  border-bottom: 1px solid var(--border-color) !important;
}

.el-table td.el-table__cell {
  border-bottom: 1px solid var(--border-color) !important;
}

.el-table--enable-row-hover .el-table__body tr:hover > td {
  background: var(--bg-tertiary) !important;
}

.el-table__empty-text {
  color: var(--text-muted) !important;
}

.el-input__wrapper {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: none !important;
}

.el-input__inner {
  color: var(--text-primary) !important;
}

/* Textarea */
.el-textarea__inner {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-color) !important;
  color: var(--text-primary) !important;
  box-shadow: none !important;
}

.el-textarea__inner:focus {
  border-color: var(--accent-primary) !important;
  box-shadow: 0 0 0 1px var(--accent-primary) !important;
}

.el-textarea__inner::placeholder {
  color: var(--text-muted) !important;
}

.el-input__suffix {
  color: var(--text-muted) !important;
}

.el-input__password {
  color: var(--text-muted) !important;
}

/* 密码显示切换按钮 */
.el-input__suffix .el-input__password {
  color: var(--text-secondary) !important;
}

.el-input__suffix .el-input__password:hover {
  color: var(--text-primary) !important;
}

/* 浏览器自动填充覆盖 */
input:-webkit-autofill,
input:-webkit-autofill:hover,
input:-webkit-autofill:focus {
  -webkit-box-shadow: 0 0 0 1000px var(--bg-tertiary) inset !important;
  -webkit-text-fill-color: var(--text-primary) !important;
  caret-color: var(--text-primary) !important;
}

.el-select__wrapper {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: none !important;
}

.el-select__selected-item span {
  color: var(--text-primary) !important;
}

.el-form-item__label {
  color: var(--text-secondary) !important;
}

/* GitHub 风格按钮 */
.el-button {
  font-weight: 500 !important;
  border-radius: 6px !important;
  transition: all 0.15s ease !important;
}

.el-button--primary {
  background: #238636 !important;
  border-color: #238636 !important;
  color: #fff !important;
}

.el-button--primary:hover {
  background: #2ea043 !important;
  border-color: #2ea043 !important;
}

.el-button--danger {
  background: #da3633 !important;
  border-color: #da3633 !important;
  color: #fff !important;
}

.el-button--danger:hover {
  background: #f85149 !important;
  border-color: #f85149 !important;
}

.el-button--default {
  background: var(--bg-tertiary) !important;
  border-color: var(--border-color) !important;
  color: var(--text-primary) !important;
}

.el-button--default:hover {
  background: #30363d !important;
  border-color: #8b949e !important;
}

.el-button--small {
  font-size: 12px !important;
  padding: 4px 12px !important;
}

.el-dialog {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
}

.el-dialog__header {
  border-bottom: 1px solid var(--border-color) !important;
}

.el-dialog__title {
  color: var(--text-primary) !important;
}

.el-drawer {
  background: var(--bg-secondary) !important;
  border-left: 1px solid var(--border-color) !important;
}

.el-drawer__header {
  color: var(--text-primary) !important;
  border-bottom: 1px solid var(--border-color) !important;
  margin-bottom: 0 !important;
  padding: 16px 20px !important;
}

.el-drawer__body {
  color: var(--text-primary) !important;
}

.el-tag {
  border: none !important;
}

.el-tag--success {
  background: rgba(63, 185, 80, 0.2) !important;
  color: var(--accent-success) !important;
}

.el-tag--warning {
  background: rgba(210, 153, 34, 0.2) !important;
  color: var(--accent-warning) !important;
}

.el-tag--danger {
  background: rgba(248, 81, 73, 0.2) !important;
  color: var(--accent-danger) !important;
}

.el-tag--info {
  background: rgba(139, 148, 158, 0.2) !important;
  color: var(--text-secondary) !important;
}

.el-switch.is-checked .el-switch__core {
  background: var(--accent-primary) !important;
  border-color: var(--accent-primary) !important;
}

.el-date-editor {
  background: var(--bg-tertiary) !important;
}

.el-date-editor .el-input__inner {
  color: var(--text-primary) !important;
}

/* 下拉菜单 */
.el-select-dropdown.el-popper,
.el-popper.is-light {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
}

.el-date-picker__popper,
.el-date-picker__popper.el-popper,
.el-popper.el-date-picker__popper {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
  box-shadow: 0 6px 16px 0 rgba(0, 0, 0, 0.4) !important;
}

.el-date-picker__popper .el-picker-panel {
  background: var(--bg-secondary) !important;
  border-color: var(--border-color) !important;
  color: var(--text-primary) !important;
}

.el-picker-panel {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
  color: var(--text-primary) !important;
}

.el-popper.is-light .el-popper__arrow::before {
  background: var(--bg-secondary) !important;
  border-color: var(--border-color) !important;
}

.el-select-dropdown__list {
  background: var(--bg-secondary) !important;
}

.el-select-dropdown__item {
  color: var(--text-primary) !important;
  background: transparent !important;
}

.el-select-dropdown__item.hover,
.el-select-dropdown__item:hover {
  background: var(--bg-tertiary) !important;
}

.el-select-dropdown__item.selected {
  color: var(--accent-primary) !important;
  background: rgba(88, 166, 255, 0.1) !important;
}

.el-select-dropdown__item.is-disabled {
  color: var(--text-muted) !important;
}

.el-select-group__title {
  color: var(--text-muted) !important;
  background: var(--bg-tertiary) !important;
}

.el-scrollbar__view.el-select-dropdown__list {
  background: var(--bg-secondary) !important;
}

/* 日期选择器内部组件 */
.el-date-picker__header-label {
  color: var(--text-primary) !important;
}

.el-date-picker__header button {
  color: var(--text-secondary) !important;
}

.el-date-picker__header button:hover {
  color: var(--accent-primary) !important;
}

.el-picker-panel__icon-btn {
  color: var(--text-secondary) !important;
}

.el-picker-panel__icon-btn:hover {
  color: var(--accent-primary) !important;
}

.el-date-table {
  color: var(--text-primary) !important;
}

.el-date-table th {
  color: var(--text-secondary) !important;
}

.el-date-table td.available:hover .el-date-table-cell__text {
  background: var(--bg-tertiary) !important;
}

.el-date-table td.prev-month .el-date-table-cell__text,
.el-date-table td.next-month .el-date-table-cell__text {
  color: var(--text-muted) !important;
}

.el-date-table td.disabled .el-date-table-cell__text {
  color: var(--text-muted) !important;
}

.el-picker-panel__shortcut {
  color: var(--text-secondary) !important;
}

.el-picker-panel__shortcut:hover {
  color: var(--accent-primary) !important;
}

.el-time-spinner__item {
  color: var(--text-secondary) !important;
}

.el-time-spinner__item:hover {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
}

.el-month-table td .cell {
  color: var(--text-primary) !important;
}

.el-month-table td:hover .cell {
  background: var(--bg-tertiary) !important;
}

.el-year-table td .cell {
  color: var(--text-primary) !important;
}

.el-year-table td:hover .cell {
  background: var(--bg-tertiary) !important;
}

/* 日期范围选择器 */
.el-date-range-picker {
  background: var(--bg-secondary) !important;
}

.el-date-range-picker__content {
  background: var(--bg-secondary) !important;
  border-color: var(--border-color) !important;
}

.el-date-range-picker__header {
  color: var(--text-primary) !important;
}

.el-date-range-picker__header button {
  color: var(--text-secondary) !important;
}

.el-date-range-picker__header button:hover {
  color: var(--accent-primary) !important;
}

.el-date-editor.el-range-editor {
  background: var(--bg-tertiary) !important;
  border-color: var(--border-color) !important;
}

.el-range-input {
  color: var(--text-primary) !important;
  background: transparent !important;
}

.el-range-input::placeholder {
  color: var(--text-muted) !important;
}

.el-range-separator {
  color: var(--text-secondary) !important;
}

/* 日期范围选择器面板内部 */
.el-picker-panel.el-date-range-picker {
  background: var(--bg-secondary) !important;
  border-color: var(--border-color) !important;
}

.el-picker-panel.el-date-range-picker .el-picker-panel__body {
  background: var(--bg-secondary) !important;
}

.el-picker-panel.el-date-range-picker .el-picker-panel__content {
  background: var(--bg-secondary) !important;
}

.el-picker-panel.el-date-range-picker .el-date-range-picker__content {
  background: var(--bg-secondary) !important;
  border-color: var(--border-color) !important;
}

.el-picker-panel.el-date-range-picker .el-date-range-picker__content.is-left {
  background: var(--bg-secondary) !important;
  border-right-color: var(--border-color) !important;
}

.el-picker-panel.el-date-range-picker .el-date-range-picker__content.is-right {
  background: var(--bg-secondary) !important;
  border-left-color: var(--border-color) !important;
}

.el-picker-panel.el-date-range-picker .el-month-table {
  background: var(--bg-secondary) !important;
}

.el-picker-panel.el-date-range-picker .el-month-table td {
  background: var(--bg-secondary) !important;
}

.el-picker-panel.el-date-range-picker .el-year-table {
  background: var(--bg-secondary) !important;
}

.el-picker-panel.el-date-range-picker .el-year-table td {
  background: var(--bg-secondary) !important;
}

/* 日期范围选择器的确认按钮区域 */
.el-picker-panel.el-date-range-picker .el-picker-panel__footer {
  background: var(--bg-secondary) !important;
  border-top-color: var(--border-color) !important;
}

/* 日期面板中的单元格样式 */
.el-picker-panel .el-date-table {
  background: var(--bg-secondary) !important;
}

.el-picker-panel .el-date-table tbody {
  background: var(--bg-secondary) !important;
}

.el-picker-panel .el-date-table td {
  background: var(--bg-secondary) !important;
}

.el-picker-panel .el-date-table th {
  background: var(--bg-tertiary) !important;
  color: var(--text-secondary) !important;
}

/* 清除按钮和时间选择按钮样式 */
.el-picker-panel .btn {
  color: var(--text-secondary) !important;
}

.el-picker-panel .btn:hover {
  color: var(--accent-primary) !important;
}

/* 快捷方式样式 */
.el-picker-panel .el-picker-panel__sidebar {
  background: var(--bg-secondary) !important;
  border-right-color: var(--border-color) !important;
}

/* 日期范围选择器的分隔线 */
.el-date-range-picker__content .el-date-range-picker__editors-wrap {
  background: var(--bg-secondary) !important;
}

.el-date-range-picker__content .el-date-range-picker__editors-wrap .el-date-editor {
  background: var(--bg-secondary) !important;
}

/* 箭头图标样式 */
.el-icon-arrow-right::before,
.el-icon-arrow-left::before {
  color: var(--text-secondary) !important;
}

/* 清除图标 */
.el-icon-close::before {
  color: var(--text-muted) !important;
}

/* 日期面板中的范围选中样式 */
.el-date-table td.in-range .el-date-table-cell {
  background-color: rgba(88, 166, 255, 0.15) !important;
}

.el-date-table td.start-date .el-date-table-cell__text,
.el-date-table td.end-date .el-date-table-cell__text {
  background: var(--accent-primary) !important;
  color: #ffffff !important;
}

.el-date-table td.start-date .el-date-table-cell__text:hover,
.el-date-table td.end-date .el-date-table-cell__text:hover {
  background: var(--accent-primary) !important;
}

.el-date-range-picker__content {
  background: var(--bg-secondary) !important;
}

.el-date-range-picker__header {
  color: var(--text-primary) !important;
}

.el-date-editor.el-range-editor {
  background: var(--bg-tertiary) !important;
  border-color: var(--border-color) !important;
}

.el-range-input {
  color: var(--text-primary) !important;
  background: transparent !important;
}

.el-range-input::placeholder {
  color: var(--text-muted) !important;
}

.el-range-separator {
  color: var(--text-secondary) !important;
}

/* 时间选择器 */
.el-time-panel {
  background: var(--bg-secondary) !important;
  border-color: var(--border-color) !important;
}

.el-time-panel__content {
  background: var(--bg-secondary) !important;
}

/* 消息提示 */
.el-message {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
}

.el-message__content {
  color: var(--text-primary) !important;
}

.el-message-box {
  background: var(--bg-secondary) !important;
  border: 1px solid var(--border-color) !important;
}

.el-message-box__title {
  color: var(--text-primary) !important;
}

.el-message-box__content {
  color: var(--text-secondary) !important;
}

.el-message-box__btns {
  border-top: 1px solid var(--border-color) !important;
}

/* 表格行背景 */
.el-table tr {
  background-color: var(--bg-card) !important;
}

.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell {
  background: var(--bg-secondary) !important;
}

/* 链接和文字按钮 */
.el-button--primary.is-link {
  color: var(--accent-primary) !important;
}

.el-button--danger.is-link {
  color: var(--accent-danger) !important;
}

.el-button.is-link {
  color: var(--text-secondary) !important;
}

.el-button.is-link:hover {
  color: var(--accent-primary) !important;
}

/* 树形控件 */
.el-tree {
  background: transparent !important;
  color: var(--text-primary) !important;
}

.el-tree-node__content:hover {
  background: var(--bg-tertiary) !important;
}

.el-tree-node.is-current > .el-tree-node__content {
  background: rgba(88, 166, 255, 0.1) !important;
}

/* 进度条 */
.el-step__icon {
  background: var(--bg-tertiary) !important;
  border-color: var(--border-color) !important;
}

.el-step__icon.is-text {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
}

.el-step__icon.is-finish {
  background: var(--accent-primary) !important;
  border-color: var(--accent-primary) !important;
  color: #fff !important;
}

.el-step__line {
  background: var(--border-color) !important;
}

/* 滚动条 */
::-webkit-scrollbar {
  width: 8px;
  height: 8px;
}

::-webkit-scrollbar-track {
  background: var(--bg-primary);
}

::-webkit-scrollbar-thumb {
  background: var(--border-color);
  border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--text-muted);
}

.el-collapse {
  border: none !important;
}

.el-collapse-item__header {
  background: transparent !important;
  color: var(--text-primary) !important;
  border-bottom: 1px solid var(--border-color) !important;
}

.el-collapse-item__wrap {
  background: transparent !important;
  border-bottom: 1px solid var(--border-color) !important;
}

.el-collapse-item__content {
  color: var(--text-primary) !important;
}

.el-steps {
  --el-text-color-primary: var(--text-primary);
}

.el-step__title {
  color: var(--text-primary) !important;
}

.el-step__description {
  color: var(--text-secondary) !important;
}

.el-scrollbar__view {
  color: var(--text-primary);
}

.el-empty__description p {
  color: var(--text-muted) !important;
}

.el-slider__runway {
  background: var(--bg-tertiary) !important;
}

.el-slider__bar {
  background: var(--accent-primary) !important;
}

.el-slider__button {
  border-color: var(--accent-primary) !important;
}

.el-input-number {
  background: var(--bg-tertiary) !important;
}

.el-input-number__decrease,
.el-input-number__increase {
  background: var(--bg-tertiary) !important;
  border-color: var(--border-color) !important;
  color: var(--text-secondary) !important;
}

/* Vditor 暗色适配 */
.vditor {
  --panel-background-color: var(--bg-primary) !important;
  --toolbar-background-color: var(--bg-secondary) !important;
  --textarea-background-color: var(--bg-primary) !important;
  --textarea-text-color: var(--text-primary) !important;
  --border-color: var(--border-color) !important;
}

.vditor-toolbar {
  background: var(--bg-secondary) !important;
  border-bottom: 1px solid var(--border-color) !important;
}

.vditor-sv {
  background: var(--bg-primary) !important;
}

.vditor-reset {
  color: var(--text-primary) !important;
  background: var(--bg-primary) !important;
}

.vditor-ir pre.vditor-reset {
  background: var(--bg-primary) !important;
}

/* Vditor 预览表格 */
.vditor-reset table,
.vditor-sv table {
  border-color: var(--border-color) !important;
}

.vditor-reset table th,
.vditor-sv table th {
  background: var(--bg-tertiary) !important;
  color: var(--text-primary) !important;
  border-color: var(--border-color) !important;
}

.vditor-reset table td,
.vditor-sv table td {
  background: var(--bg-secondary) !important;
  color: var(--text-primary) !important;
  border-color: var(--border-color) !important;
}

.vditor-reset table tr:hover td,
.vditor-sv table tr:hover td {
  background: var(--bg-tertiary) !important;
}

/* Vditor 预览其他元素 */
.vditor-reset h1,
.vditor-reset h2,
.vditor-reset h3,
.vditor-reset h4,
.vditor-reset h5,
.vditor-reset h6 {
  color: var(--text-primary) !important;
  border-bottom-color: var(--border-color) !important;
}

.vditor-reset p,
.vditor-reset li,
.vditor-reset span {
  color: var(--text-primary) !important;
}

.vditor-reset code {
  background: var(--bg-tertiary) !important;
  color: var(--accent-primary) !important;
}

.vditor-reset pre {
  background: var(--bg-tertiary) !important;
  border: 1px solid var(--border-color) !important;
}

.vditor-reset pre code {
  color: var(--text-primary) !important;
}

.vditor-reset blockquote {
  border-left-color: var(--accent-primary) !important;
  color: var(--text-secondary) !important;
}

.vditor-reset a {
  color: var(--accent-primary) !important;
}

.vditor-reset hr {
  border-color: var(--border-color) !important;
}

.vditor-reset img {
  border: 1px solid var(--border-color) !important;
}

/* Vditor 即时渲染模式 */
.vditor-ir .vditor-reset {
  color: var(--text-primary) !important;
}

.vditor-wysiwyg .vditor-reset {
  color: var(--text-primary) !important;
}

.vditor-wysiwyg .vditor-reset table th,
.vditor-wysiwyg .vditor-reset table td {
  border-color: var(--border-color) !important;
  color: var(--text-primary) !important;
}

/* Loading 加载动画 */
.el-loading-mask {
  background-color: rgba(13, 17, 23, 0.85) !important;
}

.el-loading-spinner {
  background: var(--bg-secondary) !important;
  border-radius: 8px !important;
  padding: 20px !important;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.3) !important;
}

.el-loading-spinner .circular {
  width: 36px;
  height: 36px;
}

.el-loading-spinner .path {
  stroke: var(--accent-primary) !important;
}

.el-loading-spinner .el-loading-text {
  color: var(--text-primary) !important;
  margin-top: 10px;
  font-size: 14px;
}

/* v-loading 指令样式 */
.el-loading-parent--relative {
  background: var(--bg-secondary) !important;
}

.el-loading-parent--hidden {
  background: var(--bg-secondary) !important;
}
</style>
