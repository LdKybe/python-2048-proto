// site/main.js の変異テスト（npm run test:mutation）。
export default {
  mutate: ["site/main.js"],
  testRunner: "command",
  commandRunner: { command: "npx playwright test -x" },
  coverageAnalysis: "off",
  // どの変異のテストも同じ _site_test に組み立てるため、1つずつ動かす。
  concurrency: 1,
  timeoutMS: 90_000,
  reporters: ["clear-text", "html", "json"],
  htmlReporter: { fileName: "reports/mutation/mutation.html" },
  jsonReporter: { fileName: "reports/mutation/mutation.json" },
  ignorePatterns: [".kiro", "lean", "_site", "_site_test", "playwright-report"],
};
