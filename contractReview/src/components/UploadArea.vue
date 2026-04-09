<template>
  <div class="contract-form">
    <h2>合同输入</h2>
    <el-form>
      <el-form-item label="上传合同">
        <el-upload
          drag
          :auto-upload="false"
          :limit="1"
          accept=".pdf,.docx,.txt"
          :on-change="handleFileChange"
          :on-exceed="handleExceed"
        >
          <el-icon style="font-size: 48px; color: #c0c4cc"><upload-filled /></el-icon>
          <div style="margin-top: 8px">拖拽文件到此处，或 <em>点击上传</em></div>
          <template #tip>
            <div style="color: #909399; font-size: 12px; margin-top: 4px">
              支持 PDF / DOCX / TXT，文件大小不超过 10MB
            </div>
          </template>
        </el-upload>
      </el-form-item>

      <el-form-item label="我的立场">
        <el-select v-model="myPosition" style="width: 100%">
          <el-option label="甲方" value="甲方" />
          <el-option label="乙方" value="乙方" />
          <el-option label="第三方" value="第三方" />
        </el-select>
      </el-form-item>

      <el-form-item>
        <el-button type="primary" :loading="loading" :disabled="!selectedFile" @click="submitForm">
          {{ loading ? "扫描中..." : "开始扫描" }}
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script>
import { UploadFilled } from "@element-plus/icons-vue";

export default {
  name: "ContractForm",
  components: { UploadFilled },
  props: {
    loading: {
      type: Boolean,
      default: false,
    },
  },
  data() {
    return {
      selectedFile: null,
      myPosition: "甲方",
    };
  },
  methods: {
    handleFileChange(file) {
      this.selectedFile = file.raw;
    },
    handleExceed() {
      this.$message.warning("每次只能上传一个文件，请先删除已选文件");
    },
    submitForm() {
      if (!this.selectedFile) {
        this.$message.warning("请先选择合同文件");
        return;
      }
      this.$emit("submit", {
        file: this.selectedFile,
        standpoint: this.myPosition,
      });
    },
  },
};
</script>

<style scoped>
.contract-form h2 {
  margin-top: 0;
}
</style>
