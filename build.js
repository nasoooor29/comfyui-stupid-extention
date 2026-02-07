import * as esbuild from "esbuild";
import { readdir } from "fs/promises";
import { join } from "path";

// Find all entry points in src directory
async function findEntryPoints(dir, base = "") {
  const entries = [];
  const items = await readdir(dir, { withFileTypes: true });

  for (const item of items) {
    const path = join(dir, item.name);
    const relativePath = join(base, item.name);

    if (item.isDirectory() && item.name !== "__pycache__") {
      entries.push(...(await findEntryPoints(path, relativePath)));
    } else if (item.isFile() && /\.(ts|tsx)$/.test(item.name)) {
      entries.push(relativePath);
    }
  }

  return entries;
}

const entryPoints = await findEntryPoints("./src");

// Check if watch mode is enabled
const isWatch = process.argv.includes("--watch");

const buildOptions = {
  entryPoints: entryPoints.map((e) => `./src/${e}`),
  bundle: true,
  format: "esm",
  target: "es2020",
  outdir: "./web",
  outbase: "./src",
  splitting: true, // Enable code splitting to share React across chunks
  external: ["../../scripts/app.js", "@comfyorg/comfyui-frontend-types"],
  jsx: "automatic",
  jsxImportSource: "react",
  loader: {
    ".tsx": "tsx",
    ".ts": "ts",
  },
  sourcemap: true,
  minify: false,
  logLevel: "info",
};

if (isWatch) {
  const ctx = await esbuild.context(buildOptions);
  await ctx.watch();
  console.log("👀 Watching for changes...");
} else {
  await esbuild.build(buildOptions);
  console.log("✅ Build complete!");
}
