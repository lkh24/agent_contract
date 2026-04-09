<template>
  <div class="results-display">
    <div v-if="loading" class="loading-state">
      <div class="spinner-ring"></div>
      <p class="loading-title">AI 正在分析合同...</p>
      <p class="loading-hint">正在调用 qwen3 识别风险条款，请稍候（约 30–90 秒）</p>
    </div>
    <div v-else-if="analysisResults" class="results-content">
      <div class="section">
        <h3>空白待填项</h3>
        <el-alert
          v-for="(item, index) in analysisResults.blankItems"
          :key="'blank-' + index"
          :title="item"
          type="warning"
          show-icon
          :closable="false"
        ></el-alert>
      </div>
      <div class="section">
        <h3>风险详情</h3>
        <el-card v-for="(risk, index) in analysisResults.riskDetails" :key="'risk-' + index" class="risk-card">
          <template #header>
            <div class="card-header">
              <span>{{ risk.title }}</span>
              <el-tag type="danger">{{ risk.level }}</el-tag>
            </div>
          </template>
          <p><strong>原文引用:</strong> {{ risk.originalQuote }}</p>
          <p><strong>专家建议:</strong> {{ risk.suggestion }}</p>
          <div class="comparison-view">
            <h4>条款对比视图:</h4>
            <div class="comparison-item original">
              <strong>X 原文条款</strong>
              <p>{{ risk.originalClause }}</p>
            </div>
            <div class="comparison-item modified">
              <strong>✓ AI修改后</strong>
              <p>{{ risk.aiClause }}</p>
            </div>
          </div>
        </el-card>
      </div>
    </div>
    <div v-else class="initial-state">
      <p>分析结果将在此处显示</p>
    </div>
  </div>
</template>

<script>
export default {
  name: "ResultsDisplay",
  props: {
    loading: {
      type: Boolean,
      default: false,
    },
    analysisResults: {
      type: Object,
      default: null,
    },
  },
};
</script>

<style scoped>
.loading-state, .initial-state {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  height: 100%;
  color: #909399;
}
.spinner-ring {
  width: 52px;
  height: 52px;
  border: 5px solid #e4e7ed;
  border-top-color: #409eff;
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
  margin-bottom: 16px;
}
@keyframes spin {
  to { transform: rotate(360deg); }
}
.loading-title {
  font-size: 15px;
  font-weight: 600;
  color: #303133;
  margin: 0 0 6px;
}
.loading-hint {
  font-size: 12px;
  color: #909399;
  margin: 0;
}
.section {
  margin-bottom: 20px;
}
.risk-card {
  margin-bottom: 15px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.comparison-view {
  margin-top: 15px;
  border: 1px solid #ebeef5;
  padding: 10px;
  border-radius: 4px;
}
.comparison-item {
  display: flex;
  align-items: flex-start;
}
.comparison-item strong {
  margin-right: 8px;
}
.comparison-item.original {
  color: #f56c6c;
}
.comparison-item.modified {
  color: #67c23a;
}
.comparison-item p {
  margin: 0;
}
</style>