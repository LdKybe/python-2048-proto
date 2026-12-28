// site/main.js のブラウザーのテスト（npm run test:browser）。
import { defineConfig } from "@playwright/test";

export default defineConfig({
  testDir: "tests/browser",
  globalSetup: "./tests/browser/global-setup.mjs",
  fullyParallel: true,
  // 読み込みの失敗を知らせずに止まる誤りは、この上限で失敗になる。
  timeout: 15_000,
  expect: { timeout: 12_000 },
  use: {
    browserName: "chromium",
    launchOptions: { executablePath: process.env.CHROME_PATH || undefined },
  },
});
