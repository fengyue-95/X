import { defineConfig } from "vite";

/** 统一前端构建与测试配置，保证后续页面实现共享同一套基础设施。 */
export default defineConfig({
  test: {
    environment: "jsdom",
    globals: true,
    setupFiles: "./src/tests/setup.ts",
  },
});
