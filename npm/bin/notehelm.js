#!/usr/bin/env node
"use strict";

const { spawnSync } = require("node:child_process");
const path = require("node:path");
const fs = require("node:fs");

const args = process.argv.slice(2);
const pkgVersion = require("../package.json").version;

function tryRun(cmd, cmdArgs, extraEnv) {
  const res = spawnSync(cmd, cmdArgs, {
    stdio: "inherit",
    env: extraEnv ? { ...process.env, ...extraEnv } : process.env,
  });
  if (res.error && res.error.code === "ENOENT") {
    return null;
  }
  return res.status === null ? 1 : res.status;
}

// 1. Prefer a local checkout when invoked from inside the repository.
const localSrc = path.resolve(__dirname, "..", "..", "src");
if (fs.existsSync(path.join(localSrc, "notehelm", "__init__.py"))) {
  for (const py of ["python3", "python"]) {
    const code = tryRun(py, ["-m", "notehelm", ...args], {
      PYTHONPATH: process.env.PYTHONPATH
        ? `${localSrc}${path.delimiter}${process.env.PYTHONPATH}`
        : localSrc,
    });
    if (code !== null) process.exit(code);
  }
}

// 2. Try an installed notehelm binary directly on PATH (avoiding self-recursion).
// 3. Fall back to uvx (zero-install Python runner) or python3 -m notehelm.
const uvxCode = tryRun("uvx", [`notehelm==${pkgVersion}`, ...args]);
if (uvxCode !== null) process.exit(uvxCode);

for (const py of ["python3", "python"]) {
  const code = tryRun(py, ["-m", "notehelm", ...args]);
  if (code !== null) process.exit(code);
}

process.stderr.write(
  "notehelm requires Python 3.10+ or uv (https://docs.astral.sh/uv/).\n" +
    "Install with: uvx notehelm  or  pipx install notehelm\n"
);
process.exit(1);
