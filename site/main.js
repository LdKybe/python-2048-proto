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

async function start() {
  const { loadPyodide } = await import("./pyodide/pyodide.mjs");
  const manifest = await (await fetchFile("python2048/manifest.json")).json();
  const [pyodide, ...sources] = await Promise.all([
    loadPyodide({ indexURL: "./pyodide/" }),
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
