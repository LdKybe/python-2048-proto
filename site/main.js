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

async function fetchWasm(fetchOriginal, resource, options) {
  const response = await fetchOriginal(resource, options);
  if (!response.ok) {
    throw new Error(`${resource}: HTTP ${response.status}`);
  }
  const bytes = await response.arrayBuffer();
  if (!WebAssembly.validate(bytes)) {
    throw new Error(`${resource}: このブラウザーでは動かせません`);
  }
  return new Response(bytes, { headers: { "Content-Type": "application/wasm" } });
}

// Pyodide は pyodide.asm.wasm の読み込みに失敗しても知らせず、loadPyodide が終わらなくなる。
// その間だけ fetch を包み、このファイルを最後まで受け取れないか、動かせなければ、失敗として終わらせる。
async function loadPyodideOrFail(loadPyodide) {
  const originalFetch = globalThis.fetch;
  try {
    return await new Promise((resolve, reject) => {
      globalThis.fetch = (resource, options) => {
        if (!String(resource).endsWith(".wasm")) {
          return originalFetch(resource, options);
        }
        const response = fetchWasm(originalFetch, resource, options);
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
