#!/usr/bin/env node
/**
 * prepare.js – monorepo post-install hook.
 *
 * Runs after `pnpm install` to verify the development environment
 * meets minimum requirements.
 */

import { execSync } from "child_process";
import { readFileSync } from "fs";
import { join, dirname } from "path";
import { fileURLToPath } from "url";

const __dirname = dirname(fileURLToPath(import.meta.url));
const ROOT = join(__dirname, "..");

const REQUIRED_NODE_MAJOR = 20;
const REQUIRED_PYTHON_MAJOR = 3;
const REQUIRED_PYTHON_MINOR = 13;

/** Run a command and return trimmed stdout, or null on error */
function run(cmd) {
  try {
    return execSync(cmd, { encoding: "utf8", stdio: ["pipe", "pipe", "pipe"] }).trim();
  } catch {
    return null;
  }
}

function checkNode() {
  const version = process.version; // e.g. "v20.11.0"
  const major = parseInt(version.slice(1).split(".")[0], 10);
  if (major < REQUIRED_NODE_MAJOR) {
    console.error(`❌  Node.js ${REQUIRED_NODE_MAJOR}+ required. Found: ${version}`);
    process.exit(1);
  }
  console.log(`✅  Node.js ${version}`);
}

function checkPython() {
  const raw = run("python3 --version");
  if (!raw) {
    console.warn("⚠️   python3 not found – backend features unavailable");
    return;
  }
  const match = raw.match(/Python (\d+)\.(\d+)/);
  if (!match) return;
  const [, major, minor] = match.map(Number);
  if (major < REQUIRED_PYTHON_MAJOR || (major === REQUIRED_PYTHON_MAJOR && minor < REQUIRED_PYTHON_MINOR)) {
    console.warn(`⚠️   Python 3.${REQUIRED_PYTHON_MINOR}+ recommended. Found: ${raw}`);
  } else {
    console.log(`✅  ${raw}`);
  }
}

function checkGit() {
  const version = run("git --version");
  if (!version) {
    console.warn("⚠️   git not found");
  } else {
    console.log(`✅  ${version}`);
  }
}

console.log("\n🔍  QuantLab – Environment Check\n");
checkNode();
checkPython();
checkGit();
console.log("\n✅  Environment ready. Run `pnpm dev` to start.\n");
