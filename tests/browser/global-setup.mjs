// テストの前に、公開するものと同じサイトを _site_test に組み立てる。
import { execFileSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const ROOT = fileURLToPath(new URL("../..", import.meta.url));

export default function buildSite() {
  const pyodide = process.env.PYODIDE_DIR || "package";
  execFileSync(
    "python",
    ["scripts/build_site.py", "--pyodide", pyodide, "--out", "_site_test"],
    { cwd: ROOT, stdio: ["ignore", "ignore", "inherit"] },
  );
}
