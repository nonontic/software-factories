// Bundles md-viewer.ts and vendors the CSS it needs into docs/assets/.
import { build } from "esbuild";
import { cpSync, mkdirSync, rmSync } from "node:fs";

const out = "../docs/assets";
rmSync(`${out}/js/chunks`, { recursive: true, force: true }); // keep hand-written js/site.js
mkdirSync(`${out}/js`, { recursive: true });
mkdirSync(`${out}/css`, { recursive: true });
await build({
  entryPoints: ["md-viewer.ts"],
  bundle: true, format: "esm", splitting: true, minify: true, target: "es2022",
  outdir: `${out}/js`, entryNames: "md-viewer", chunkNames: "chunks/[name]-[hash]",
});
cpSync("node_modules/katex/dist/katex.min.css", `${out}/css/katex.min.css`);
cpSync("node_modules/katex/dist/fonts", `${out}/css/fonts`, { recursive: true });
cpSync("node_modules/highlight.js/styles/github.min.css", `${out}/css/hljs.css`);
cpSync("node_modules/github-markdown-css/github-markdown-light.css", `${out}/css/github-markdown-light.css`);
