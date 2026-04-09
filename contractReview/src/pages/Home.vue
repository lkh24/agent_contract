<template>
  <div class="contract-review-container">
    <div class="form-section">
      <ContractForm @submit="handleContractAnalysis" :loading="loading"></ContractForm>
    </div>
    <div class="result-section">
      <ResultsDisplay :loading="loading" :analysisResults="analysisResults"></ResultsDisplay>
    </div>
  </div>
</template>

<script>
import ContractForm from "../components/UploadArea.vue";
import ResultsDisplay from "../components/ResultDisplay.vue";
import { analyzeContract } from "../services/api";

export default {
  name: "Home",
  components: {
    ContractForm,
    ResultsDisplay,
  },
  data() {
    return {
      loading: false,
      analysisResults: null,
    };
  },
  methods: {
    async handleContractAnalysis({ file, standpoint }) {
      this.loading = true;
      this.analysisResults = null;
      try {
        this.analysisResults = await analyzeContract(file, standpoint);
      } catch (error) {
        console.error("Analysis failed:", error);
        this.$message.error("分析失败：" + (error.response?.data?.message || error.message));
      } finally {
        this.loading = false;
      }
    },
  },
};
</script>

<style scoped>
.contract-review-container {
  display: grid;
  grid-template-columns: 40% 60%;
  gap: 20px;
}

.form-section,
.result-section {
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  padding: 20px;
}
</style>