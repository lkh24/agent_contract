# 合同风险探测

`合同风险探查器`是一个现代化的 Web 应用，旨在帮助用户快速识别合同中的潜在风险。用户可以提交合同文本，应用将通过（模拟的）后端服务进行分析，并以清晰、直观的方式展示分析结果，包括需要补充的条款和潜在的风险点。

## ✨ 功能特性

-   **合同上传与分析**: 提供一个简洁的表单，用于输入或粘贴合同文本。
-   **立场选择**: 用户可以选择自己在合同中的立场（例如“甲方”或“乙方”），以便进行更有针对性的分析。
-   **风险可视化**: 以卡片形式清晰地展示分析出的待补充条款和风险提示。
-   **条款对比**: 对于风险条款，并排展示原始条款和 AI 修改建议，方便对比。
-   **加载与空状态**: 友好的用户体验，包括加载动画和初始状态提示。
-   **响应式布局**: 基础布局，为未来适应不同屏幕尺寸打下基础。

## 🛠️ 技术栈

-   **前端框架**: [Vue.js 3](https://vuejs.org/)
-   **构建工具**: [Vite](https://vitejs.dev/)
-   **UI 组件库**: [Element Plus](https://element-plus.org/)
-   **路由**: [Vue Router](https://router.vuejs.org/)
-   **HTTP 请求**: [Axios](https://axios-http.com/)
-   **包管理器**: [npm](https://www.npmjs.com/)

## 📁 项目结构
-   **`src/`**: 存放所有源代码。
    -   `components/`: 存放原子化、可复用的 Vue 组件。
        -   `UploadArea.vue`: 提供合同文本输入、立场选择和提交功能。
        -   `ResultDisplay.vue`: 负责展示分析结果，包括加载状态、空状态和风险卡片。
    -   `pages/`: 存放构成应用不同页面的组件。
        -   `Home.vue`: 应用的单页主界面，整合了 `UploadArea` 和 `ResultDisplay` 组件，并管理它们之间的状态。
    -   `router/`: 存放 `vue-router` 的配置。
    -   `services/`: 存放与外部 API 通信的逻辑。
        -   `api.js`: **（当前为模拟）** 导出一个 `analyzeContract` 函数，模拟调用后端分析接口并返回数据。
    -   `App.vue`: 应用的根组件，定义了全局布局和路由出口 `<router-view>`。
    -   `main.js`: 应用的入口点，负责创建 Vue 实例，并挂载路由、UI库等插件。
-   **`index.html`**: 单页应用的 HTML 骨架。
-   **`vite.config.js`**: Vite 的配置文件，例如配置 `@vitejs/plugin-vue`。
-   **`package.json`**: 定义项目依赖和 `npm` 脚本。

## 如何启动

1.  安装依赖:
    ```bash
    npm install
    ```

2.  启动开发服务器:
    ```bash
    npm run dev
    ```

    应用将在 `http://127.0.0.1:5173/` 上可用。