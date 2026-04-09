<template>
  <div id="app">
    <header class="app-header">
      <h1>合同风险探测</h1>
      <!-- <div class="header-actions">
        <el-button>提交报告</el-button>
        <el-button>生成法务邮件</el-button>
        <el-button type="primary">生成定稿</el-button>
      </div> -->
    </header>
    <main>
      <router-view />
    </main>
  </div>
</template>

<script>
export default {
  name: "App",
};
</script>

<style>
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, "Noto Sans", sans-serif, "Apple Color Emoji", "Segoe UI Emoji", "Segoe UI Symbol", "Noto Color Emoji";
}

.app-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 20px;
  border-bottom: 1px solid #dcdfe6;
}

.app-header h1 {
  font-size: 20px;
  margin: 0;
}

main {
  padding: 20px;
}
</style>