// ゲームの読み込みと、失敗の表示（site/main.js）。組み立てたサイトを本物のブラウザーで開く。
import { test as base, expect } from "@playwright/test";

import { cutHalfway, failWith, holdBack, replaceWith, startServer } from "./server.mjs";

const WASM = "pyodide/pyodide.asm.wasm";
const LOAD_FAILED = "読み込めませんでした。ページを開き直してください。";

const test = base.extend({
  server: async ({}, use) => {
    const server = await startServer();
    await use(server);
    await server.close();
  },

  /** main.js が console に出したもの。ブラウザーが自分で出す、取得の失敗の知らせは除く。 */
  messages: async ({ page }, use) => {
    const messages = [];
    page.on("console", (message) => {
      if (!message.text().startsWith("Failed to load resource")) {
        messages.push({ type: message.type(), text: message.text() });
      }
    });
    await use(messages);
  },

  /** サイトを開く。変異テストでは、選ばれた変異をページの中で有効にする。 */
  open: async ({ page, server }, use) => {
    await page.addInitScript((activeMutant) => {
      globalThis.fetchBeforeLoading = globalThis.fetch;
      if (activeMutant !== null) {
        globalThis.__stryker__ = { activeMutant };
      }
    }, process.env.__STRYKER_ACTIVE_MUTANT__ ?? null);
    await use(() => page.goto(server.url));
    // ゲームのファイルの失敗は、Pyodide の読み込みの途中で表示に出る。fetch は、読み込みが終わると戻る。
    await expect.poll(
      () => page.evaluate(() => globalThis.fetch === globalThis.fetchBeforeLoading),
    ).toBe(true);
  },
});

test("読み込みを待ってから、ゲームが始まる", { tag: "@boundary" }, async ({
  page, server, messages, open,
}) => {
  const wasm = holdBack();
  server.answer(WASM, wasm.answer);
  const requested = page.waitForRequest((request) => request.url().endsWith(".wasm"));
  await open();
  const app = page.locator("#app");
  await requested;
  await expect(app).toHaveText("読み込み中…");

  wasm.release();
  await expect(app).toContainText("python2048");
  await expect(app.locator(".tile")).toHaveCount(2);

  // 左に寄せた後の右は、必ず盤面を変える。
  await page.keyboard.press("ArrowLeft");
  const before = await app.locator(".board").innerHTML();
  await page.keyboard.press("ArrowRight");
  expect(await app.locator(".board").innerHTML()).not.toBe(before);
  expect(messages).toEqual([]);
});

const FAILURES = [
  ["Pyodide の入口がない", "pyodide/pyodide.mjs", failWith(404), "pyodide/pyodide.mjs"],
  ["ゲームのファイルの一覧がない", "python2048/manifest.json", failWith(404),
    "python2048/manifest.json: HTTP 404"],
  ["ゲームのファイルが1つない", "python2048/rules.py", failWith(404),
    "python2048/rules.py: HTTP 404"],
  ["wasm がサーバーの失敗で届かない", WASM, failWith(500), "pyodide.asm.wasm: HTTP 500"],
  ["wasm の途中で接続が切れる", WASM, cutHalfway, "Error"],
  ["wasm の中身が wasm でない", WASM, replaceWith("not wasm"),
    "pyodide.asm.wasm: このブラウザーでは動かせません"],
];

for (const [name, path, answer, reason] of FAILURES) {
  test(`失敗を知らせる: ${name}`, { tag: "@boundary" }, async ({ page, server, messages, open }) => {
    server.answer(path, answer);
    await open();
    await expect(page.locator("#app")).toHaveText(LOAD_FAILED);
    const errors = messages.filter(({ type }) => type === "error").map(({ text }) => text);
    expect(errors).toContainEqual(expect.stringContaining(reason));
  });
}
