// Pyodide を読み込み、ゲームの Python のファイルを置いて、ゲームを始める。
// ルールも画面の内容も Python（python2048/）にあり、ここでは扱わない。

const GAME_DIR = "/home/pyodide/python2048";

async function fetchFile(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`${path}: HTTP ${response.status}`);
  }
  return response;
}

async function fetchWhole(fetchOriginal, resource, options) {
  const response = await fetchOriginal(resource, options);
  if (!response.ok) {
    throw new Error(`${resource}: HTTP ${response.status}`);
  }
  return new Response(await response.arrayBuffer(), { headers: response.headers });
}

// Pyodide は pyodide.asm.wasm の取得に失敗しても知らせず、loadPyodide が終わらなくなる。
// 読み込みの間だけ fetch を包み、このファイルを最後まで受け取れなければ、失敗として終わらせる。
async function loadPyodideOrFail(loadPyodide) {
  const originalFetch = globalThis.fetch;
  try {
    return await new Promise((resolve, reject) => {
      globalThis.fetch = (resource, options) => {
        if (!String(resource).endsWith(".wasm")) {
          return originalFetch(resource, options);
        }
        const response = fetchWhole(originalFetch, resource, options);
        response.catch(reject);
        return response;
      };
      loadPyodide({ indexURL: "./pyodide/" }).then(resolve, reject);
    });
  } finally {
    globalThis.fetch = originalFetch;
  }
}

async function start() {
  const { loadPyodide } = await import("./pyodide/pyodide.mjs");
  const manifest = await (await fetchFile("python2048/manifest.json")).json();
  const [pyodide, ...sources] = await Promise.all([
    loadPyodideOrFail(loadPyodide),
    ...manifest.files.map(async (name) => (await fetchFile(`python2048/${name}`)).text()),
  ]);
  pyodide.FS.mkdirTree(GAME_DIR);
  manifest.files.forEach((name, i) => pyodide.FS.writeFile(`${GAME_DIR}/${name}`, sources[i]));
  pyodide.pyimport("python2048.web").main();
}

try {
  await start();
} catch (error) {
  console.error(error);
  document.getElementById("app").innerHTML =
    '<p class="message">読み込めませんでした。ページを開き直してください。</p>';
}
