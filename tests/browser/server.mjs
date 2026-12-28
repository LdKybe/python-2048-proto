// _site_test を配る HTTP サーバー。テストごとに1つ作り、パスごとに応答を切り替える。
import { readFile } from "node:fs/promises";
import { createServer } from "node:http";
import { extname, join } from "node:path";
import { fileURLToPath } from "node:url";

const SITE = fileURLToPath(new URL("../../_site_test", import.meta.url));
const TYPES = {
  ".html": "text/html; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".json": "application/json",
  ".wasm": "application/wasm",
};

export async function startServer() {
  const answers = new Map();

  const server = createServer(async (request, response) => {
    const path = new URL(request.url, "http://localhost").pathname.slice(1) || "index.html";
    let body;
    try {
      body = await readFile(join(SITE, path));
    } catch {
      sendStatus(response, 404);
      return;
    }
    response.setHeader("Content-Type", TYPES[extname(path)] ?? "application/octet-stream");
    const answer = answers.get(path) ?? send;
    await answer(response, body);
  });
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));

  return {
    url: `http://127.0.0.1:${server.address().port}/`,
    /** path への応答を、answer(response, 本来の中身) に任せる。 */
    answer: (path, answer) => answers.set(path, answer),
    close: () => {
      server.closeAllConnections();
      return new Promise((resolve) => server.close(resolve));
    },
  };
}

function send(response, body) {
  response.end(body);
}

function sendStatus(response, status) {
  response.writeHead(status).end();
}

/** HTTP の失敗を返す。 */
export const failWith = (status) => (response) => sendStatus(response, status);

/** 長さを知らせてから、中身の途中で接続を切る。 */
export function cutHalfway(response, body) {
  response.setHeader("Content-Length", body.length);
  response.write(body.subarray(0, body.length / 2), () => response.destroy());
}

/** 別の中身を返す。 */
export const replaceWith = (body) => (response) => send(response, body);

/** release を呼ぶまで、応答を止める。 */
export function holdBack() {
  const { promise, resolve } = Promise.withResolvers();
  return {
    release: resolve,
    answer: async (response, body) => {
      await promise;
      send(response, body);
    },
  };
}
