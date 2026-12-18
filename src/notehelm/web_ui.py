"""Single-file HTML/CSS/JS shell for `notehelm serve` (zero external dependencies)."""

from __future__ import annotations

import json
from typing import Any


def _safe_json_for_script(data: Any) -> str:
    return json.dumps(data, ensure_ascii=False).replace("</", "<\\/")


_HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="color-scheme" content="light dark" id="meta-color-scheme">
  <title>NoteHelm</title>
  <script>
    (function () {
      try {
        var meta = document.getElementById("meta-color-scheme");
        var stored = localStorage.getItem("notehelm-theme");
        var q = new URLSearchParams(location.search).get("theme");
        var t = (q === "light" || q === "dark") ? q : stored;
        if (t === "light" || t === "dark") {
          meta.content = t;
          document.documentElement.dataset.theme = t;
        }
      } catch (e) {}
    })();
  </script>
  <style>
    :root {
      color-scheme: light dark;
      --bg: #f6f5f1;
      --sidebar-bg: #efeee9;
      --surface: #ffffff;
      --surface-2: #f1f0eb;
      --surface-3: #e6e5de;
      --line: rgba(24, 25, 28, 0.08);
      --line-strong: rgba(24, 25, 28, 0.15);
      --ink: #17181a;
      --ink-2: #4e5056;
      --ink-3: #76777e;
      --accent: #1e56c5;
      --accent-soft: rgba(30, 86, 197, 0.09);
      --ok: #0f8a74;
      --ok-soft: rgba(15, 138, 116, 0.1);
      --warn: #b86208;
      --warn-soft: rgba(184, 98, 8, 0.11);
      --err: #c0392b;
      --err-soft: rgba(192, 57, 43, 0.1);
      --primary-bg: #17181a;
      --primary-ink: #ffffff;
      --graph-bg: #faf9f5;
      --graph-panel: rgba(255, 255, 255, 0.92);
      --edge: rgba(24, 25, 28, 0.19);
      --ring: rgba(24, 25, 28, 0.11);
      --ring-text: rgba(24, 25, 28, 0.36);
      --grid-dot: rgba(24, 25, 28, 0.085);
      --c-projects: #1e56c5;
      --c-decisions: #0f8a74;
      --c-runbooks: #c46a06;
      --c-learning: #267894;
      --c-sources: #5b7528;
      --c-inbox: #7b7a72;
      --c-root: #23252a;
      --c-agents: #64748b;
      --c-archive: #a3a29a;
      --c-other: #6d6e74;
      --c-missing: #c0392b;
      --shadow-sm: 0 1px 2px rgba(18, 19, 22, 0.04);
      --shadow-md: 0 8px 24px rgba(18, 19, 22, 0.07);
      --shadow-lg: 0 24px 64px rgba(18, 19, 22, 0.18);
      --top-hi: none;
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --r-xs: 4px;
      --r-sm: 8px;
      --r-md: 12px;
      --r-lg: 16px;
      --ease: cubic-bezier(0.22, 1, 0.36, 1);
    }

    :root:has(> head > meta[name="color-scheme"][content="light"]) {
      color-scheme: light;
    }

    :root:has(> head > meta[name="color-scheme"][content="dark"]),
    :root[data-theme="dark"] {
      color-scheme: dark;
      --bg: #131417;
      --sidebar-bg: #0e0f12;
      --surface: #191b1f;
      --surface-2: #21242a;
      --surface-3: #2b2f37;
      --line: rgba(238, 240, 245, 0.08);
      --line-strong: rgba(238, 240, 245, 0.15);
      --ink: #eceef2;
      --ink-2: #a5aab4;
      --ink-3: #7c828f;
      --accent: #74a2ff;
      --accent-soft: rgba(116, 162, 255, 0.13);
      --ok: #38c6a7;
      --ok-soft: rgba(56, 198, 167, 0.13);
      --warn: #f0a43b;
      --warn-soft: rgba(240, 164, 59, 0.14);
      --err: #f26b5b;
      --err-soft: rgba(242, 107, 91, 0.14);
      --primary-bg: #eceef2;
      --primary-ink: #111215;
      --graph-bg: #101215;
      --graph-panel: rgba(25, 27, 31, 0.92);
      --edge: rgba(238, 240, 245, 0.2);
      --ring: rgba(238, 240, 245, 0.09);
      --ring-text: rgba(238, 240, 245, 0.34);
      --grid-dot: rgba(238, 240, 245, 0.065);
      --c-projects: #74a2ff;
      --c-decisions: #38c6a7;
      --c-runbooks: #f0a43b;
      --c-learning: #5ab6d4;
      --c-sources: #a3be5a;
      --c-inbox: #9e9d95;
      --c-root: #eceef2;
      --c-agents: #8b9bb4;
      --c-archive: #626670;
      --c-other: #8e939e;
      --c-missing: #f26b5b;
      --shadow-sm: none;
      --shadow-md: 0 10px 28px rgba(0, 0, 0, 0.38);
      --shadow-lg: 0 28px 72px rgba(0, 0, 0, 0.6);
      --top-hi: inset 0 1px 0 rgba(255, 255, 255, 0.05);
    }

    @media (prefers-color-scheme: dark) {
      :root:not([data-theme="light"]):not(:has(> head > meta[name="color-scheme"][content="light"])) {
        color-scheme: dark;
        --bg: #131417;
        --sidebar-bg: #0e0f12;
        --surface: #191b1f;
        --surface-2: #21242a;
        --surface-3: #2b2f37;
        --line: rgba(238, 240, 245, 0.08);
        --line-strong: rgba(238, 240, 245, 0.15);
        --ink: #eceef2;
        --ink-2: #a5aab4;
        --ink-3: #7c828f;
        --accent: #74a2ff;
        --accent-soft: rgba(116, 162, 255, 0.13);
        --ok: #38c6a7;
        --ok-soft: rgba(56, 198, 167, 0.13);
        --warn: #f0a43b;
        --warn-soft: rgba(240, 164, 59, 0.14);
        --err: #f26b5b;
        --err-soft: rgba(242, 107, 91, 0.14);
        --primary-bg: #eceef2;
        --primary-ink: #111215;
        --graph-bg: #101215;
        --graph-panel: rgba(25, 27, 31, 0.92);
        --edge: rgba(238, 240, 245, 0.2);
        --ring: rgba(238, 240, 245, 0.09);
        --ring-text: rgba(238, 240, 245, 0.34);
        --grid-dot: rgba(238, 240, 245, 0.065);
        --c-projects: #74a2ff;
        --c-decisions: #38c6a7;
        --c-runbooks: #f0a43b;
        --c-learning: #5ab6d4;
        --c-sources: #a3be5a;
        --c-inbox: #9e9d95;
        --c-root: #eceef2;
        --c-agents: #8b9bb4;
        --c-archive: #626670;
        --c-other: #8e939e;
        --c-missing: #f26b5b;
        --shadow-sm: none;
        --shadow-md: 0 10px 28px rgba(0, 0, 0, 0.38);
        --shadow-lg: 0 28px 72px rgba(0, 0, 0, 0.6);
        --top-hi: inset 0 1px 0 rgba(255, 255, 255, 0.05);
      }
    }

    *, *::before, *::after { box-sizing: border-box; }

    html, body {
      margin: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 14px;
      line-height: 1.5;
      -webkit-font-smoothing: antialiased;
    }

    button, input { font: inherit; color: inherit; }
    [hidden] { display: none !important; }

    .visually-hidden:where(:not(:focus-within, :active)) {
      position: absolute !important;
      clip-path: inset(50%) !important;
      overflow: hidden !important;
      width: 1px !important;
      height: 1px !important;
      margin: -1px !important;
      padding: 0 !important;
      border: 0 !important;
      white-space: nowrap !important;
    }

    .skip-link:focus {
      position: fixed;
      top: 12px;
      left: 12px;
      z-index: 200;
      padding: 8px 12px;
      background: var(--primary-bg);
      color: var(--primary-ink);
      border-radius: var(--r-sm);
      text-decoration: none;
    }

    :where(a, button, input, [tabindex]):focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    .mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
    .muted { color: var(--ink-3); }

    /* Folder color tokens */
    .g-node, .fdot, .comp-seg { --node-c: var(--c-other); }
    .f-projects { --node-c: var(--c-projects); }
    .f-decisions { --node-c: var(--c-decisions); }
    .f-runbooks { --node-c: var(--c-runbooks); }
    .f-learning { --node-c: var(--c-learning); }
    .f-sources { --node-c: var(--c-sources); }
    .f-inbox { --node-c: var(--c-inbox); }
    .f-root { --node-c: var(--c-root); }
    .f-agents { --node-c: var(--c-agents); }
    .f-archive { --node-c: var(--c-archive); }
    .f-missing { --node-c: var(--c-missing); }

    .fdot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: var(--node-c);
      flex: none;
      display: inline-block;
    }

    .fdot.f-missing {
      background: transparent;
      border: 1.5px dashed var(--node-c);
    }

    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      flex: none;
      display: inline-block;
      background: var(--ink-3);
    }

    .dot.ok { background: var(--ok); }
    .dot.warn { background: var(--warn); }
    .dot.err { background: var(--err); }
    .dot.accent { background: var(--accent); }

    /* App shell */
    .app {
      min-height: 100vh;
      display: grid;
      grid-template-columns: 248px minmax(0, 1fr);
    }

    .sidebar {
      position: sticky;
      top: 0;
      height: 100vh;
      padding: 20px 12px 16px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      background: var(--sidebar-bg);
      border-right: 1px solid var(--line);
      overflow-y: auto;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 0 8px;
    }

    .brand-mark {
      width: 36px;
      height: 36px;
      flex: none;
    }

    .brand-text { min-width: 0; }

    .brand-name {
      font-size: 16px;
      font-weight: 600;
      line-height: 1.2;
      letter-spacing: -0.01em;
    }

    .brand-vault {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .quick-jump-btn {
      width: 100%;
      min-height: 36px;
      padding: 6px 10px;
      display: flex;
      align-items: center;
      gap: 8px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink-2);
      font-size: 13px;
      cursor: pointer;
      box-shadow: var(--shadow-sm), var(--top-hi);
      transition: border-color 140ms var(--ease), color 140ms var(--ease);
    }

    .quick-jump-btn:hover {
      border-color: var(--accent);
      color: var(--ink);
    }

    .quick-jump-btn svg {
      width: 15px;
      height: 15px;
      color: var(--ink-3);
      flex: none;
    }

    .quick-jump-btn .kbd-inline {
      margin-left: auto;
    }

    .kbd-inline {
      min-width: 22px;
      height: 20px;
      padding: 0 6px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-xs);
      background: var(--surface-2);
      color: var(--ink-3);
      font-family: var(--font-mono);
      font-size: 11px;
      line-height: 1;
    }

    .nav-group {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .nav-section-label {
      margin: 12px 0 4px;
      padding: 0 8px;
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-3);
    }

    .nav-list {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .nav-btn {
      width: 100%;
      min-height: 36px;
      padding: 6px 10px;
      display: flex;
      align-items: center;
      gap: 10px;
      border: 0;
      border-radius: var(--r-sm);
      background: transparent;
      color: var(--ink-2);
      font-size: 14px;
      font-weight: 500;
      text-align: left;
      cursor: pointer;
      transition: background-color 140ms var(--ease), color 140ms var(--ease);
    }

    .nav-btn:hover { background: var(--surface-2); color: var(--ink); }

    .nav-btn[aria-current="page"] {
      background: var(--surface);
      color: var(--ink);
      box-shadow: inset 0 0 0 1px var(--line-strong), var(--shadow-sm), var(--top-hi);
    }

    .nav-icon {
      width: 16px;
      height: 16px;
      flex: none;
      color: var(--ink-3);
    }

    .nav-btn[aria-current="page"] .nav-icon { color: var(--accent); }

    .nav-count {
      margin-left: auto;
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
    }

    .nav-count.err { color: var(--err); font-weight: 600; }

    .sidebar-foot {
      margin-top: auto;
      padding: 12px 10px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-md);
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 12px;
      color: var(--ink-3);
      box-shadow: var(--shadow-sm);
    }

    .foot-top {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .foot-row {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      font-weight: 500;
      color: var(--ink);
      min-width: 0;
    }

    .foot-git {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .theme-btn {
      min-height: 28px;
      padding: 4px 8px;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-xs);
      background: var(--surface-2);
      color: var(--ink-2);
      font-size: 12px;
      cursor: pointer;
      flex: none;
      transition: background-color 140ms var(--ease), color 140ms var(--ease);
    }

    .theme-btn:hover { background: var(--surface-3); color: var(--ink); }
    .theme-btn svg { width: 13px; height: 13px; }

    /* Main workspace */
    .main {
      width: 100%;
      max-width: 1400px;
      padding: 28px 32px 56px;
    }

    .main:focus { outline: none; }

    .topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 24px;
    }

    .page-title {
      margin: 0;
      font-size: 24px;
      font-weight: 600;
      letter-spacing: -0.02em;
      line-height: 1.2;
    }

    .page-sub {
      margin: 4px 0 0;
      color: var(--ink-2);
      font-size: 14px;
    }

    .controls {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .search-box {
      position: relative;
      display: flex;
      align-items: center;
    }

    .search-input {
      width: 248px;
      min-height: 36px;
      padding: 6px 36px 6px 32px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink);
      box-shadow: var(--shadow-sm);
      transition: border-color 140ms var(--ease);
    }

    .search-input::placeholder { color: var(--ink-3); }
    .search-input:focus { border-color: var(--accent); }

    .search-icon {
      position: absolute;
      left: 10px;
      width: 15px;
      height: 15px;
      color: var(--ink-3);
      pointer-events: none;
    }

    .kbd {
      position: absolute;
      right: 8px;
      min-width: 20px;
      height: 20px;
      padding: 0 6px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-xs);
      background: var(--surface-2);
      color: var(--ink-3);
      font-family: var(--font-mono);
      font-size: 11px;
      pointer-events: none;
      transition: opacity 120ms var(--ease);
    }

    .search-input:focus ~ .kbd { opacity: 0; }

    .btn {
      min-height: 36px;
      padding: 6px 12px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 6px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      box-shadow: var(--shadow-sm), var(--top-hi);
      transition: background-color 140ms var(--ease), border-color 140ms var(--ease), opacity 140ms var(--ease);
      white-space: nowrap;
    }

    .btn:hover { background: var(--surface-2); }
    .btn:disabled { opacity: 0.6; cursor: progress; }
    .btn.sm { min-height: 28px; padding: 4px 10px; font-size: 12px; }

    .btn.primary {
      background: var(--primary-bg);
      border-color: var(--primary-bg);
      color: var(--primary-ink);
    }

    .btn.primary:hover { opacity: 0.9; background: var(--primary-bg); }

    .btn.subtle {
      background: var(--surface-2);
      border-color: var(--line);
      color: var(--ink-2);
      box-shadow: none;
    }

    .btn.subtle:hover { background: var(--surface-3); color: var(--ink); }

    .link-btn {
      min-height: 28px;
      padding: 4px 8px;
      border: 0;
      border-radius: var(--r-xs);
      background: transparent;
      color: var(--ink-2);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 140ms var(--ease), color 140ms var(--ease);
    }

    .link-btn:hover { background: var(--surface-2); color: var(--accent); }

    .row-link {
      padding: 0;
      border: 0;
      background: none;
      color: var(--ink);
      font-weight: 500;
      text-align: left;
      cursor: pointer;
    }

    .row-link:hover { color: var(--accent); text-decoration: underline; text-underline-offset: 3px; }

    .view[hidden] { display: none; }

    /* Cards */
    .card {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      box-shadow: var(--shadow-sm);
      min-width: 0;
    }

    .card-head {
      min-height: 52px;
      padding: 12px 16px 12px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      border-bottom: 1px solid var(--line);
    }

    .card-title {
      margin: 0;
      font-size: 14px;
      font-weight: 600;
    }

    .card-meta {
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
    }

    .empty {
      padding: 32px 20px;
      text-align: center;
      color: var(--ink-3);
    }

    /* Overview top asymmetric command strip */
    .command-strip {
      display: grid;
      grid-template-columns: minmax(0, 1.35fr) minmax(0, 1fr);
      gap: 16px;
      margin-bottom: 16px;
    }

    .helm-hero {
      padding: 20px 24px;
      display: flex;
      align-items: center;
      gap: 20px;
    }

    .helm-gauge {
      width: 72px;
      height: 72px;
      flex: none;
    }

    .helm-hero-body {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .helm-hero-top {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      justify-content: space-between;
      gap: 8px 16px;
    }

    .helm-kicker {
      margin: 0;
      font-size: 13px;
      color: var(--ink-2);
    }

    .helm-figure {
      margin: 2px 0 0;
      font-size: 30px;
      font-weight: 600;
      letter-spacing: -0.025em;
      font-variant-numeric: tabular-nums;
      line-height: 1.05;
    }

    .helm-figure .of {
      color: var(--ink-3);
      font-weight: 400;
      font-size: 22px;
    }

    .helm-kpis {
      display: flex;
      flex-wrap: wrap;
      gap: 16px 24px;
      padding-top: 10px;
      border-top: 1px solid var(--line);
    }

    .kpi-item {
      display: flex;
      align-items: baseline;
      gap: 6px;
      font-size: 13px;
      color: var(--ink-2);
    }

    .kpi-num {
      font-family: var(--font-mono);
      font-size: 14px;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      color: var(--ink);
    }

    .comp-card {
      padding: 20px 24px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      gap: 12px;
    }

    .comp-top {
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      gap: 12px;
    }

    .comp-bar {
      height: 10px;
      border-radius: 5px;
      background: var(--surface-2);
      display: flex;
      gap: 2px;
      overflow: hidden;
    }

    .comp-seg {
      height: 100%;
      background: var(--node-c);
      min-width: 6px;
      border: 0;
      padding: 0;
      cursor: pointer;
      transition: opacity 140ms var(--ease);
    }

    .comp-seg:hover { opacity: 0.8; }

    .comp-legend {
      display: flex;
      flex-wrap: wrap;
      gap: 6px 14px;
    }

    .comp-item {
      padding: 2px 0;
      border: 0;
      background: none;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      color: var(--ink-2);
      cursor: pointer;
    }

    .comp-item:hover { color: var(--ink); }

    .comp-item .num {
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
    }

    /* Overview main grid */
    .ov-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.52fr) minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }

    .ov-col { display: flex; flex-direction: column; gap: 16px; min-width: 0; }
    .ov-split { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 16px; }

    .proj-list, .mini-list, .note-list, .check-list, .hub-list {
      list-style: none;
      margin: 0;
      padding: 0;
    }

    .proj-row {
      padding: 16px 20px;
      display: grid;
      grid-template-columns: 44px minmax(0, 1fr) auto;
      gap: 12px 16px;
      align-items: start;
      border-bottom: 1px solid var(--line);
      transition: background-color 140ms var(--ease);
    }

    .proj-row:last-child { border-bottom: 0; }
    .proj-row:hover { background: rgba(128, 128, 128, 0.03); }

    .proj-ring {
      width: 44px;
      height: 44px;
      display: block;
    }

    .proj-ring-track {
      fill: none;
      stroke: var(--surface-3);
      stroke-width: 3.5;
    }

    .proj-ring-arc {
      fill: none;
      stroke: var(--accent);
      stroke-width: 3.5;
      stroke-linecap: round;
    }

    .proj-ring-arc.done { stroke: var(--ok); }

    .proj-ring-txt {
      fill: var(--ink);
      font-family: var(--font-mono);
      font-size: 10.5px;
      font-weight: 600;
      text-anchor: middle;
      dominant-baseline: central;
    }

    .proj-main {
      min-width: 0;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .proj-head {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 6px 10px;
    }

    .proj-head .row-link {
      font-size: 15px;
      font-weight: 600;
    }

    .status {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--ink-3);
      font-size: 12px;
      white-space: nowrap;
    }

    .status .dot { width: 6px; height: 6px; }

    .proj-obj {
      margin: 0;
      color: var(--ink-2);
      font-size: 13px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .proj-next {
      margin: 2px 0 0;
      color: var(--ink-2);
      font-size: 13px;
      overflow-wrap: anywhere;
    }

    .proj-next-label {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--ink-3);
      margin-right: 6px;
    }

    .proj-pills {
      display: flex;
      flex-wrap: wrap;
      gap: 10px;
      margin-top: 2px;
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--ink-3);
    }

    .proj-side {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      gap: 8px;
    }

    .proj-frac {
      font-family: var(--font-mono);
      font-size: 12.5px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-2);
    }

    .bar {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .bar-track {
      flex: 1;
      height: 6px;
      border-radius: 3px;
      background: var(--surface-3);
      overflow: hidden;
    }

    .bar-fill {
      height: 100%;
      border-radius: 3px;
      background: var(--accent);
    }

    .bar-fill.done { background: var(--ok); }

    .bar-num {
      min-width: 44px;
      text-align: right;
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-2);
    }

    .mini-row {
      padding: 12px 20px;
      display: flex;
      align-items: center;
      gap: 12px;
      border-bottom: 1px solid var(--line);
      min-width: 0;
    }

    .mini-row:last-child { border-bottom: 0; }
    .mini-main { min-width: 0; flex: 1; display: flex; flex-direction: column; gap: 2px; }

    .mini-main .row-link {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .mini-meta {
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
      white-space: nowrap;
    }

    /* Overview constellation preview */
    .map-card { overflow: hidden; }

    .map-btn {
      position: relative;
      display: block;
      width: 100%;
      padding: 0;
      border: 0;
      background: var(--graph-bg);
      cursor: pointer;
    }

    .map-btn svg {
      display: block;
      width: 100%;
      height: 268px;
    }

    .map-meta {
      margin: 0;
      padding: 12px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      border-top: 1px solid var(--line);
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
    }

    .mm-edge { stroke: var(--edge); stroke-width: 1.15; fill: none; vector-effect: non-scaling-stroke; }
    .mm-edge.broken { stroke: var(--c-missing); stroke-dasharray: 3 3; opacity: 0.7; }
    .mm-dot { fill: var(--node-c); stroke: var(--graph-bg); stroke-width: 1.8; vector-effect: non-scaling-stroke; }
    .mm-halo { fill: none; stroke: var(--node-c); stroke-width: 1.4; opacity: 0.45; vector-effect: non-scaling-stroke; }
    .mm-dot.f-missing { fill: var(--graph-bg); stroke: var(--c-missing); stroke-dasharray: 2 2; }
    .mm-ring { fill: none; stroke: var(--ring); stroke-width: 1; stroke-dasharray: 2 6; vector-effect: non-scaling-stroke; }

    .mm-label {
      fill: var(--ink);
      font-family: var(--font-sans);
      font-weight: 500;
      text-anchor: middle;
      paint-order: stroke;
      stroke: var(--graph-bg);
      stroke-linejoin: round;
    }

    .check-row {
      padding: 10px 20px;
      display: flex;
      align-items: center;
      gap: 12px;
      border-bottom: 1px solid var(--line);
    }

    .check-row:last-child { border-bottom: 0; }
    .check-label { flex: 1; min-width: 0; }

    .check-val {
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
      text-align: right;
      overflow-wrap: anywhere;
    }

    .check-val.ok { color: var(--ok); }
    .check-val.warn { color: var(--warn); }
    .check-val.err { color: var(--err); }

    /* Responsive tables (Modern Web Guidance container-adaptive pattern) */
    .table-wrap {
      overflow-x: auto;
      max-inline-size: 100%;
      container-type: inline-size;
    }

    table {
      width: 100%;
      border-collapse: separate;
      border-spacing: 0;
      text-align: left;
    }

    thead {
      position: sticky;
      inset-block-start: 0;
      z-index: 1;
    }

    th {
      padding: 10px 20px;
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-3);
      background: var(--surface-2);
      border-bottom: 1px solid var(--line);
      white-space: nowrap;
    }

    td, tbody th {
      padding: 14px 20px;
      border-bottom: 1px solid var(--line);
      vertical-align: middle;
      background: var(--surface);
      font-weight: 400;
    }

    tbody tr:last-child td, tbody tr:last-child th { border-bottom: 0; }
    tbody tr:hover td, tbody tr:hover th { background: var(--surface-2); }
    td.num { font-family: var(--font-mono); font-size: 12px; font-variant-numeric: tabular-nums; color: var(--ink-2); }
    td.next { color: var(--ink-2); max-width: 420px; }

    .name-cell { display: flex; align-items: center; gap: 10px; }

    @container (width < 580px) {
      .resp-table, .resp-table thead, .resp-table tbody, .resp-table tr, .resp-table th, .resp-table td {
        display: block;
      }
      .resp-table thead { display: none; }
      .resp-table tbody tr {
        padding: 12px 16px;
        border-bottom: 1px solid var(--line);
      }
      .resp-table tbody th, .resp-table tbody td {
        padding: 4px 0;
        border: 0;
        background: transparent;
      }
      .resp-table tbody td[data-label]::before {
        content: attr(data-label) ": ";
        font-size: 12px;
        color: var(--ink-3);
      }
    }

    /* Filter chips */
    .filter-row {
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      margin-bottom: 16px;
    }

    .chip {
      min-height: 30px;
      padding: 4px 10px;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink-2);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 140ms var(--ease), color 140ms var(--ease), opacity 140ms var(--ease);
    }

    .chip:hover { color: var(--ink); background: var(--surface-2); }

    .chip[aria-pressed="true"].solid {
      background: var(--primary-bg);
      border-color: var(--primary-bg);
      color: var(--primary-ink);
    }

    .chip-count {
      font-family: var(--font-mono);
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
    }

    .chip[aria-pressed="true"].solid .chip-count { color: inherit; opacity: 0.72; }

    /* Decisions timeline */
    .timeline {
      list-style: none;
      margin: 0;
      padding: 8px 0;
    }

    .tl-item {
      position: relative;
      padding: 16px 20px 16px 0;
      display: grid;
      grid-template-columns: 124px 28px minmax(0, 1fr);
      gap: 0 4px;
    }

    .tl-date {
      padding: 2px 0 0 20px;
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
      white-space: nowrap;
    }

    .tl-rail { position: relative; }

    .tl-rail::before {
      content: "";
      position: absolute;
      left: 13px;
      top: -16px;
      bottom: -16px;
      width: 1px;
      background: var(--line-strong);
    }

    .tl-item:first-child .tl-rail::before { top: 8px; }
    .tl-item:last-child .tl-rail::before { bottom: calc(100% - 12px); }

    .tl-dot {
      position: absolute;
      left: 8px;
      top: 4px;
      width: 11px;
      height: 11px;
      border-radius: 50%;
      background: var(--surface);
      border: 2.5px solid var(--ok);
    }

    .tl-dot.proposed { border-color: var(--warn); }
    .tl-dot.replaced { border-color: var(--ink-3); border-style: dashed; }

    .tl-body { display: flex; flex-direction: column; gap: 4px; min-width: 0; }
    .tl-head { display: flex; flex-wrap: wrap; align-items: baseline; gap: 4px 12px; }
    .tl-excerpt { margin: 0; color: var(--ink-2); }
    .tl-meta { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; font-size: 12px; color: var(--ink-3); }

    .tag {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 12px;
      color: var(--ink-3);
    }

    .tag .dot { width: 6px; height: 6px; }

    /* Note lists */
    .note-row {
      padding: 14px 20px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      border-bottom: 1px solid var(--line);
    }

    .note-row:last-child { border-bottom: 0; }
    .note-head { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 4px 12px; }
    .note-excerpt { margin: 0; color: var(--ink-2); }

    .group-head {
      padding: 10px 20px;
      display: flex;
      align-items: center;
      gap: 8px;
      background: var(--surface-2);
      border-bottom: 1px solid var(--line);
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-2);
    }

    .group-head .chip-count { margin-left: auto; }

    .wikilink {
      padding: 1px 6px;
      border: 0;
      border-radius: var(--r-xs);
      background: var(--accent-soft);
      color: var(--accent);
      font-size: 13px;
      cursor: pointer;
    }

    .wikilink:hover { text-decoration: underline; text-underline-offset: 2px; }

    .wikilink.broken {
      background: transparent;
      color: var(--err);
      box-shadow: inset 0 0 0 1px var(--err);
    }

    code {
      padding: 1px 5px;
      border-radius: var(--r-xs);
      background: var(--surface-2);
      font-family: var(--font-mono);
      font-size: 12.5px;
    }

    /* Knowledge Graph */
    .graph-shell {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 320px;
      gap: 16px;
      align-items: stretch;
    }

    .graph-card {
      position: relative;
      display: flex;
      flex-direction: column;
      background: var(--graph-bg);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      overflow: hidden;
      box-shadow: var(--shadow-sm);
    }

    .graph-canvas-wrap {
      position: relative;
      flex: 1;
      min-height: 0;
    }

    #graph-svg {
      display: block;
      width: 100%;
      height: clamp(520px, calc(100vh - 248px), 840px);
      touch-action: none;
      cursor: grab;
      user-select: none;
      -webkit-user-select: none;
    }

    #graph-svg.panning { cursor: grabbing; }
    .g-grid-dot { fill: var(--grid-dot); }

    .g-rings circle {
      fill: none;
      stroke: var(--ring);
      stroke-width: 1;
      stroke-dasharray: 2 6;
      vector-effect: non-scaling-stroke;
    }

    .g-rings line {
      stroke: var(--ring);
      stroke-width: 1;
      vector-effect: non-scaling-stroke;
    }

    .g-ring-caption {
      fill: var(--ring-text);
      font-family: var(--font-mono);
      font-size: 10px;
      text-anchor: middle;
      pointer-events: none;
    }

    .g-sector-aura {
      fill: var(--node-c);
      opacity: 0.045;
      pointer-events: none;
    }

    .g-arrow-base { stroke: var(--edge); }
    .g-arrow-out { stroke: var(--c-projects); }
    .g-arrow-in { stroke: var(--c-decisions); }
    .g-arrow-broken { stroke: var(--c-missing); }

    .g-edge {
      fill: none;
      stroke: var(--edge);
      stroke-width: 1.25;
      vector-effect: non-scaling-stroke;
      transition: opacity 150ms var(--ease), stroke 150ms var(--ease);
    }

    .g-edge.broken { stroke: var(--c-missing); stroke-dasharray: 4 4; opacity: 0.72; }
    .g-edge.active-out { stroke: var(--c-projects); stroke-width: 2.1; opacity: 1; }
    .g-edge.active-in { stroke: var(--c-decisions); stroke-width: 2.1; opacity: 1; }
    .g-edge.dim { opacity: 0.07; }

    .g-node {
      cursor: pointer;
      outline: none;
      transition: opacity 150ms var(--ease);
    }

    .g-node.dim { opacity: 0.14; }

    .g-dot {
      fill: var(--node-c);
      stroke: var(--graph-bg);
      stroke-width: 2;
      vector-effect: non-scaling-stroke;
    }

    .g-hub-track {
      fill: none;
      stroke: var(--line-strong);
      stroke-width: 2.4;
      vector-effect: non-scaling-stroke;
    }

    .g-hub-arc {
      fill: none;
      stroke: var(--node-c);
      stroke-width: 2.6;
      stroke-linecap: round;
      vector-effect: non-scaling-stroke;
    }

    .g-pip {
      fill: var(--graph-bg);
      pointer-events: none;
    }

    .g-root-halo {
      fill: none;
      stroke: var(--node-c);
      stroke-width: 1.2;
      opacity: 0.5;
      vector-effect: non-scaling-stroke;
    }

    .g-node.missing .g-dot {
      fill: var(--graph-bg);
      stroke: var(--c-missing);
      stroke-width: 1.6;
      stroke-dasharray: 3 2;
    }

    .g-select-ring {
      fill: none;
      stroke: var(--node-c);
      stroke-width: 1.8;
      stroke-dasharray: 3 3;
      vector-effect: non-scaling-stroke;
      opacity: 0;
      transition: opacity 150ms var(--ease);
    }

    .g-node.selected .g-select-ring,
    .g-node.focus .g-select-ring,
    .g-node:focus-visible .g-select-ring { opacity: 1; }

    .g-node.match .g-dot { stroke: var(--accent); stroke-width: 3; }

    .g-label {
      fill: var(--ink-2);
      font-family: var(--font-sans);
      font-weight: 500;
      text-anchor: middle;
      paint-order: stroke;
      stroke: var(--graph-bg);
      stroke-linejoin: round;
      pointer-events: none;
      opacity: 0;
      transition: opacity 150ms var(--ease);
    }

    .g-node.show-label .g-label { opacity: 1; }
    .g-node.is-project .g-label,
    .g-node.focus .g-label,
    .g-node.selected .g-label { fill: var(--ink); font-weight: 600; }

    .graph-toolbar {
      padding: 10px 14px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 8px 12px;
      background: var(--surface);
      border-bottom: 1px solid var(--line);
    }

    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      flex: 1;
      min-width: 220px;
    }

    .legend .chip {
      min-height: 28px;
      padding: 3px 9px;
      background: var(--surface);
    }

    .legend .chip[aria-pressed="false"] { opacity: 0.48; }
    .legend .chip[aria-pressed="false"] .fdot { background: transparent; box-shadow: inset 0 0 0 1.5px var(--node-c); }

    .graph-controls-right {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 8px;
    }

    .tool-group {
      display: flex;
      align-items: center;
      gap: 2px;
      padding: 3px;
      background: var(--graph-panel);
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      box-shadow: var(--shadow-sm);
    }

    .tool-btn {
      min-width: 28px;
      height: 26px;
      padding: 0 8px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 4px;
      border: 0;
      border-radius: 6px;
      background: transparent;
      color: var(--ink-2);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 130ms var(--ease), color 130ms var(--ease);
    }

    .tool-btn.icon { padding: 0; }
    .tool-btn svg { width: 14px; height: 14px; }
    .tool-btn:hover { background: var(--surface-2); color: var(--ink); }
    .tool-btn[aria-pressed="true"] {
      background: var(--primary-bg);
      color: var(--primary-ink);
    }
    .tool-btn.toggle-soft[aria-pressed="true"] {
      background: var(--surface-3);
      color: var(--ink);
    }
    .tool-btn:disabled { opacity: 0.4; cursor: not-allowed; }
    .tool-sep { width: 1px; height: 16px; margin: 0 2px; background: var(--line-strong); }

    /* Floating hover HUD on graph */
    .graph-tip {
      position: absolute;
      left: 16px;
      bottom: 40px;
      max-width: 280px;
      padding: 10px 12px;
      background: var(--graph-panel);
      backdrop-filter: blur(10px);
      -webkit-backdrop-filter: blur(10px);
      border: 1px solid var(--line-strong);
      border-radius: var(--r-md);
      box-shadow: var(--shadow-md);
      pointer-events: none;
      display: flex;
      flex-direction: column;
      gap: 4px;
      opacity: 0;
      transform: translateY(4px);
      transition: opacity 140ms var(--ease), transform 140ms var(--ease);
    }

    .graph-tip.visible {
      opacity: 1;
      transform: translateY(0);
    }

    .tip-kicker {
      display: flex;
      align-items: center;
      gap: 6px;
      font-size: 11.5px;
      color: var(--ink-3);
    }

    .tip-title {
      font-size: 13.5px;
      font-weight: 600;
      color: var(--ink);
      line-height: 1.25;
    }

    .tip-meta {
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-2);
    }

    .graph-foot {
      position: absolute;
      left: 16px;
      right: 16px;
      bottom: 12px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-3);
      pointer-events: none;
    }

    .edge-key {
      display: inline-flex;
      align-items: center;
      gap: 12px;
    }

    .edge-key-item {
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }

    .edge-swatch {
      width: 12px;
      height: 2px;
      border-radius: 1px;
      display: inline-block;
    }

    .edge-swatch.out { background: var(--c-projects); }
    .edge-swatch.inc { background: var(--c-decisions); }

    /* Graph Inspector */
    .inspector {
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      box-shadow: var(--shadow-sm);
      min-width: 0;
      max-height: clamp(560px, calc(100vh - 196px), 880px);
      overflow-y: auto;
    }

    .insp-empty { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
    .insp-empty svg { width: 44px; height: 44px; margin-bottom: 2px; color: var(--ink-3); }

    .insp-kicker {
      margin: 0;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      color: var(--ink-3);
      font-size: 12px;
    }

    .insp-kicker-left {
      display: inline-flex;
      align-items: center;
      gap: 8px;
    }

    .insp-title { margin: 0; font-size: 17px; font-weight: 600; letter-spacing: -0.015em; overflow-wrap: anywhere; line-height: 1.25; }
    .insp-sub { margin: -6px 0 0; font-family: var(--font-mono); font-size: 12px; color: var(--ink-3); overflow-wrap: anywhere; }
    .insp-excerpt { margin: 0; color: var(--ink-2); font-size: 13px; line-height: 1.5; }

    .insp-prog {
      padding: 10px 12px;
      background: var(--surface-2);
      border-radius: var(--r-sm);
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .insp-prog-top {
      display: flex;
      justify-content: space-between;
      font-size: 12px;
      color: var(--ink-2);
    }

    .insp-stats {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 8px;
    }

    .insp-stat {
      padding: 10px 12px;
      display: flex;
      flex-direction: column;
      gap: 2px;
      background: var(--surface-2);
      border-radius: var(--r-sm);
    }

    .insp-stat-v { font-family: var(--font-mono); font-size: 18px; font-weight: 600; font-variant-numeric: tabular-nums; }
    .insp-stat-v.out-c { color: var(--c-projects); }
    .insp-stat-v.in-c { color: var(--c-decisions); }
    .insp-stat-l { font-size: 12px; color: var(--ink-3); }
    .insp-actions { display: flex; flex-wrap: wrap; gap: 8px; }

    .insp-label {
      margin: 4px 0 -4px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-3);
    }

    .hub-list { display: flex; flex-direction: column; gap: 2px; margin: 0 -8px; }

    .hub-btn {
      width: 100%;
      min-height: 32px;
      padding: 4px 8px;
      display: flex;
      align-items: center;
      gap: 10px;
      border: 0;
      border-radius: var(--r-sm);
      background: transparent;
      text-align: left;
      cursor: pointer;
      transition: background-color 120ms var(--ease);
    }

    .hub-btn:hover { background: var(--surface-2); }
    .hub-btn.broken .hub-name { color: var(--err); }
    .hub-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; }
    .hub-deg { font-family: var(--font-mono); font-size: 12px; color: var(--ink-3); font-variant-numeric: tabular-nums; }

    .graph-table { margin-top: 16px; }

    /* Doctor */
    .doctor-banner {
      margin-bottom: 16px;
      padding: 20px 24px;
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      gap: 16px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      box-shadow: var(--shadow-sm);
    }

    .doctor-mark { width: 44px; height: 44px; flex: none; }
    .doctor-mark .ring { fill: none; stroke-width: 2; stroke-dasharray: 4 4; }
    .doctor-mark .core { stroke: none; }
    .doctor-text { flex: 1; min-width: 200px; }
    .doctor-title { margin: 0; font-size: 17px; font-weight: 600; }
    .doctor-sub { margin: 2px 0 0; color: var(--ink-3); font-size: 13px; }

    .doctor-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 16px;
    }

    /* Note Dialog & Quick-Jump Palette Dialog */
    dialog.note-dialog,
    dialog.cmd-dialog {
      padding: 0;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-lg);
      background: var(--surface);
      color: var(--ink);
      box-shadow: var(--shadow-lg);
      overflow: hidden;
    }

    dialog.note-dialog {
      width: min(820px, calc(100vw - 32px));
      max-height: calc(100vh - 48px);
    }

    dialog.cmd-dialog {
      width: min(560px, calc(100vw - 32px));
      max-height: min(520px, calc(100vh - 64px));
      margin-top: min(12vh, 96px);
    }

    dialog.note-dialog::backdrop,
    dialog.cmd-dialog::backdrop {
      background: rgba(12, 13, 16, 0.45);
    }

    .cmd-shell {
      display: flex;
      flex-direction: column;
      max-height: min(520px, calc(100vh - 64px));
    }

    .cmd-head {
      padding: 12px 16px;
      display: flex;
      align-items: center;
      gap: 10px;
      border-bottom: 1px solid var(--line);
    }

    .cmd-head svg {
      width: 16px;
      height: 16px;
      color: var(--ink-3);
      flex: none;
    }

    .cmd-input {
      flex: 1;
      border: 0;
      background: transparent;
      color: var(--ink);
      font-size: 15px;
      outline: none;
    }

    .cmd-input::placeholder { color: var(--ink-3); }

    .cmd-list {
      list-style: none;
      margin: 0;
      padding: 8px;
      overflow-y: auto;
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .cmd-item {
      width: 100%;
      min-height: 40px;
      padding: 8px 12px;
      display: flex;
      align-items: center;
      gap: 10px;
      border: 0;
      border-radius: var(--r-sm);
      background: transparent;
      text-align: left;
      cursor: pointer;
    }

    .cmd-item:hover,
    .cmd-item[aria-selected="true"] {
      background: var(--surface-2);
    }

    .cmd-item-main {
      flex: 1;
      min-width: 0;
      display: flex;
      flex-direction: column;
    }

    .cmd-item-title {
      font-weight: 500;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .cmd-item-sub {
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--ink-3);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .cmd-foot {
      padding: 8px 16px;
      border-top: 1px solid var(--line);
      background: var(--surface-2);
      display: flex;
      justify-content: space-between;
      font-family: var(--font-mono);
      font-size: 11.5px;
      color: var(--ink-3);
    }

    .dialog-shell {
      display: flex;
      flex-direction: column;
      max-height: calc(100vh - 48px);
    }

    .dialog-head {
      padding: 20px 24px 16px;
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 16px;
      border-bottom: 1px solid var(--line);
    }

    .dialog-titles { min-width: 0; }
    .dialog-kicker { margin: 0 0 4px; display: flex; align-items: center; gap: 8px; font-size: 12px; color: var(--ink-3); }
    .dialog-title { margin: 0; font-size: 20px; font-weight: 600; letter-spacing: -0.015em; }
    .dialog-path { margin: 4px 0 0; font-family: var(--font-mono); font-size: 12px; color: var(--ink-3); overflow-wrap: anywhere; }
    .dialog-actions { display: flex; gap: 8px; flex: none; }

    .dialog-body {
      padding: 20px 24px 28px;
      overflow-y: auto;
      font-size: 15px;
      line-height: 1.65;
    }

    .dialog-body h2, .dialog-body h3, .dialog-body h4 { margin: 24px 0 8px; line-height: 1.3; font-weight: 600; }
    .dialog-body h2 { font-size: 17px; }
    .dialog-body h3 { font-size: 15px; }
    .dialog-body h4 { font-size: 14px; color: var(--ink-2); }
    .dialog-body > :first-child { margin-top: 0; }
    .dialog-body p { margin: 0 0 12px; }
    .dialog-body ul, .dialog-body ol { margin: 0 0 12px; padding-left: 20px; }
    .dialog-body li { margin-bottom: 4px; }
    .dialog-body hr { border: 0; border-top: 1px solid var(--line); margin: 20px 0; }
    .dialog-body a { color: var(--accent); }

    .dialog-body ul.tasks { list-style: none; padding-left: 0; }
    .dialog-body li.task { display: flex; align-items: flex-start; gap: 10px; }

    .dialog-body li.task .box {
      width: 16px;
      height: 16px;
      margin-top: 4px;
      flex: none;
      border: 1.5px solid var(--line-strong);
      border-radius: var(--r-xs);
    }

    .dialog-body li.task.done .box {
      background: var(--ok);
      border-color: var(--ok);
      background-image: url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 16 16'%3E%3Cpath d='M4 8.5l2.5 2.5L12 5.5' fill='none' stroke='white' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'/%3E%3C/svg%3E");
    }

    .dialog-body li.task.done > span:last-child { color: var(--ink-3); text-decoration: line-through; text-decoration-color: var(--line-strong); }

    .dialog-body pre {
      margin: 0 0 12px;
      padding: 12px 16px;
      background: var(--surface-2);
      border: 1px solid var(--line);
      border-radius: var(--r-md);
      overflow-x: auto;
      font-size: 13px;
    }

    .dialog-body pre code { padding: 0; background: none; }

    .dialog-body blockquote {
      margin: 0 0 12px;
      padding: 4px 16px;
      border-left: 3px solid var(--line-strong);
      color: var(--ink-2);
    }

    .md-table { margin: 0 0 16px; overflow-x: auto; border: 1px solid var(--line); border-radius: var(--r-md); }
    .md-table table { font-size: 13px; }
    .md-table th, .md-table td { padding: 8px 12px; }

    .dialog-links {
      margin-top: 24px;
      padding-top: 16px;
      border-top: 1px solid var(--line);
      display: flex;
      flex-direction: column;
      gap: 12px;
    }

    .link-group { display: flex; flex-direction: column; gap: 6px; }
    .link-label { margin: 0; font-size: 12px; font-weight: 500; color: var(--ink-3); }
    .chips { display: flex; flex-wrap: wrap; gap: 6px; }

    /* Responsive breakpoints */
    @media (max-width: 1140px) {
      .graph-shell { grid-template-columns: 1fr; }
      .inspector { max-height: none; }
      .ov-grid, .command-strip { grid-template-columns: 1fr; }
      .legend { max-width: 100%; }
    }

    @media (max-width: 860px) {
      .app { grid-template-columns: 1fr; }
      .sidebar {
        position: static;
        height: auto;
        padding: 12px 16px;
        gap: 12px;
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }
      .nav-section-label, .sidebar-foot, .quick-jump-btn { display: none; }
      .nav-list { flex-direction: row; overflow-x: auto; }
      .nav-btn { width: auto; flex: none; }
      .main { padding: 20px 16px 40px; }
      .ov-split, .doctor-grid { grid-template-columns: 1fr; }
      .search-input { width: 180px; }
      .proj-row { grid-template-columns: 44px minmax(0, 1fr); }
      .proj-side { grid-column: 2; flex-direction: row; align-items: center; }
      .tl-item { grid-template-columns: 0 24px minmax(0, 1fr); }
      .tl-date { display: none; }
      .g-hint { display: none; }
    }

    @media (prefers-reduced-motion: reduce) {
      *, *::before, *::after { transition: none !important; }
    }
  </style>
  <!-- __NOTEHELM_BOOTSTRAP__ -->
</head>
<body>
  <a href="#main-content" class="skip-link visually-hidden">Skip to content</a>

  <div class="app">
    <aside class="sidebar">
      <div class="brand">
        <svg class="brand-mark" viewBox="0 0 512 512" aria-hidden="true">
          <circle cx="256" cy="256" r="244" fill="#F8FAFC"/>
          <circle cx="256" cy="256" r="214" fill="none" stroke="#0F172A" stroke-width="14" stroke-dasharray="28 28.025" stroke-dashoffset="14"/>
          <g stroke="#0F172A" stroke-width="18">
            <line x1="256" y1="122" x2="256" y2="390"/>
            <line x1="122" y1="256" x2="390" y2="256"/>
            <line x1="161.25" y1="161.25" x2="350.75" y2="350.75"/>
            <line x1="350.75" y1="161.25" x2="161.25" y2="350.75"/>
          </g>
          <path d="M 256 390 A 134 134 0 0 1 256 122" fill="none" stroke="#1E56C5" stroke-width="26"/>
          <path d="M 256 122 A 134 134 0 0 1 256 390" fill="none" stroke="#0F917B" stroke-width="26"/>
          <circle cx="350.75" cy="161.25" r="18" fill="#D97706"/>
          <path d="M 212 186 L 278 186 L 314 222 L 314 312 A 14 14 0 0 1 300 326 L 212 326 A 14 14 0 0 1 198 312 L 198 200 A 14 14 0 0 1 212 186 Z" fill="#0F172A"/>
          <path d="M 278 186 L 278 214 Q 278 222 286 222 L 314 222 Z" fill="#D97706"/>
        </svg>
        <div class="brand-text">
          <div class="brand-name">NoteHelm</div>
          <div class="brand-vault" id="vault-name">loading</div>
        </div>
      </div>

      <button type="button" class="quick-jump-btn" id="open-cmd-btn" aria-label="Jump to note or view">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <span>Jump to note</span>
        <kbd class="kbd-inline" aria-hidden="true">⌘K</kbd>
      </button>

      <nav aria-label="Vault views" class="nav-group">
        <ul class="nav-list">
          <li>
            <button type="button" class="nav-btn" data-view="overview">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/></svg>
              <span>Overview</span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="projects">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3.5" y="4" width="17" height="16" rx="2"/><path d="M7.5 9h5M7.5 13h9M7.5 17h3"/></svg>
              <span>Projects</span>
              <span class="nav-count" id="count-projects"></span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="decisions">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="6" cy="6" r="2.2"/><circle cx="6" cy="18" r="2.2"/><path d="M6 8.2v7.6M11 6h9M11 12h9M11 18h6"/></svg>
              <span>Decisions</span>
              <span class="nav-count" id="count-decisions"></span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="inbox">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3.5 13l2.5-8h12l2.5 8v5.5a1.5 1.5 0 0 1-1.5 1.5H5a1.5 1.5 0 0 1-1.5-1.5z"/><path d="M3.5 13h5l1.5 2.5h4l1.5-2.5h5"/></svg>
              <span>Inbox</span>
              <span class="nav-count" id="count-inbox"></span>
            </button>
          </li>
        </ul>

        <p class="nav-section-label">Map &amp; safety</p>
        <ul class="nav-list">
          <li>
            <button type="button" class="nav-btn" data-view="graph">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="6" cy="7" r="2.3"/><circle cx="18" cy="6" r="2.3"/><circle cx="12" cy="18" r="2.3"/><circle cx="12" cy="12" r="9.5" stroke-dasharray="2 3"/><path d="M8 8.4l2.9 7.6M16.2 7.6l-3.3 8.3M8.3 6.8l7.4-.6"/></svg>
              <span>Knowledge graph</span>
              <span class="nav-count" id="count-graph"></span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="doctor">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3l7 3v6c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6z"/><path d="M9.5 12l2 2 3.5-4"/></svg>
              <span>Vault doctor</span>
              <span class="nav-count" id="count-doctor"></span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="notes">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 3h9l5 5v12.5a.5.5 0 0 1-.5.5h-13a.5.5 0 0 1-.5-.5V3.5a.5.5 0 0 1 .5-.5z"/><path d="M14 3v6h6M9 13h6M9 17h4"/></svg>
              <span>All notes</span>
              <span class="nav-count" id="count-notes"></span>
            </button>
          </li>
        </ul>
      </nav>

      <div class="sidebar-foot">
        <div class="foot-top">
          <div class="foot-row" id="side-health"><span class="dot"></span><span>Checking vault</span></div>
          <button type="button" class="theme-btn" id="theme-btn">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
            <span id="theme-label">Dark</span>
          </button>
        </div>
        <div class="foot-git" id="side-git">local read-only view</div>
      </div>
    </aside>

    <main class="main" id="main-content" tabindex="-1">
      <header class="topbar">
        <div>
          <h1 class="page-title" id="view-heading">Overview</h1>
          <p class="page-sub" id="view-sub">Milestones, linked notes, and safety checks across your vault</p>
        </div>
        <div class="controls">
          <div class="search-box">
            <label for="search-input" class="visually-hidden">Filter current view</label>
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input id="search-input" class="search-input" type="search" placeholder="Filter view" autocomplete="off">
            <kbd class="kbd" aria-hidden="true">/</kbd>
          </div>
          <button type="button" class="btn" id="refresh-btn">Refresh</button>
        </div>
      </header>

      <section class="view" id="view-overview">
        <div class="command-strip">
          <div class="card helm-hero" id="ov-helm"></div>
          <div class="card comp-card" id="ov-comp"></div>
        </div>
        <div class="ov-grid">
          <div class="ov-col">
            <section class="card" aria-labelledby="ov-projects-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-projects-h">Project hubs</h2>
                <button type="button" class="link-btn" data-goto="projects">All projects</button>
              </div>
              <ul class="proj-list" id="ov-projects"></ul>
            </section>
            <div class="ov-split">
              <section class="card" aria-labelledby="ov-dec-h">
                <div class="card-head">
                  <h2 class="card-title" id="ov-dec-h">Recent decisions</h2>
                  <button type="button" class="link-btn" data-goto="decisions">Timeline</button>
                </div>
                <ol class="mini-list" id="ov-decisions"></ol>
              </section>
              <section class="card" aria-labelledby="ov-recent-h">
                <div class="card-head">
                  <h2 class="card-title" id="ov-recent-h">Recently edited</h2>
                  <button type="button" class="link-btn" data-goto="notes">All notes</button>
                </div>
                <ul class="mini-list" id="ov-recent"></ul>
              </section>
            </div>
          </div>
          <div class="ov-col">
            <section class="card map-card" aria-labelledby="ov-map-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-map-h">Knowledge map</h2>
                <button type="button" class="link-btn" data-goto="graph">Explore graph</button>
              </div>
              <button type="button" class="map-btn" id="ov-map-btn" aria-label="Open the interactive knowledge graph">
                <svg id="ov-map" aria-hidden="true"></svg>
              </button>
              <div class="map-meta">
                <span id="ov-map-meta"></span>
                <span>Orbital preview</span>
              </div>
            </section>
            <section class="card" aria-labelledby="ov-health-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-health-h">Vault health</h2>
                <button type="button" class="link-btn" data-goto="doctor">Doctor</button>
              </div>
              <ul class="check-list" id="ov-health"></ul>
            </section>
            <section class="card" aria-labelledby="ov-inbox-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-inbox-h">Inbox</h2>
                <button type="button" class="link-btn" data-goto="inbox">Triage</button>
              </div>
              <ul class="mini-list" id="ov-inbox"></ul>
            </section>
          </div>
        </div>
      </section>

      <section class="view" id="view-projects" hidden>
        <div class="card">
          <div class="card-head">
            <h2 class="card-title" id="projects-table-h">Project hubs</h2>
            <span class="card-meta" id="projects-meta"></span>
          </div>
          <div class="table-wrap" tabindex="0" role="region" aria-labelledby="projects-table-h">
            <table class="resp-table">
              <caption class="visually-hidden">Projects milestone progress board</caption>
              <thead>
                <tr>
                  <th scope="col">Project</th>
                  <th scope="col">Status</th>
                  <th scope="col">Progress</th>
                  <th scope="col">Links</th>
                  <th scope="col">Next step</th>
                  <th scope="col">Map</th>
                </tr>
              </thead>
              <tbody id="projects-body"></tbody>
            </table>
          </div>
        </div>
      </section>

      <section class="view" id="view-decisions" hidden>
        <div class="filter-row" id="dec-filters" role="group" aria-label="Filter decisions by status"></div>
        <div class="card">
          <ol class="timeline" id="decisions-list"></ol>
        </div>
      </section>

      <section class="view" id="view-inbox" hidden>
        <div class="card">
          <div class="card-head">
            <h2 class="card-title">Waiting to be sorted</h2>
            <span class="card-meta" id="inbox-meta"></span>
          </div>
          <ul class="note-list" id="inbox-list"></ul>
        </div>
      </section>

      <section class="view" id="view-graph" hidden>
        <div class="graph-shell">
          <div class="graph-card">
            <div class="graph-toolbar">
              <div class="legend" id="graph-legend" role="group" aria-label="Show or hide folders"></div>
              <div class="graph-controls-right">
                <div class="tool-group" role="group" aria-label="Graph layout mode">
                  <button type="button" class="tool-btn" id="g-mode-orbital" aria-pressed="true">Orbital</button>
                  <button type="button" class="tool-btn" id="g-mode-force" aria-pressed="false">Force</button>
                </div>
                <div class="tool-group" role="group" aria-label="Neighborhood depth">
                  <button type="button" class="tool-btn" id="g-scope-all" aria-pressed="true">All</button>
                  <button type="button" class="tool-btn" id="g-scope-1" aria-pressed="false" title="Select a note to isolate 1-hop links">1 hop</button>
                  <button type="button" class="tool-btn" id="g-scope-2" aria-pressed="false" title="Select a note to isolate 2-hop links">2 hops</button>
                </div>
                <div class="tool-group" role="toolbar" aria-label="Graph display controls">
                  <button type="button" class="tool-btn toggle-soft" id="g-labels" aria-pressed="false">Labels</button>
                  <button type="button" class="tool-btn toggle-soft" id="g-orphans" aria-pressed="false">Unlinked</button>
                  <span class="tool-sep" aria-hidden="true"></span>
                  <button type="button" class="tool-btn icon" id="g-zoom-out" aria-label="Zoom out">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14"/></svg>
                  </button>
                  <button type="button" class="tool-btn icon" id="g-fit" aria-label="Fit graph to view">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>
                  </button>
                  <button type="button" class="tool-btn icon" id="g-zoom-in" aria-label="Zoom in">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg>
                  </button>
                </div>
              </div>
            </div>
            <div class="graph-canvas-wrap">
              <svg id="graph-svg" role="img" aria-label="Interactive wiki-link knowledge graph. A text table of connected notes is below.">
                <defs>
                  <pattern id="g-grid" width="28" height="28" patternUnits="userSpaceOnUse">
                    <circle cx="14" cy="14" r="1" class="g-grid-dot"/>
                  </pattern>
                  <marker id="arrow-base" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
                    <path d="M1.5 2L8.5 5L1.5 8" fill="none" class="g-arrow-base" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
                  </marker>
                  <marker id="arrow-out" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                    <path d="M1.5 2L8.5 5L1.5 8" fill="none" class="g-arrow-out" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
                  </marker>
                  <marker id="arrow-in" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="6" markerHeight="6" orient="auto">
                    <path d="M1.5 2L8.5 5L1.5 8" fill="none" class="g-arrow-in" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/>
                  </marker>
                  <marker id="arrow-broken" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="5.5" markerHeight="5.5" orient="auto">
                    <path d="M1.5 2L8.5 5L1.5 8" fill="none" class="g-arrow-broken" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
                  </marker>
                </defs>
                <rect width="100%" height="100%" fill="url(#g-grid)"/>
                <g id="graph-world">
                  <g id="graph-rings" class="g-rings"></g>
                  <g id="graph-edges"></g>
                  <g id="graph-nodes"></g>
                </g>
              </svg>
              <div class="graph-tip" id="graph-tip" aria-hidden="true"></div>
              <div class="graph-foot">
                <span id="g-stats"></span>
                <span class="edge-key" id="g-edge-key" hidden>
                  <span class="edge-key-item"><span class="edge-swatch out"></span>outgoing</span>
                  <span class="edge-key-item"><span class="edge-swatch inc"></span>backlink</span>
                </span>
                <span class="g-hint">scroll to zoom · drag to move · double-click to open</span>
              </div>
            </div>
          </div>
          <aside class="inspector" id="inspector" aria-label="Selected note"></aside>
        </div>
        <section class="card graph-table" aria-labelledby="g-table-h">
          <div class="card-head">
            <h2 class="card-title" id="g-table-h">Most connected notes</h2>
            <span class="card-meta" id="g-table-meta"></span>
          </div>
          <div class="table-wrap" tabindex="0" role="region" aria-labelledby="g-table-h">
            <table class="resp-table">
              <caption class="visually-hidden">Wiki-link connections by note</caption>
              <thead>
                <tr>
                  <th scope="col">Note</th>
                  <th scope="col">Folder</th>
                  <th scope="col">Links out</th>
                  <th scope="col">Backlinks</th>
                  <th scope="col">Total</th>
                </tr>
              </thead>
              <tbody id="g-table-body"></tbody>
            </table>
          </div>
        </section>
      </section>

      <section class="view" id="view-doctor" hidden>
        <div class="doctor-banner" id="doctor-banner"></div>
        <div class="doctor-grid" id="doctor-grid"></div>
      </section>

      <section class="view" id="view-notes" hidden>
        <div class="card">
          <ul class="note-list" id="notes-list"></ul>
        </div>
      </section>
    </main>
  </div>

  <dialog id="note-dialog" class="note-dialog" closedby="any" aria-labelledby="note-dialog-title">
    <div class="dialog-shell">
      <div class="dialog-head">
        <div class="dialog-titles">
          <p class="dialog-kicker" id="note-dialog-kicker"></p>
          <h2 class="dialog-title" id="note-dialog-title">Note</h2>
          <p class="dialog-path" id="note-dialog-path"></p>
        </div>
        <div class="dialog-actions">
          <button type="button" class="btn" id="dialog-graph-btn">Focus in graph</button>
          <button type="button" class="btn" id="dialog-close-btn">Close</button>
        </div>
      </div>
      <div class="dialog-body" id="note-dialog-body"></div>
    </div>
  </dialog>

  <dialog id="cmd-dialog" class="cmd-dialog" closedby="any" aria-label="Jump to note or view">
    <div class="cmd-shell">
      <div class="cmd-head">
        <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
        <input id="cmd-input" class="cmd-input" type="search" placeholder="Jump to project, decision, runbook, or view" autocomplete="off">
        <kbd class="kbd-inline" aria-hidden="true">esc</kbd>
      </div>
      <ul class="cmd-list" id="cmd-list" role="listbox" aria-label="Matching items"></ul>
      <div class="cmd-foot">
        <span>↑↓ navigate · enter open</span>
        <span>shift+enter focus in graph</span>
      </div>
    </div>
  </dialog>

  <script>
    (function () {
      "use strict";

      const STATIC = window.__NOTEHELM_STATIC__ || null;
      const NS = "http://www.w3.org/2000/svg";
      const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      const VIEWS = ["overview", "projects", "decisions", "inbox", "graph", "doctor", "notes"];
      const VIEW_META = {
        overview: ["Overview", "Milestones, linked notes, and safety checks across your vault"],
        projects: ["Projects", "Active hubs and milestone progress from 10 Projects/"],
        decisions: ["Decisions", "Recorded architectural and project choices from 30 Decisions/"],
        inbox: ["Inbox", "Timestamped captures waiting to be triaged in 00 Inbox/"],
        graph: ["Knowledge graph", "Orbital helm and force map of how your notes link together"],
        doctor: ["Vault doctor", "Broken wiki-links, secret scan, Git privacy, and agent sync"],
        notes: ["All notes", "Every safe Markdown note in the vault grouped by folder"],
      };

      const FOLDER_ORDER = ["Projects", "Decisions", "Runbooks", "Learning", "Sources", "Root", "Inbox", "Agents", "Archive", "Missing"];

      const state = {
        snap: null,
        view: "overview",
        query: "",
        decFilter: "all",
        folderFilter: null,
        posForce: new Map(),
        posOrbital: new Map(),
        posLive: new Map(),
        noteOpen: null,
        cmdIndex: 0,
        cmdItems: [],
        graph: {
          mode: "orbital",
          scope: 0,
          hidden: new Set(),
          labels: false,
          orphans: false,
          selected: null,
          hover: null,
          view: { x: 0, y: 0, k: 1 },
          fitted: false,
          touched: false,
        },
      };

      const G = {
        key: null,
        nodes: [],
        edges: [],
        edgeEls: [],
        nodeEls: new Map(),
        anchors: new Map(),
        alpha: 0,
        raf: 0,
        morphRaf: 0,
        neigh: new Set(),
        outSet: new Set(),
        inSet: new Set(),
        matches: new Set(),
      };

      /* ---------- DOM & SVG helpers ---------- */

      const $ = (id) => document.getElementById(id);

      function el(tag, cls, text) {
        const n = document.createElement(tag);
        if (cls) n.className = cls;
        if (text !== undefined && text !== null) n.textContent = String(text);
        return n;
      }

      function svgEl(tag, attrs) {
        const n = document.createElementNS(NS, tag);
        if (attrs) for (const k of Object.keys(attrs)) n.setAttribute(k, attrs[k]);
        return n;
      }

      function clear(n) { while (n && n.firstChild) n.removeChild(n.firstChild); }

      function btn(cls, text, onClick) {
        const b = el("button", cls, text);
        b.type = "button";
        if (onClick) b.addEventListener("click", onClick);
        return b;
      }

      function folderKey(f) { return "f-" + String(f || "other").toLowerCase().replace(/[^a-z0-9]+/g, "-"); }
      function folderName(f) { return f === "Missing" ? "Broken links" : f; }
      function fdot(folder) { return el("span", "fdot " + folderKey(folder)); }
      function cleanTitle(t) { return String(t || "").replace(/^(Runbook|Decision|Source|Project hub):\s*/i, ""); }

      function matchesQuery(parts) {
        if (!state.query) return true;
        const hay = parts.join(" ").toLowerCase();
        return state.query.split(/\s+/).every((t) => hay.includes(t));
      }

      function pct(done, total) { return total ? Math.round((done / total) * 100) : 0; }

      function emptyItem(tag, text) {
        return el(tag || "li", "empty", text);
      }

      function statusDot(status) {
        const s = String(status || "").toLowerCase();
        if (s.includes("active") || s.includes("confirm") || s.includes("done")) return "ok";
        if (s.includes("wait") || s.includes("propos") || s.includes("block")) return "warn";
        if (s.includes("replace") || s.includes("archiv")) return "";
        return "accent";
      }

      /* ---------- Theme management (Modern Web Guidance progressive 2-state override) ---------- */

      const rootEl = document.documentElement;
      const metaScheme = $("meta-color-scheme");
      const osDarkMedia = window.matchMedia("(prefers-color-scheme: dark)");

      function currentTheme() {
        const explicit = rootEl.dataset.theme;
        if (explicit === "light" || explicit === "dark") return explicit;
        return osDarkMedia.matches ? "dark" : "light";
      }

      function applyStoredTheme(val) {
        if (val === "light" || val === "dark") {
          rootEl.dataset.theme = val;
          metaScheme.content = val;
        } else {
          delete rootEl.dataset.theme;
          metaScheme.content = "light dark";
        }
        syncThemeButton();
      }

      function syncThemeButton() {
        const dark = currentTheme() === "dark";
        $("theme-label").textContent = dark ? "Light" : "Dark";
        $("theme-btn").setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
      }

      $("theme-btn").addEventListener("click", () => {
        const target = currentTheme() === "dark" ? "light" : "dark";
        const sys = osDarkMedia.matches ? "dark" : "light";
        if (target === sys) {
          try { localStorage.removeItem("notehelm-theme"); } catch (e) {}
          applyStoredTheme(null);
        } else {
          try { localStorage.setItem("notehelm-theme", target); } catch (e) {}
          applyStoredTheme(target);
        }
      });

      osDarkMedia.addEventListener("change", syncThemeButton);
      window.addEventListener("storage", (ev) => {
        if (ev.key === "notehelm-theme") applyStoredTheme(ev.newValue);
      });

      /* ---------- Safe Markdown renderer (DOM nodes only, zero innerHTML) ---------- */

      const INLINE = /(`[^`]+`|\*\*[^*]+\*\*|\[\[[^\]|]+(?:\|[^\]]+)?\]\]|\[[^\]]+\]\(https?:[^)\s]+\))/g;

      function appendInline(parent, raw) {
        const text = String(raw || "")
          .replace(/!\[[^\]]*\]\([^)]*\)/g, "")
          .replace(/\[\s*\]\([^)]*\)/g, "")
          .replace(/\s{2,}/g, " ");
        INLINE.lastIndex = 0;
        let last = 0;
        let m;
        while ((m = INLINE.exec(text)) !== null) {
          if (m.index > last) parent.appendChild(document.createTextNode(text.slice(last, m.index)));
          const tok = m[0];
          if (tok[0] === "`") {
            parent.appendChild(el("code", "", tok.slice(1, -1)));
          } else if (tok.startsWith("**")) {
            parent.appendChild(el("strong", "", tok.slice(2, -2)));
          } else if (tok.startsWith("[[")) {
            const inner = tok.slice(2, -2).split("|");
            const target = inner[0].trim();
            const label = (inner[1] || inner[0]).trim();
            parent.appendChild(btn("wikilink", label, () => openNote(target)));
          } else {
            const mm = /^\[([^\]]+)\]\(([^)\s]+)\)$/.exec(tok);
            if (mm) {
              const a = el("a", "", mm[1]);
              a.href = mm[2];
              a.target = "_blank";
              a.rel = "noopener noreferrer";
              parent.appendChild(a);
            }
          }
          last = INLINE.lastIndex;
        }
        if (last < text.length) parent.appendChild(document.createTextNode(text.slice(last)));
      }

      function renderTable(rows) {
        const cells = (r) => r.replace(/^\|/, "").replace(/\|$/, "").split("|").map((c) => c.trim());
        const wrap = el("div", "md-table");
        const table = el("table");
        const thead = el("thead");
        const tbody = el("tbody");
        rows.forEach((r, idx) => {
          const cs = cells(r);
          if (cs.every((c) => /^:?-{2,}:?$/.test(c))) return;
          const tr = el("tr");
          cs.forEach((c) => {
            const cell = el(idx === 0 ? "th" : "td");
            if (idx === 0) cell.scope = "col";
            appendInline(cell, c);
            tr.appendChild(cell);
          });
          (idx === 0 ? thead : tbody).appendChild(tr);
        });
        table.append(thead, tbody);
        wrap.appendChild(table);
        return wrap;
      }

      function renderMarkdown(container, md) {
        clear(container);
        const lines = String(md || "").replace(/\r\n/g, "\n").split("\n");
        let i = 0;
        let list = null;
        let listType = "";
        let skippedTitle = false;
        const flush = () => {
          if (list) container.appendChild(list);
          list = null;
          listType = "";
        };
        while (i < lines.length) {
          const t = lines[i].trim();
          let m;
          if (t.startsWith("```")) {
            flush();
            const buf = [];
            i++;
            while (i < lines.length && !lines[i].trim().startsWith("```")) { buf.push(lines[i]); i++; }
            i++;
            const pre = el("pre");
            pre.appendChild(el("code", "", buf.join("\n")));
            container.appendChild(pre);
            continue;
          }
          if (!t) { flush(); i++; continue; }
          if (t.startsWith("|")) {
            flush();
            const rows = [];
            while (i < lines.length && lines[i].trim().startsWith("|")) { rows.push(lines[i].trim()); i++; }
            container.appendChild(renderTable(rows));
            continue;
          }
          if ((m = /^(#{1,4})\s+(.*)$/.exec(t))) {
            flush();
            const level = m[1].length;
            if (level === 1 && !skippedTitle) { skippedTitle = true; i++; continue; }
            const h = el("h" + Math.min(level + 1, 4));
            appendInline(h, m[2]);
            container.appendChild(h);
            i++;
            continue;
          }
          if (/^(-{3,}|\*{3,})$/.test(t)) { flush(); container.appendChild(el("hr")); i++; continue; }
          if (t.startsWith(">")) {
            flush();
            const bq = el("blockquote");
            appendInline(bq, t.replace(/^>\s?/, ""));
            container.appendChild(bq);
            i++;
            continue;
          }
          if ((m = /^[-*]\s+\[( |x|X)\]\s+(.*)$/.exec(t))) {
            if (listType !== "tasks") { flush(); list = el("ul", "tasks"); listType = "tasks"; }
            const li = el("li", "task" + (m[1] !== " " ? " done" : ""));
            li.appendChild(el("span", "box"));
            const span = el("span");
            appendInline(span, m[2]);
            li.appendChild(span);
            list.appendChild(li);
            i++;
            continue;
          }
          if ((m = /^[-*]\s+(.*)$/.exec(t))) {
            if (listType !== "ul") { flush(); list = el("ul"); listType = "ul"; }
            const li = el("li");
            appendInline(li, m[1]);
            list.appendChild(li);
            i++;
            continue;
          }
          if ((m = /^\d+[.)]\s+(.*)$/.exec(t))) {
            if (listType !== "ol") { flush(); list = el("ol"); listType = "ol"; }
            const li = el("li");
            appendInline(li, m[1]);
            list.appendChild(li);
            i++;
            continue;
          }
          flush();
          const p = el("p");
          appendInline(p, t);
          container.appendChild(p);
          i++;
        }
        flush();
      }

      /* ---------- Light-dismiss dialog helper ---------- */

      function wireLightDismiss(dlg) {
        if (!("closedBy" in HTMLDialogElement.prototype)) {
          dlg.addEventListener("click", (event) => {
            if (event.target !== dlg) return;
            const r = dlg.getBoundingClientRect();
            const inside = r.top <= event.clientY && event.clientY <= r.bottom && r.left <= event.clientX && event.clientX <= r.right;
            if (!inside) dlg.close();
          });
        }
      }

      /* ---------- Note reader dialog ---------- */

      const dialog = $("note-dialog");
      wireLightDismiss(dialog);

      $("dialog-close-btn").addEventListener("click", () => dialog.close());
      $("dialog-graph-btn").addEventListener("click", () => {
        const id = state.noteOpen;
        dialog.close();
        if (!id) return;
        focusInGraph(id, false);
      });

      function focusInGraph(id, isolateOneHop) {
        state.graph.selected = id;
        if (isolateOneHop) {
          state.graph.scope = 1;
          syncScopeButtons();
        }
        state.graph.hidden.clear();
        const g = (state.snap && state.snap.graph) || { nodes: [] };
        const target = g.nodes.find((n) => n.id === id);
        if (target && target.in_degree + target.out_degree === 0 && !state.graph.orphans) {
          state.graph.orphans = true;
          $("g-orphans").setAttribute("aria-pressed", "true");
        }
        G.key = null;
        state.graph.fitted = false;
        setView("graph");
        requestAnimationFrame(() => selectNode(id, !isolateOneHop));
      }

      async function fetchNote(key) {
        if (STATIC) {
          const map = STATIC.note_bodies || {};
          if (map[key]) return map[key];
          const low = String(key).toLowerCase();
          return Object.values(map).find((n) => {
            const p = n.path.toLowerCase();
            return p === low + ".md" || p.endsWith("/" + low + ".md");
          }) || null;
        }
        try {
          const res = await fetch("/api/note?path=" + encodeURIComponent(key));
          return res.ok ? await res.json() : null;
        } catch (e) {
          return null;
        }
      }

      async function openNote(key) {
        const note = await fetchNote(key);
        const body = $("note-dialog-body");
        const kicker = $("note-dialog-kicker");
        clear(kicker);
        state.noteOpen = note ? note.path : null;
        $("dialog-graph-btn").hidden = !note;

        if (!note) {
          kicker.appendChild(fdot("Missing"));
          kicker.appendChild(el("span", "", "Missing note"));
          $("note-dialog-title").textContent = key;
          $("note-dialog-path").textContent = "No note with this name exists yet";
          clear(body);
          body.appendChild(el("p", "muted", "This wiki-link points to a note that has not been created."));
        } else {
          kicker.appendChild(fdot(note.folder));
          kicker.appendChild(el("span", "", note.folder || ""));
          $("note-dialog-title").textContent = note.title;
          $("note-dialog-path").textContent = note.path + (note.source_date ? " · " + note.source_date : "");
          renderMarkdown(body, note.content);

          const out = note.links || [];
          const back = note.backlinks || [];
          if (out.length || back.length) {
            const foot = el("div", "dialog-links");
            if (back.length) {
              const g = el("div", "link-group");
              g.appendChild(el("p", "link-label", "Linked from"));
              const row = el("div", "chips");
              back.forEach((b) => row.appendChild(btn("wikilink", b.title, () => openNote(b.path))));
              g.appendChild(row);
              foot.appendChild(g);
            }
            if (out.length) {
              const g = el("div", "link-group");
              g.appendChild(el("p", "link-label", "Links to"));
              const row = el("div", "chips");
              out.forEach((l) => row.appendChild(btn("wikilink" + (l.exists ? "" : " broken"), l.target, () => openNote(l.path || l.target))));
              g.appendChild(row);
              foot.appendChild(g);
            }
            body.appendChild(foot);
          }
        }
        body.scrollTop = 0;
        if (!dialog.open) dialog.showModal();
      }

      /* ---------- Quick-jump command palette (Cmd+K / Ctrl+K) ---------- */

      const cmdDialog = $("cmd-dialog");
      const cmdInput = $("cmd-input");
      const cmdList = $("cmd-list");
      wireLightDismiss(cmdDialog);

      function openCmdPalette() {
        if (!state.snap) return;
        cmdInput.value = "";
        state.cmdIndex = 0;
        renderCmdItems("");
        if (!cmdDialog.open) cmdDialog.showModal();
        cmdInput.focus();
      }

      function renderCmdItems(rawQ) {
        clear(cmdList);
        if (!state.snap) return;
        const q = String(rawQ || "").trim().toLowerCase();
        const terms = q ? q.split(/\s+/) : [];
        const items = [];

        VIEWS.forEach((v) => {
          const title = VIEW_META[v][0];
          const sub = VIEW_META[v][1];
          const hay = ("view " + title + " " + sub).toLowerCase();
          if (!terms.length || terms.every((t) => hay.includes(t))) {
            items.push({ kind: "view", view: v, title: "Go to " + title, sub: sub, folder: v === "projects" ? "Projects" : v === "decisions" ? "Decisions" : v === "graph" ? "Projects" : "Root" });
          }
        });

        (state.snap.notes || []).forEach((n) => {
          const hay = (n.title + " " + n.path + " " + n.folder + " " + (n.excerpt || "")).toLowerCase();
          if (!terms.length || terms.every((t) => hay.includes(t))) {
            items.push({ kind: "note", path: n.path, title: cleanTitle(n.title), sub: n.path, folder: n.folder });
          }
        });

        items.sort((a, b) => {
          if (!q) {
            if (a.kind !== b.kind) return a.kind === "note" && a.folder === "Projects" ? -1 : b.kind === "note" && b.folder === "Projects" ? 1 : a.kind === "view" ? -1 : 1;
          }
          const aProj = a.folder === "Projects" ? 0 : 1;
          const bProj = b.folder === "Projects" ? 0 : 1;
          if (aProj !== bProj) return aProj - bProj;
          return a.title.localeCompare(b.title);
        });

        state.cmdItems = items.slice(0, 18);
        if (state.cmdIndex >= state.cmdItems.length) state.cmdIndex = 0;

        if (!state.cmdItems.length) {
          cmdList.appendChild(emptyItem("li", "No matching notes or views"));
          return;
        }

        state.cmdItems.forEach((item, idx) => {
          const li = el("li");
          const b = el("button", "cmd-item");
          b.type = "button";
          b.setAttribute("role", "option");
          b.setAttribute("aria-selected", String(idx === state.cmdIndex));
          b.appendChild(fdot(item.folder));
          const main = el("div", "cmd-item-main");
          main.appendChild(el("span", "cmd-item-title", item.title));
          main.appendChild(el("span", "cmd-item-sub", item.sub));
          b.appendChild(main);
          b.appendChild(el("span", "kbd-inline", item.kind === "view" ? "view" : item.folder.toLowerCase()));
          b.addEventListener("click", (ev) => runCmdItem(item, ev.shiftKey));
          li.appendChild(b);
          cmdList.appendChild(li);
        });
      }

      function runCmdItem(item, toGraph) {
        if (!item) return;
        cmdDialog.close();
        if (item.kind === "view") {
          setView(item.view);
        } else if (toGraph) {
          focusInGraph(item.path, true);
        } else {
          openNote(item.path);
        }
      }

      $("open-cmd-btn").addEventListener("click", openCmdPalette);
      cmdInput.addEventListener("input", () => {
        state.cmdIndex = 0;
        renderCmdItems(cmdInput.value);
      });
      cmdInput.addEventListener("keydown", (ev) => {
        if (ev.key === "ArrowDown") {
          ev.preventDefault();
          if (state.cmdItems.length) {
            state.cmdIndex = (state.cmdIndex + 1) % state.cmdItems.length;
            renderCmdItems(cmdInput.value);
          }
        } else if (ev.key === "ArrowUp") {
          ev.preventDefault();
          if (state.cmdItems.length) {
            state.cmdIndex = (state.cmdIndex - 1 + state.cmdItems.length) % state.cmdItems.length;
            renderCmdItems(cmdInput.value);
          }
        } else if (ev.key === "Enter") {
          ev.preventDefault();
          runCmdItem(state.cmdItems[state.cmdIndex], ev.shiftKey);
        }
      });

      /* ---------- Sidebar ---------- */

      function doctorIssues(doc) {
        if (!doc) return 0;
        return (doc.broken_links || []).length + (doc.secret_findings || []).length +
          (doc.missing_ignores || []).length + (doc.tracked_sensitive || []).length +
          (doc.remote_visibility && doc.remote_visibility !== "PRIVATE" ? 1 : 0);
      }

      function renderSidebar(snap) {
        const s = snap.summary;
        $("vault-name").textContent = snap.vault_name;
        $("count-projects").textContent = String(s.project_count);
        $("count-decisions").textContent = String(s.decision_count);
        $("count-inbox").textContent = String(s.inbox_count);
        $("count-graph").textContent = String(s.edge_count || 0);
        $("count-notes").textContent = String(s.note_count);

        const issues = doctorIssues(snap.doctor);
        const dc = $("count-doctor");
        dc.textContent = issues ? String(issues) : "ok";
        dc.classList.toggle("err", issues > 0);

        const health = $("side-health");
        clear(health);
        health.appendChild(el("span", "dot " + (issues ? "err" : "ok")));
        health.appendChild(el("span", "", issues ? issues + (issues === 1 ? " issue" : " issues") : "Healthy"));

        $("side-git").textContent = STATIC
          ? "static snapshot"
          : s.branch
            ? s.branch + " @ " + (s.head || "init") + (s.uncommitted ? " · " + s.uncommitted + " changed" : " · clean")
            : "not a git repo";
        $("side-git").title = "Generated " + snap.generated_at;
      }

      /* ---------- Circular SVG Progress Ring helper ---------- */

      function buildProgressRing(percent, size, cls) {
        const r = (size - 8) / 2;
        const c = size / 2;
        const circ = 2 * Math.PI * r;
        const clamped = Math.max(0, Math.min(100, Number(percent) || 0));
        const dash = (clamped / 100) * circ;
        const svg = svgEl("svg", { class: cls || "proj-ring", viewBox: "0 0 " + size + " " + size, "aria-hidden": "true" });
        svg.appendChild(svgEl("circle", { class: "proj-ring-track", cx: String(c), cy: String(c), r: r.toFixed(1) }));
        if (clamped > 0) {
          svg.appendChild(svgEl("circle", {
            class: "proj-ring-arc" + (clamped >= 100 ? " done" : ""),
            cx: String(c),
            cy: String(c),
            r: r.toFixed(1),
            "stroke-dasharray": dash.toFixed(2) + " " + circ.toFixed(2),
            transform: "rotate(-90 " + c + " " + c + ")",
          }));
        }
        const t = svgEl("text", { class: "proj-ring-txt", x: String(c), y: String(c) });
        t.textContent = Math.round(clamped) + "%";
        svg.appendChild(t);
        return svg;
      }

      function buildHelmGauge(percent) {
        const size = 72;
        const c = 36;
        const rOuter = 33;
        const rArc = 26;
        const circ = 2 * Math.PI * rArc;
        const clamped = Math.max(0, Math.min(100, Number(percent) || 0));
        const dash = (clamped / 100) * circ;
        const svg = svgEl("svg", { class: "helm-gauge", viewBox: "0 0 72 72", "aria-hidden": "true" });
        svg.appendChild(svgEl("circle", { cx: String(c), cy: String(c), r: String(rOuter), fill: "none", stroke: "var(--line-strong)", "stroke-width": "1.2", "stroke-dasharray": "3 4" }));
        svg.appendChild(svgEl("circle", { cx: String(c), cy: String(c), r: String(rArc), fill: "none", stroke: "var(--surface-3)", "stroke-width": "5" }));
        if (clamped > 0) {
          svg.appendChild(svgEl("circle", {
            cx: String(c),
            cy: String(c),
            r: String(rArc),
            fill: "none",
            stroke: clamped >= 100 ? "var(--ok)" : "var(--accent)",
            "stroke-width": "5",
            "stroke-linecap": "round",
            "stroke-dasharray": dash.toFixed(2) + " " + circ.toFixed(2),
            transform: "rotate(-90 36 36)",
          }));
        }
        const txt = svgEl("text", { x: "36", y: "36", fill: "var(--ink)", "font-family": "var(--font-mono)", "font-size": "13", "font-weight": "600", "text-anchor": "middle", "dominant-baseline": "central" });
        txt.textContent = Math.round(clamped) + "%";
        svg.appendChild(txt);
        return svg;
      }

      /* ---------- Overview ---------- */

      function renderCommandStrip(snap) {
        const s = snap.summary;
        const helm = $("ov-helm");
        clear(helm);
        const totalPct = pct(s.milestones_done, s.milestones_total);
        helm.appendChild(buildHelmGauge(totalPct));

        const body = el("div", "helm-hero-body");
        const top = el("div", "helm-hero-top");
        const left = el("div");
        left.appendChild(el("p", "helm-kicker", "Milestones completed across " + s.project_count + (s.project_count === 1 ? " project hub" : " project hubs")));
        const fig = el("p", "helm-figure", String(s.milestones_done));
        fig.appendChild(el("span", "of", " / " + s.milestones_total));
        left.appendChild(fig);
        top.appendChild(left);
        body.appendChild(top);

        const confirmed = snap.decisions.filter((d) => d.status.includes("confirm")).length;
        const kpis = el("div", "helm-kpis");
        [
          [confirmed, "confirmed " + (confirmed === 1 ? "decision" : "decisions")],
          [s.inbox_count, s.inbox_count === 1 ? "note in inbox" : "notes in inbox"],
          [s.agents_in_sync + "/" + s.agents_total, "agent configs synced"],
        ].forEach((pair) => {
          const item = el("div", "kpi-item");
          item.appendChild(el("span", "kpi-num", String(pair[0])));
          item.appendChild(el("span", "", pair[1]));
          kpis.appendChild(item);
        });
        body.appendChild(kpis);
        helm.appendChild(body);

        const comp = $("ov-comp");
        clear(comp);
        const cTop = el("div", "comp-top");
        cTop.appendChild(el("h2", "card-title", "Vault composition"));
        cTop.appendChild(el("span", "card-meta", s.note_count + " notes · " + (s.edge_count || 0) + " links"));
        comp.appendChild(cTop);

        const counts = Object.assign({}, s.folder_counts || {});
        if (!Object.keys(counts).length) {
          (snap.notes || []).forEach((n) => { counts[n.folder] = (counts[n.folder] || 0) + 1; });
        }
        const folders = Object.keys(counts).filter((f) => counts[f] > 0).sort((a, b) => {
          const ia = FOLDER_ORDER.indexOf(a);
          const ib = FOLDER_ORDER.indexOf(b);
          if (ia !== -1 && ib !== -1) return ia - ib;
          if (ia !== -1) return -1;
          if (ib !== -1) return 1;
          return counts[b] - counts[a];
        });

        const bar = el("div", "comp-bar");
        const leg = el("div", "comp-legend");
        const totalNotes = Math.max(1, s.note_count);

        folders.forEach((f) => {
          const c = counts[f];
          const seg = el("button", "comp-seg " + folderKey(f));
          seg.type = "button";
          seg.style.flexGrow = String(c);
          seg.title = f + ": " + c + (c === 1 ? " note" : " notes");
          seg.setAttribute("aria-label", "View " + f + " (" + c + ")");
          seg.addEventListener("click", () => jumpToFolder(f));
          bar.appendChild(seg);

          const item = btn("comp-item", "", () => jumpToFolder(f));
          item.appendChild(fdot(f));
          item.appendChild(el("span", "", f));
          item.appendChild(el("span", "num", String(c)));
          leg.appendChild(item);
        });

        comp.appendChild(bar);
        comp.appendChild(leg);
      }

      function jumpToFolder(f) {
        if (f === "Projects") { setView("projects"); return; }
        if (f === "Decisions") { setView("decisions"); return; }
        if (f === "Inbox") { setView("inbox"); return; }
        setView("notes");
        $("search-input").value = f.toLowerCase();
        onSearch();
      }

      function projectRow(p) {
        const li = el("li", "proj-row");
        li.appendChild(buildProgressRing(p.percent, 44));

        const main = el("div", "proj-main");
        const head = el("div", "proj-head");
        head.appendChild(btn("row-link", p.name, () => openNote(p.path)));
        const st = el("span", "status");
        st.appendChild(el("span", "dot " + statusDot(p.status)));
        st.appendChild(el("span", "", p.status));
        head.appendChild(st);
        main.appendChild(head);

        if (p.objective) {
          const objEl = el("p", "proj-obj");
          appendInline(objEl, p.objective);
          main.appendChild(objEl);
        }

        if (p.next_step && p.next_step !== "None") {
          const next = el("p", "proj-next");
          next.appendChild(el("span", "proj-next-label", "Next:"));
          appendInline(next, p.next_step);
          main.appendChild(next);
        }

        const pills = [];
        if (p.decision_count) pills.push(p.decision_count + (p.decision_count === 1 ? " decision" : " decisions"));
        if (p.runbook_count) pills.push(p.runbook_count + (p.runbook_count === 1 ? " runbook" : " runbooks"));
        if (p.link_count) pills.push(p.link_count + (p.link_count === 1 ? " link" : " links"));
        if (pills.length) {
          main.appendChild(el("div", "proj-pills", pills.join(" · ")));
        }
        li.appendChild(main);

        const side = el("div", "proj-side");
        side.appendChild(el("span", "proj-frac", p.done + " / " + p.total));
        side.appendChild(btn("btn sm subtle", "Graph", () => focusInGraph(p.path, false)));
        li.appendChild(side);

        return li;
      }

      function miniRow(opts) {
        const li = el("li", "mini-row");
        if (opts.folder) li.appendChild(fdot(opts.folder));
        const main = el("div", "mini-main");
        main.appendChild(btn("row-link", cleanTitle(opts.title), opts.onClick));
        if (opts.sub) main.appendChild(el("span", "muted", opts.sub));
        li.appendChild(main);
        if (opts.meta && opts.meta !== "unknown") li.appendChild(el("span", "mini-meta", opts.meta));
        return li;
      }

      function healthRows(snap) {
        const doc = snap.doctor || {};
        const s = snap.summary;
        const rows = [];
        const broken = (doc.broken_links || []).length;
        const secrets = (doc.secret_findings || []).length;
        const ignores = (doc.missing_ignores || []).length;
        rows.push(["Wiki-links", broken ? broken + " broken" : "all resolve", broken ? "err" : "ok"]);
        rows.push(["Secret scan", secrets ? secrets + " found" : "clean", secrets ? "err" : "ok"]);
        rows.push([".gitignore", ignores ? ignores + " rules missing" : "rules present", ignores ? "err" : "ok"]);
        if (s.branch) {
          rows.push(["Git", s.uncommitted ? s.uncommitted + " uncommitted" : "clean", s.uncommitted ? "warn" : "ok"]);
        } else if (!STATIC) {
          rows.push(["Git", "not a repo", "warn"]);
        }
        rows.push(["Agent files", s.agents_in_sync + "/" + s.agents_total + " synced", s.agents_in_sync === s.agents_total ? "ok" : "warn"]);
        if (doc.remote_repo) {
          const vis = doc.remote_visibility || "unverified";
          rows.push(["GitHub backup", vis.toLowerCase(), vis === "PRIVATE" ? "ok" : "err"]);
        }
        return rows;
      }

      function checkRow(label, value, cls) {
        const li = el("li", "check-row");
        li.appendChild(el("span", "dot " + cls));
        li.appendChild(el("span", "check-label", label));
        li.appendChild(el("span", "check-val " + cls, value));
        return li;
      }

      function renderOverview(snap) {
        renderCommandStrip(snap);

        const projects = $("ov-projects");
        clear(projects);
        const rows = snap.projects.filter((p) => matchesQuery([p.name, p.status, p.next_step, p.objective || ""]));
        if (!rows.length) projects.appendChild(emptyItem("li", state.query ? "No projects match filter" : "No project hubs in 10 Projects/ yet"));
        rows.forEach((p) => projects.appendChild(projectRow(p)));

        const decs = $("ov-decisions");
        clear(decs);
        const recentDecs = snap.decisions.slice().sort((a, b) => (b.date_ts || 0) - (a.date_ts || 0)).slice(0, 4);
        if (!recentDecs.length) decs.appendChild(emptyItem("li", "No decisions recorded"));
        recentDecs.forEach((d) => decs.appendChild(miniRow({ folder: "Decisions", title: d.title, sub: d.status, meta: d.date, onClick: () => openNote(d.path) })));

        const recent = $("ov-recent");
        clear(recent);
        const recentNotes = snap.notes.filter((n) => n.folder !== "Agents").slice().sort((a, b) => (b.modified_ts || 0) - (a.modified_ts || 0)).slice(0, 5);
        recentNotes.forEach((n) => recent.appendChild(miniRow({ folder: n.folder, title: n.title, meta: n.modified || "", onClick: () => openNote(n.path) })));
        if (!recentNotes.length) recent.appendChild(emptyItem("li", "No notes yet"));

        const health = $("ov-health");
        clear(health);
        healthRows(snap).forEach((r) => health.appendChild(checkRow(r[0], r[1], r[2])));

        const inbox = $("ov-inbox");
        clear(inbox);
        snap.inbox.slice(0, 4).forEach((n) => inbox.appendChild(miniRow({ folder: "Inbox", title: n.title, meta: String(n.captured || "").split(",")[0], onClick: () => openNote(n.path) })));
        if (!snap.inbox.length) inbox.appendChild(emptyItem("li", "Inbox is clear"));

        renderMiniMap();
      }

      /* ---------- Dual-Engine Knowledge Graph Layouts (Orbital Helm & Force) ---------- */

      function nodeRadius(n) {
        if (n.missing) return 5.5;
        const d = n.in_degree + n.out_degree;
        if (n.folder === "Projects") return Math.min(18, 10.5 + Math.sqrt(d) * 1.8);
        if (n.folder === "Root") return Math.min(14, 7.5 + Math.sqrt(d) * 1.6);
        return Math.min(14, 5.5 + Math.sqrt(d) * 2.1);
      }

      function outerRadius(n) {
        const r = nodeRadius(n);
        if (n.folder === "Projects") return r + 4.5;
        if (n.folder === "Root") return r + 3;
        return r + 1.5;
      }

      function computeOrbitalPositions(nodes, edges) {
        const map = new Map();
        if (!nodes.length) return { map: map, rings: [] };

        const adj = new Map();
        nodes.forEach((n) => adj.set(n.id, []));
        edges.forEach((e) => {
          if (adj.has(e.source) && adj.has(e.target)) {
            adj.get(e.source).push(e.target);
            adj.get(e.target).push(e.source);
          }
        });

        const projects = nodes.filter((n) => n.folder === "Projects")
          .sort((a, b) => (b.in_degree + b.out_degree) - (a.in_degree + a.out_degree) || a.label.localeCompare(b.label));
        const midNotes = nodes.filter((n) => (n.folder === "Decisions" || n.folder === "Runbooks") && (n.in_degree + n.out_degree > 0));
        const outerConnected = nodes.filter((n) => n.folder !== "Projects" && n.folder !== "Decisions" && n.folder !== "Runbooks" && (n.in_degree + n.out_degree > 0));
        const unlinked = nodes.filter((n) => n.folder !== "Projects" && (n.in_degree + n.out_degree === 0));

        const angles = new Map();

        // 1. Inner helm ring: Projects (offset from 12 o'clock so ring captions stay clear)
        const rInner = projects.length <= 1 ? 0 : Math.max(82, Math.min(124, projects.length * 28));
        const innerOffset = projects.length <= 1 ? 0 : -Math.PI / 2 + Math.PI / projects.length;
        projects.forEach((n, idx) => {
          const ang = innerOffset + (idx / Math.max(1, projects.length)) * Math.PI * 2;
          angles.set(n.id, ang);
          map.set(n.id, { x: Math.cos(ang) * rInner, y: Math.sin(ang) * rInner });
        });

        function placeRing(group, radius, startOffset) {
          if (!group.length) return;
          const scored = group.map((n, idx) => {
            let sx = 0, sy = 0, hits = 0;
            for (const nb of adj.get(n.id) || []) {
              if (angles.has(nb)) {
                sx += Math.cos(angles.get(nb));
                sy += Math.sin(angles.get(nb));
                hits++;
              }
            }
            const fallback = startOffset + (idx / group.length) * Math.PI * 2;
            const pref = hits ? Math.atan2(sy, sx) : fallback;
            return { n: n, pref: pref };
          });

          scored.sort((a, b) => a.pref - b.pref);

          // Proper circular mean offset + bounded neighbor pull guarantees zero node overlap
          const nCount = scored.length;
          const minStep = (Math.PI * 2) / Math.max(nCount, 1);
          let sumSin = 0, sumCos = 0;
          scored.forEach((item, i) => {
            const delta = item.pref - i * minStep;
            sumSin += Math.sin(delta);
            sumCos += Math.cos(delta);
          });
          const meanOffset = Math.atan2(sumSin, sumCos);
          const maxShift = minStep * 0.28;

          scored.forEach((item, i) => {
            const uniform = meanOffset + i * minStep;
            const rawDiff = Math.atan2(Math.sin(item.pref - uniform), Math.cos(item.pref - uniform));
            const clampedDiff = Math.max(-maxShift, Math.min(maxShift, rawDiff * 0.45));
            const ang = uniform + clampedDiff;
            angles.set(item.n.id, ang);
            map.set(item.n.id, { x: Math.cos(ang) * radius, y: Math.sin(ang) * radius });
          });
        }

        const rMid = rInner + (projects.length <= 1 ? 128 : 112);
        placeRing(midNotes, rMid, -Math.PI / 3);

        const rOuter = (midNotes.length ? rMid : rInner) + 104;
        placeRing(outerConnected, rOuter, -Math.PI / 6);

        if (unlinked.length) {
          const rDock = (outerConnected.length ? rOuter : midNotes.length ? rMid : rInner) + 88;
          unlinked.forEach((n, i) => {
            const span = Math.min(Math.PI * 1.4, unlinked.length * 0.28);
            const ang = Math.PI / 2 - span / 2 + (unlinked.length === 1 ? span / 2 : (i / (unlinked.length - 1)) * span);
            map.set(n.id, { x: Math.cos(ang) * rDock, y: Math.sin(ang) * rDock });
          });
        }

        return { map: map, rings: [rInner, midNotes.length ? rMid : 0, outerConnected.length ? rOuter : 0].filter((r) => r > 10) };
      }

      function computeForcePositions(nodes, edges) {
        const folders = Array.from(new Set(nodes.map((n) => n.folder))).sort((a, b) => {
          if (a === "Projects") return -1;
          if (b === "Projects") return 1;
          return a.localeCompare(b);
        });
        const anchors = new Map();
        const hasCenter = folders[0] === "Projects";
        const ringCount = folders.length - (hasCenter ? 1 : 0);
        folders.forEach((f, i) => {
          if (hasCenter && i === 0) { anchors.set(f, { x: 0, y: 0 }); return; }
          const k = hasCenter ? i - 1 : i;
          const a = -Math.PI / 2 + (k / Math.max(1, ringCount)) * Math.PI * 2;
          const r = f === "Missing" ? 230 : 155;
          anchors.set(f, { x: Math.cos(a) * r, y: Math.sin(a) * r });
        });

        const simNodes = nodes.map((n, i) => {
          const existing = state.posForce.get(n.id);
          const an = anchors.get(n.folder) || { x: 0, y: 0 };
          const ang = i * 2.39996;
          const r = 20 + Math.sqrt(i + 1) * 14;
          const p = existing
            ? { x: existing.x, y: existing.y, vx: 0, vy: 0 }
            : { x: an.x + Math.cos(ang) * r, y: an.y + Math.sin(ang) * r, vx: 0, vy: 0 };
          return { n: n, p: p, r: outerRadius(n), w: Math.min(82, cleanTitle(n.label).length * 3.3 + 8), deg: n.in_degree + n.out_degree };
        });

        const byId = new Map(simNodes.map((s) => [s.n.id, s]));
        const simEdges = edges.map((e) => ({ s: byId.get(e.source), t: byId.get(e.target) })).filter((l) => l.s && l.t);
        const unlinked = simNodes.filter((s) => s.deg === 0);

        let alpha = 1;
        for (let step = 0; step < 260; step++) {
          for (let i = 0; i < simNodes.length; i++) {
            const a = simNodes[i];
            if (a.deg === 0) continue;
            for (let j = i + 1; j < simNodes.length; j++) {
              const b = simNodes[j];
              if (b.deg === 0) continue;
              let dx = a.p.x - b.p.x;
              let dy = a.p.y - b.p.y;
              let d2 = dx * dx + dy * dy;
              if (d2 < 0.01) { dx = 0.5; dy = -0.3; d2 = 0.34; }
              if (d2 > 220000) continue;
              const d = Math.sqrt(d2);
              let f = (4400 * alpha) / d2;
              const minD = a.r + b.r + 30;
              if (d < minD) f += (minD - d) * 0.32;
              let fx = (dx / d) * f;
              let fy = (dy / d) * f;
              const ox = a.w + b.w - Math.abs(dx);
              const oy = a.r + b.r + 24 - Math.abs(dy);
              if (ox > 0 && oy > 0) {
                if (ox < oy * 2.4) fx += Math.sign(dx || 1) * ox * 0.06;
                else fy += Math.sign(dy || 1) * oy * 0.06;
              }
              a.p.vx += fx; a.p.vy += fy;
              b.p.vx -= fx; b.p.vy -= fy;
            }
          }
          for (const l of simEdges) {
            const dx = l.t.p.x - l.s.p.x;
            const dy = l.t.p.y - l.s.p.y;
            const d = Math.sqrt(dx * dx + dy * dy) || 1;
            const len = 88 + l.s.r + l.t.r;
            const f = (d - len) * 0.045 * alpha;
            const fx = (dx / d) * f;
            const fy = (dy / d) * f;
            l.s.p.vx += fx; l.s.p.vy += fy;
            l.t.p.vx -= fx; l.t.p.vy -= fy;
          }
          for (const s of simNodes) {
            if (s.deg === 0) continue;
            const an = anchors.get(s.n.folder) || { x: 0, y: 0 };
            s.p.vx += ((an.x - s.p.x) * 0.007 - s.p.x * 0.002) * alpha;
            s.p.vy += ((an.y - s.p.y) * 0.007 - s.p.y * 0.002) * alpha;
            s.p.vx *= 0.58;
            s.p.vy *= 0.58;
            const sp = Math.hypot(s.p.vx, s.p.vy);
            if (sp > 22) { s.p.vx *= 22 / sp; s.p.vy *= 22 / sp; }
            s.p.x += s.p.vx;
            s.p.y += s.p.vy;
          }
          alpha *= 0.982;
        }

        // Park unlinked notes cleanly on a bottom dock arc outside the connected cluster
        let maxR = 160;
        simNodes.forEach((s) => {
          if (s.deg > 0) maxR = Math.max(maxR, Math.hypot(s.p.x, s.p.y) + 64);
        });
        unlinked.forEach((s, i) => {
          const span = Math.min(Math.PI * 1.2, unlinked.length * 0.25);
          const ang = Math.PI / 2 - span / 2 + (unlinked.length === 1 ? span / 2 : (i / (unlinked.length - 1)) * span);
          s.p.x = Math.cos(ang) * maxR;
          s.p.y = Math.sin(ang) * maxR;
        });

        const out = new Map();
        simNodes.forEach((s) => {
          const pt = { x: s.p.x, y: s.p.y };
          state.posForce.set(s.n.id, pt);
          out.set(s.n.id, pt);
        });
        return out;
      }

      /* ---------- Overview Constellation Mini-Map ---------- */

      function renderMiniMap() {
        const svg = $("ov-map");
        clear(svg);
        const fullGraph = state.snap.graph || { nodes: [], edges: [] };
        const meta = $("ov-map-meta");
        if (!fullGraph.nodes.length) { meta.textContent = "No notes to map yet"; return; }

        // Focus mini-map on connected notes (or all notes if none are connected yet)
        const connected = fullGraph.nodes.filter((n) => n.in_degree + n.out_degree > 0 || n.folder === "Projects");
        const mapNodes = connected.length ? connected : fullGraph.nodes;
        const idSet = new Set(mapNodes.map((n) => n.id));
        const mapEdges = fullGraph.edges.filter((e) => idSet.has(e.source) && idSet.has(e.target));

        const orb = computeOrbitalPositions(mapNodes, mapEdges);
        const pos = orb.map;

        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const n of mapNodes) {
          const p = pos.get(n.id);
          if (!p) continue;
          const r = outerRadius(n);
          x0 = Math.min(x0, p.x - r - 28);
          x1 = Math.max(x1, p.x + r + 28);
          y0 = Math.min(y0, p.y - r - 18);
          y1 = Math.max(y1, p.y + r + 26);
        }
        if (!isFinite(x0)) { x0 = -120; y0 = -120; x1 = 120; y1 = 120; }

        const pad = 22;
        const w = x1 - x0 + pad * 2;
        const h = y1 - y0 + pad * 2;
        svg.setAttribute("viewBox", [x0 - pad, y0 - pad, w, h].map((v) => v.toFixed(1)).join(" "));
        svg.setAttribute("preserveAspectRatio", "xMidYMid meet");

        orb.rings.forEach((r) => svg.appendChild(svgEl("circle", { class: "mm-ring", cx: "0", cy: "0", r: r.toFixed(1) })));

        for (const e of mapEdges) {
          const a = pos.get(e.source);
          const c = pos.get(e.target);
          if (!a || !c) continue;
          svg.appendChild(svgEl("path", { class: "mm-edge" + (e.broken ? " broken" : ""), d: curvedEdge(a, c, 0, 0) }));
        }

        for (const n of mapNodes) {
          const p = pos.get(n.id);
          if (!p) continue;
          const r = nodeRadius(n) * 0.92;
          if (n.folder === "Projects") {
            svg.appendChild(svgEl("circle", { class: "mm-halo " + folderKey(n.folder), cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: (r + 4).toFixed(1) }));
          }
          svg.appendChild(svgEl("circle", { class: "mm-dot " + folderKey(n.folder), cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: r.toFixed(1) }));
        }

        // Collision-checked labels for top hubs & project hubs
        const fs = Math.max(11, Math.max(w, h) / 34);
        const placed = [];
        const candidates = mapNodes.filter((n) => !n.missing)
          .slice()
          .sort((a, b) => (b.folder === "Projects") - (a.folder === "Projects") || (b.in_degree + b.out_degree) - (a.in_degree + a.out_degree));

        for (const n of candidates) {
          if (placed.length >= 6) break;
          const p = pos.get(n.id);
          if (!p) continue;
          const raw = cleanTitle(n.label);
          const text = raw.length > 20 ? raw.slice(0, 18) + "..." : raw;
          const bw = text.length * fs * 0.56 + 10;
          const bh = fs * 1.35;
          const lx = p.x;
          const ly = p.y + outerRadius(n) + fs * 1.08;
          const box = { x0: lx - bw / 2, x1: lx + bw / 2, y0: ly - bh, y1: ly + 2 };
          if (placed.some((q) => !(box.x1 < q.x0 || box.x0 > q.x1 || box.y1 < q.y0 || box.y0 > q.y1))) continue;
          placed.push(box);
          const t = svgEl("text", {
            class: "mm-label",
            x: lx.toFixed(1),
            y: ly.toFixed(1),
            "font-size": fs.toFixed(1),
            "stroke-width": (fs * 0.28).toFixed(1),
          });
          t.textContent = text;
          svg.appendChild(t);
        }

        const totalNotes = fullGraph.nodes.filter((n) => !n.missing).length;
        const broken = fullGraph.edges.filter((e) => e.broken).length;
        meta.textContent = totalNotes + " notes · " + fullGraph.edges.length + " links" + (broken ? " · " + broken + " broken" : "");
      }

      /* ---------- Full Interactive Knowledge Graph ---------- */

      const graphSvg = $("graph-svg");
      const graphTip = $("graph-tip");

      function graphKey() {
        return [
          state.snap ? state.snap.generated_at : "",
          Array.from(state.graph.hidden).sort().join(","),
          state.graph.orphans,
          state.graph.scope,
          state.graph.scope > 0 ? (state.graph.selected || "") : "",
        ].join("|");
      }

      function computeHopSet(allEdges, rootId, maxHops) {
        const visited = new Set([rootId]);
        let frontier = [rootId];
        for (let h = 0; h < maxHops; h++) {
          const next = [];
          for (const cur of frontier) {
            for (const e of allEdges) {
              if (e.source === cur && !visited.has(e.target)) { visited.add(e.target); next.push(e.target); }
              if (e.target === cur && !visited.has(e.source)) { visited.add(e.source); next.push(e.source); }
            }
          }
          frontier = next;
        }
        return visited;
      }

      function graphData() {
        const g = state.snap.graph || { nodes: [], edges: [] };
        let nodes = g.nodes.filter((n) => !state.graph.hidden.has(n.folder));
        if (!state.graph.orphans) {
          nodes = nodes.filter((n) => n.in_degree + n.out_degree > 0 || n.folder === "Projects" || n.id === state.graph.selected);
        }
        if (state.graph.scope > 0 && state.graph.selected) {
          const keep = computeHopSet(g.edges, state.graph.selected, state.graph.scope);
          nodes = nodes.filter((n) => keep.has(n.id));
        }
        const ids = new Set(nodes.map((n) => n.id));
        const edges = g.edges.filter((e) => ids.has(e.source) && ids.has(e.target));
        return { nodes: nodes, edges: edges };
      }

      function curvedEdge(ps, pt, rs, rt) {
        const dx = pt.x - ps.x;
        const dy = pt.y - ps.y;
        const dist = Math.hypot(dx, dy) || 1;
        const mx = (ps.x + pt.x) / 2 - dy * 0.09;
        const my = (ps.y + pt.y) / 2 + dx * 0.09;

        // Trim start and end to node outer perimeters so directional arrowheads sit cleanly at rim
        const vx0 = mx - ps.x;
        const vy0 = my - ps.y;
        const d0 = Math.hypot(vx0, vy0) || 1;
        const sx = rs > 0 && dist > rs + rt + 6 ? ps.x + (vx0 / d0) * (rs + 1.5) : ps.x;
        const sy = rs > 0 && dist > rs + rt + 6 ? ps.y + (vy0 / d0) * (rs + 1.5) : ps.y;

        const vx1 = pt.x - mx;
        const vy1 = pt.y - my;
        const d1 = Math.hypot(vx1, vy1) || 1;
        const tx = rt > 0 && dist > rs + rt + 6 ? pt.x - (vx1 / d1) * (rt + 3.5) : pt.x;
        const ty = rt > 0 && dist > rs + rt + 6 ? pt.y - (vx1 / d1) * (rt + 3.5) : pt.y;

        return "M" + sx.toFixed(1) + " " + sy.toFixed(1) + "Q" + mx.toFixed(1) + " " + my.toFixed(1) + " " + tx.toFixed(1) + " " + ty.toFixed(1);
      }

      function drawBackdropRings(orbitalMeta) {
        const ringsG = $("graph-rings");
        clear(ringsG);
        if (state.graph.mode === "orbital") {
          const radii = (orbitalMeta && orbitalMeta.rings && orbitalMeta.rings.length) ? orbitalMeta.rings : [96, 210, 315];
          const posValues = orbitalMeta && orbitalMeta.map ? Array.from(orbitalMeta.map.values()) : [];
          const captions = ["Projects", "Decisions & runbooks", "Vault notes"];
          radii.forEach((r, idx) => {
            ringsG.appendChild(svgEl("circle", { cx: "0", cy: "0", r: r.toFixed(1) }));
            for (let k = 0; k < 8; k++) {
              const a = (k / 8) * Math.PI * 2;
              const t0 = r - 4;
              const t1 = r + 4;
              ringsG.appendChild(svgEl("line", {
                x1: (Math.cos(a) * t0).toFixed(1),
                y1: (Math.sin(a) * t0).toFixed(1),
                x2: (Math.cos(a) * t1).toFixed(1),
                y2: (Math.sin(a) * t1).toFixed(1),
              }));
            }
            if (captions[idx]) {
              const blocked = posValues.some((pt) => Math.hypot(pt.x, pt.y + r) < 34);
              if (!blocked) {
                const cap = svgEl("text", { class: "g-ring-caption", x: "0", y: (-r - 6).toFixed(1) });
                cap.textContent = captions[idx];
                ringsG.appendChild(cap);
              }
            }
          });
        } else {
          [150, 290, 430].forEach((r) => ringsG.appendChild(svgEl("circle", { cx: "0", cy: "0", r: String(r) })));
        }
      }

      function positionGraph() {
        for (const item of G.nodeEls.values()) {
          const p = state.posLive.get(item.n.id) || { x: 0, y: 0 };
          item.g.setAttribute("transform", "translate(" + p.x.toFixed(1) + "," + p.y.toFixed(1) + ")");
        }
        for (const item of G.edgeEls) {
          const ps = state.posLive.get(item.s.id) || { x: 0, y: 0 };
          const pt = state.posLive.get(item.t.id) || { x: 0, y: 0 };
          item.el.setAttribute("d", curvedEdge(ps, pt, item.s._or, item.t._or));
        }
      }

      function applyView() {
        const v = state.graph.view;
        $("graph-world").setAttribute("transform", "translate(" + v.x.toFixed(2) + "," + v.y.toFixed(2) + ") scale(" + v.k.toFixed(4) + ")");
        $("g-grid").setAttribute("patternTransform", "translate(" + v.x.toFixed(2) + "," + v.y.toFixed(2) + ") scale(" + v.k.toFixed(4) + ")");
        const fs = 11.5 / v.k;
        for (const item of G.nodeEls.values()) {
          item.t.setAttribute("font-size", fs.toFixed(2));
          item.t.setAttribute("y", (item.n._or + 4 / v.k + fs).toFixed(2));
          item.t.setAttribute("stroke-width", (3.6 / v.k).toFixed(2));
        }
        updateLabels();
      }

      function tweenView(target, ms) {
        const v = state.graph.view;
        if (!ms || reduceMotion) { Object.assign(v, target); applyView(); return; }
        const from = { x: v.x, y: v.y, k: v.k };
        const t0 = performance.now();
        const step = (now) => {
          const t = Math.min(1, (now - t0) / ms);
          const e = 1 - Math.pow(1 - t, 3);
          v.x = from.x + (target.x - from.x) * e;
          v.y = from.y + (target.y - from.y) * e;
          v.k = from.k + (target.k - from.k) * e;
          applyView();
          if (t < 1) requestAnimationFrame(step);
        };
        requestAnimationFrame(step);
      }

      function morphToPositions(targetMap, ms, fitAfter) {
        if (G.morphRaf) { cancelAnimationFrame(G.morphRaf); G.morphRaf = 0; }
        if (!ms || reduceMotion) {
          for (const [id, pt] of targetMap.entries()) state.posLive.set(id, { x: pt.x, y: pt.y });
          positionGraph();
          updateLabels();
          if (fitAfter) fitGraph(false);
          return;
        }
        const startMap = new Map();
        for (const [id, pt] of targetMap.entries()) {
          const cur = state.posLive.get(id) || pt;
          startMap.set(id, { x: cur.x, y: cur.y });
        }
        const t0 = performance.now();
        const step = (now) => {
          const t = Math.min(1, (now - t0) / ms);
          const e = 1 - Math.pow(1 - t, 3);
          for (const [id, goal] of targetMap.entries()) {
            const s = startMap.get(id) || goal;
            state.posLive.set(id, {
              x: s.x + (goal.x - s.x) * e,
              y: s.y + (goal.y - s.y) * e,
            });
          }
          positionGraph();
          if (t < 1) {
            G.morphRaf = requestAnimationFrame(step);
          } else {
            G.morphRaf = 0;
            updateLabels();
            if (fitAfter) fitGraph(true);
          }
        };
        G.morphRaf = requestAnimationFrame(step);
      }

      function fitGraph(animate) {
        const r = graphSvg.getBoundingClientRect();
        if (!r.width || !G.nodes.length) return;
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const n of G.nodes) {
          const p = state.posLive.get(n.id);
          if (!p) continue;
          x0 = Math.min(x0, p.x - n._or - 28);
          x1 = Math.max(x1, p.x + n._or + 28);
          y0 = Math.min(y0, p.y - n._or - 22);
          y1 = Math.max(y1, p.y + n._or + 28);
        }
        if (!isFinite(x0)) return;
        const padX = 52;
        const padTop = 36;
        const padBottom = 46;
        const k = Math.max(0.28, Math.min(1.65, Math.min((r.width - padX * 2) / Math.max(1, x1 - x0), (r.height - padTop - padBottom) / Math.max(1, y1 - y0))));
        const target = {
          k: k,
          x: r.width / 2 - ((x0 + x1) / 2) * k,
          y: padTop + (r.height - padTop - padBottom) / 2 - ((y0 + y1) / 2) * k,
        };
        state.graph.fitted = true;
        tweenView(target, animate ? 340 : 0);
      }

      function zoomPoint(mx, my, factor) {
        const v = state.graph.view;
        const k2 = Math.max(0.25, Math.min(3.4, v.k * factor));
        const ratio = k2 / v.k;
        v.x = mx - (mx - v.x) * ratio;
        v.y = my - (my - v.y) * ratio;
        v.k = k2;
        applyView();
      }

      function centerOn(id) {
        const item = G.nodeEls.get(id);
        if (!item) return;
        const r = graphSvg.getBoundingClientRect();
        const p = state.posLive.get(id);
        if (!p) return;
        const k = Math.max(state.graph.view.k, 1.12);
        tweenView({ k: k, x: r.width / 2 - p.x * k, y: r.height / 2 - p.y * k }, 320);
      }

      function toWorld(e) {
        const r = graphSvg.getBoundingClientRect();
        const v = state.graph.view;
        return { x: (e.clientX - r.left - v.x) / v.k, y: (e.clientY - r.top - v.y) / v.k };
      }

      function updateHoverTip(node) {
        if (!node) {
          graphTip.classList.remove("visible");
          return;
        }
        clear(graphTip);
        const kicker = el("div", "tip-kicker");
        kicker.appendChild(fdot(node.folder));
        let kText = folderName(node.folder);
        if (node.folder === "Projects" && node.percent !== undefined) kText += " · " + Math.round(node.percent) + "% done";
        else if (node.status) kText += " · " + node.status;
        kicker.appendChild(el("span", "", kText));
        graphTip.appendChild(kicker);
        graphTip.appendChild(el("div", "tip-title", cleanTitle(node.label)));
        graphTip.appendChild(el("div", "tip-meta", node.out_degree + " outgoing · " + node.in_degree + " backlinks"));
        graphTip.classList.add("visible");
      }

      function attachNodeEvents(g, n) {
        g.addEventListener("pointerenter", () => {
          state.graph.hover = n.id;
          updateHoverTip(n);
          applyHighlight();
        });
        g.addEventListener("pointerleave", () => {
          if (state.graph.hover === n.id) {
            state.graph.hover = null;
            updateHoverTip(null);
            applyHighlight();
          }
        });
        g.addEventListener("dblclick", (e) => {
          e.preventDefault();
          selectNode(n.id, false);
          if (n.path) openNote(n.path);
        });
        g.addEventListener("keydown", (e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            if (e.key === "Enter" && state.graph.selected === n.id && n.path) openNote(n.path);
            else selectNode(n.id, false);
          }
        });
        g.addEventListener("pointerdown", (e) => {
          if (e.button !== 0) return;
          e.stopPropagation();
          if (G.morphRaf) { cancelAnimationFrame(G.morphRaf); G.morphRaf = 0; }
          const cur = state.posLive.get(n.id) || { x: 0, y: 0 };
          const start = toWorld(e);
          const ox = cur.x;
          const oy = cur.y;
          let moved = false;
          const move = (ev) => {
            const w = toWorld(ev);
            const dx = w.x - start.x;
            const dy = w.y - start.y;
            if (!moved && Math.hypot(dx, dy) * state.graph.view.k < 4) return;
            moved = true;
            state.graph.touched = true;
            const nx = ox + dx;
            const ny = oy + dy;
            state.posLive.set(n.id, { x: nx, y: ny });
            if (state.graph.mode === "force") state.posForce.set(n.id, { x: nx, y: ny });
            else state.posOrbital.set(n.id, { x: nx, y: ny });
            positionGraph();
            updateLabels();
          };
          const up = () => {
            window.removeEventListener("pointermove", move);
            window.removeEventListener("pointerup", up);
            window.removeEventListener("pointercancel", up);
            if (!moved) selectNode(state.graph.selected === n.id ? null : n.id, false);
          };
          window.addEventListener("pointermove", move);
          window.addEventListener("pointerup", up);
          window.addEventListener("pointercancel", up);
        });
      }

      graphSvg.addEventListener("pointerdown", (e) => {
        if (e.button !== 0 || e.target.closest(".g-node")) return;
        const v = state.graph.view;
        const sx = e.clientX;
        const sy = e.clientY;
        const ox = v.x;
        const oy = v.y;
        let moved = false;
        graphSvg.classList.add("panning");
        const move = (ev) => {
          const dx = ev.clientX - sx;
          const dy = ev.clientY - sy;
          if (Math.abs(dx) + Math.abs(dy) > 3) { moved = true; state.graph.touched = true; }
          v.x = ox + dx;
          v.y = oy + dy;
          applyView();
        };
        const up = () => {
          graphSvg.classList.remove("panning");
          window.removeEventListener("pointermove", move);
          window.removeEventListener("pointerup", up);
          window.removeEventListener("pointercancel", up);
          if (!moved && state.graph.selected) selectNode(null, false);
        };
        window.addEventListener("pointermove", move);
        window.addEventListener("pointerup", up);
        window.addEventListener("pointercancel", up);
      });

      graphSvg.addEventListener("wheel", (e) => {
        e.preventDefault();
        state.graph.touched = true;
        const r = graphSvg.getBoundingClientRect();
        zoomPoint(e.clientX - r.left, e.clientY - r.top, Math.exp(-e.deltaY * 0.0016));
      }, { passive: false });

      function buildNodeSvg(n) {
        const isProj = n.folder === "Projects";
        const isDec = n.folder === "Decisions";
        const isRoot = n.folder === "Root";
        const g = svgEl("g", {
          class: "g-node " + folderKey(n.folder) + (n.missing ? " missing" : "") + (isProj ? " is-project" : ""),
          tabindex: "0",
          role: "button",
          "aria-label": n.label + (n.missing ? ", missing note" : ", " + n.folder),
        });

        const r = n._r;
        const selR = n._or + 4.5;
        g.appendChild(svgEl("circle", { class: "g-select-ring", r: selR.toFixed(1) }));

        if (isProj) {
          const arcR = r + 3.6;
          const circ = 2 * Math.PI * arcR;
          const p = Math.max(0, Math.min(100, Number(n.percent) || 0));
          const dash = (p / 100) * circ;
          g.appendChild(svgEl("circle", { class: "g-hub-track", r: arcR.toFixed(1) }));
          if (p > 0) {
            g.appendChild(svgEl("circle", {
              class: "g-hub-arc",
              r: arcR.toFixed(1),
              "stroke-dasharray": dash.toFixed(2) + " " + circ.toFixed(2),
              transform: "rotate(-90)",
            }));
          }
        } else if (isRoot) {
          g.appendChild(svgEl("circle", { class: "g-root-halo", r: (r + 2.6).toFixed(1) }));
        }

        g.appendChild(svgEl("circle", { class: "g-dot", r: r.toFixed(1) }));

        if (isDec) {
          const st = String(n.status || "").toLowerCase();
          if (st.includes("propos")) {
            g.appendChild(svgEl("circle", { class: "g-pip", r: (r * 0.42).toFixed(1) }));
          } else if (st.includes("confirm")) {
            g.appendChild(svgEl("circle", { class: "g-pip", r: "2" }));
          }
        }

        const label = svgEl("text", { class: "g-label" });
        const shown = cleanTitle(n.label);
        label.textContent = shown.length > 28 ? shown.slice(0, 26) + "..." : shown;
        g.appendChild(label);
        return { g: g, label: label };
      }

      function buildGraph(animateMorph) {
        const edgesG = $("graph-edges");
        const nodesG = $("graph-nodes");
        clear(edgesG);
        clear(nodesG);
        G.key = graphKey();

        const data = graphData();
        data.nodes.forEach((n) => {
          n._r = nodeRadius(n);
          n._or = outerRadius(n);
          n._deg = n.in_degree + n.out_degree;
        });

        G.nodes = data.nodes;
        G.edges = data.edges;

        const orbitalMeta = computeOrbitalPositions(data.nodes, data.edges);
        state.posOrbital = orbitalMeta.map;
        const forceMap = computeForcePositions(data.nodes, data.edges);

        const activeMap = state.graph.mode === "orbital" ? state.posOrbital : forceMap;
        drawBackdropRings(orbitalMeta);

        const byId = new Map(data.nodes.map((n) => [n.id, n]));
        G.edgeEls = data.edges.map((e) => {
          const s = byId.get(e.source);
          const t = byId.get(e.target);
          if (!s || !t) return null;
          const path = svgEl("path", {
            class: "g-edge" + (e.broken ? " broken" : ""),
            "marker-end": e.broken ? "url(#arrow-broken)" : "url(#arrow-base)",
          });
          edgesG.appendChild(path);
          return { e: e, s: s, t: t, el: path };
        }).filter(Boolean);

        G.nodeEls = new Map();
        for (const n of data.nodes) {
          if (!state.posLive.has(n.id) || !animateMorph) {
            const initPt = activeMap.get(n.id) || { x: 0, y: 0 };
            state.posLive.set(n.id, { x: initPt.x, y: initPt.y });
          }
          const built = buildNodeSvg(n);
          attachNodeEvents(built.g, n);
          nodesG.appendChild(built.g);
          G.nodeEls.set(n.id, { g: built.g, n: n, t: built.label });
        }

        renderLegend();
        renderGraphStats(data);
        renderGraphTable(data);
        syncScopeButtons();

        if (animateMorph) {
          applyHighlight();
          morphToPositions(activeMap, 380, !state.graph.touched);
        } else {
          positionGraph();
          applyHighlight();
          if (!state.graph.fitted) fitGraph(false);
          else applyView();
        }
        renderInspector();
      }

      function enterGraph() {
        if (!state.snap) return;
        requestAnimationFrame(() => {
          if (G.key !== graphKey()) buildGraph(false);
          else {
            applyHighlight();
            if (!state.graph.fitted) fitGraph(false);
          }
        });
      }

      function applyHighlight() {
        const gs = state.graph;
        const focus = gs.hover || gs.selected;
        const neigh = new Set();
        const outSet = new Set();
        const inSet = new Set();

        if (focus) {
          neigh.add(focus);
          for (const item of G.edgeEls) {
            if (item.s.id === focus) { neigh.add(item.t.id); outSet.add(item); }
            if (item.t.id === focus) { neigh.add(item.s.id); inSet.add(item); }
          }
        }

        const matches = new Set();
        if (state.query) {
          for (const item of G.nodeEls.values()) {
            if (matchesQuery([item.n.label, item.n.path || "", item.n.folder])) matches.add(item.n.id);
          }
        }

        for (const item of G.nodeEls.values()) {
          const id = item.n.id;
          const dim = focus ? !neigh.has(id) : (state.query ? !matches.has(id) : false);
          item.g.classList.toggle("dim", dim);
          item.g.classList.toggle("selected", gs.selected === id);
          item.g.classList.toggle("focus", focus === id);
          item.g.classList.toggle("match", Boolean(state.query) && matches.has(id));
        }

        for (const item of G.edgeEls) {
          const isOut = outSet.has(item);
          const isIn = inSet.has(item);
          item.el.classList.toggle("active-out", isOut);
          item.el.classList.toggle("active-in", !isOut && isIn);
          item.el.classList.toggle("dim", focus ? !(isOut || isIn) : (state.query ? !(matches.has(item.s.id) && matches.has(item.t.id)) : false));
          if (item.e.broken) {
            item.el.setAttribute("marker-end", "url(#arrow-broken)");
          } else if (isOut) {
            item.el.setAttribute("marker-end", "url(#arrow-out)");
          } else if (isIn) {
            item.el.setAttribute("marker-end", "url(#arrow-in)");
          } else {
            item.el.setAttribute("marker-end", "url(#arrow-base)");
          }
        }

        $("g-edge-key").hidden = !focus;
        G.neigh = neigh;
        G.outSet = outSet;
        G.inSet = inSet;
        G.matches = matches;
        updateLabels();
      }

      function updateLabels() {
        const gs = state.graph;
        const focus = gs.hover || gs.selected;
        const v = gs.view;

        if (gs.labels) {
          for (const item of G.nodeEls.values()) item.g.classList.add("show-label");
          return;
        }

        // Priority-sorted screen-space greedy collision culling (guarantees zero overlapping labels)
        const items = Array.from(G.nodeEls.values());
        items.sort((a, b) => {
          const pa = (a.n.id === focus ? 1000 : 0) + (G.matches.has(a.n.id) ? 500 : 0) + (focus && G.neigh.has(a.n.id) ? 250 : 0) + (a.n.folder === "Projects" ? 120 : 0) + a.n._deg;
          const pb = (b.n.id === focus ? 1000 : 0) + (G.matches.has(b.n.id) ? 500 : 0) + (focus && G.neigh.has(b.n.id) ? 250 : 0) + (b.n.folder === "Projects" ? 120 : 0) + b.n._deg;
          return pb - pa;
        });

        const placed = [];
        for (const item of items) {
          const n = item.n;
          const eligible = v.k >= 1.35 || n.folder === "Projects" || n._deg >= 2 ||
            (focus && G.neigh.has(n.id)) || G.matches.has(n.id);
          if (!eligible || (focus && !G.neigh.has(n.id) && v.k < 1.6)) {
            item.g.classList.remove("show-label");
            continue;
          }
          const p = state.posLive.get(n.id) || { x: 0, y: 0 };
          const sx = p.x * v.k + v.x;
          const sy = (p.y + n._or) * v.k + v.y + 14;
          const txt = item.t.textContent || "";
          const bw = txt.length * 6.5 + 12;
          const bh = 16;
          const box = { x0: sx - bw / 2, x1: sx + bw / 2, y0: sy - bh / 2, y1: sy + bh / 2 };
          const mustShow = n.id === focus || G.matches.has(n.id);
          if (!mustShow && placed.some((q) => !(box.x1 < q.x0 || box.x0 > q.x1 || box.y1 < q.y0 || box.y0 > q.y1))) {
            item.g.classList.remove("show-label");
            continue;
          }
          placed.push(box);
          item.g.classList.add("show-label");
        }
      }

      function selectNode(id, center) {
        const prevScope = state.graph.scope;
        state.graph.selected = id;
        if (!id && prevScope > 0) {
          state.graph.scope = 0;
          syncScopeButtons();
          state.graph.fitted = false;
          buildGraph(true);
          return;
        }
        if (id && prevScope > 0 && G.key !== graphKey()) {
          state.graph.fitted = false;
          buildGraph(true);
          return;
        }
        syncScopeButtons();
        applyHighlight();
        renderInspector();
        if (center && id) centerOn(id);
      }

      function setGraphMode(mode) {
        if (mode !== "orbital" && mode !== "force") return;
        state.graph.mode = mode;
        $("g-mode-orbital").setAttribute("aria-pressed", String(mode === "orbital"));
        $("g-mode-force").setAttribute("aria-pressed", String(mode === "force"));
        const orbitalMeta = computeOrbitalPositions(G.nodes, G.edges);
        state.posOrbital = orbitalMeta.map;
        drawBackdropRings(orbitalMeta);
        const target = mode === "orbital" ? state.posOrbital : computeForcePositions(G.nodes, G.edges);
        state.graph.touched = false;
        morphToPositions(target, 380, true);
      }

      function setGraphScope(hops) {
        if (hops > 0 && !state.graph.selected) {
          // Pick top project or hub automatically if user clicks 1 hop / 2 hops first
          const top = G.nodes[0];
          if (top) state.graph.selected = top.id;
        }
        state.graph.scope = hops;
        state.graph.touched = false;
        state.graph.fitted = false;
        syncScopeButtons();
        buildGraph(true);
      }

      function syncScopeButtons() {
        [0, 1, 2].forEach((h) => {
          const id = h === 0 ? "g-scope-all" : "g-scope-" + h;
          $(id).setAttribute("aria-pressed", String(state.graph.scope === h));
        });
      }

      $("g-mode-orbital").addEventListener("click", () => setGraphMode("orbital"));
      $("g-mode-force").addEventListener("click", () => setGraphMode("force"));
      $("g-scope-all").addEventListener("click", () => setGraphScope(0));
      $("g-scope-1").addEventListener("click", () => setGraphScope(state.graph.scope === 1 ? 0 : 1));
      $("g-scope-2").addEventListener("click", () => setGraphScope(state.graph.scope === 2 ? 0 : 2));

      function ringMark() {
        const s = svgEl("svg", { viewBox: "0 0 48 48", "aria-hidden": "true" });
        s.appendChild(svgEl("circle", { cx: "24", cy: "24", r: "21", fill: "none", stroke: "currentColor", "stroke-width": "1.4", "stroke-dasharray": "3 4" }));
        s.appendChild(svgEl("circle", { cx: "24", cy: "24", r: "12", fill: "none", stroke: "currentColor", "stroke-width": "1", opacity: "0.45" }));
        s.appendChild(svgEl("path", { d: "M24 14L33 27M24 14L15 28M15 28L33 27", fill: "none", stroke: "currentColor", "stroke-width": "1.3", opacity: "0.6" }));
        s.appendChild(svgEl("circle", { cx: "24", cy: "14", r: "4", fill: "var(--c-projects)" }));
        s.appendChild(svgEl("circle", { cx: "33", cy: "27", r: "3.2", fill: "var(--c-decisions)" }));
        s.appendChild(svgEl("circle", { cx: "15", cy: "28", r: "3.2", fill: "var(--c-runbooks)" }));
        return s;
      }

      function hubButton(n, onClick, badgeText) {
        const li = el("li");
        const b = btn("hub-btn" + (n.missing ? " broken" : ""), "", onClick);
        b.appendChild(fdot(n.folder));
        b.appendChild(el("span", "hub-name", cleanTitle(n.label)));
        if (badgeText !== undefined && badgeText !== null) b.appendChild(el("span", "hub-deg", String(badgeText)));
        li.appendChild(b);
        return li;
      }

      function renderInspector() {
        const box = $("inspector");
        clear(box);
        if (!state.snap) return;
        const graph = state.snap.graph || { nodes: [], edges: [] };
        const id = state.graph.selected;
        const node = id ? graph.nodes.find((n) => n.id === id) : null;

        if (!node) {
          const intro = el("div", "insp-empty");
          intro.appendChild(ringMark());
          intro.appendChild(el("h2", "insp-title", "Vault navigator"));
          intro.appendChild(el("p", "insp-excerpt", "Select any node to trace outgoing links and backlinks, isolate its 1-hop neighborhood, or double-click to read the note."));
          box.appendChild(intro);

          const projects = graph.nodes.filter((n) => n.folder === "Projects");
          if (projects.length) {
            box.appendChild(el("p", "insp-label", "Project hubs"));
            const pList = el("ul", "hub-list");
            projects.forEach((p) => pList.appendChild(hubButton(p, () => selectNode(p.id, true), (p.percent !== undefined ? Math.round(p.percent) + "% · " : "") + (p.in_degree + p.out_degree))));
            box.appendChild(pList);
          }

          const hubs = graph.nodes.filter((n) => !n.missing && n.folder !== "Projects").slice()
            .sort((a, b) => (b.in_degree + b.out_degree) - (a.in_degree + a.out_degree)).slice(0, 6);
          if (hubs.length) {
            box.appendChild(el("p", "insp-label", "Most linked notes"));
            const ul = el("ul", "hub-list");
            hubs.forEach((h) => ul.appendChild(hubButton(h, () => selectNode(h.id, true), h.in_degree + h.out_degree)));
            box.appendChild(ul);
          }
          return;
        }

        const kicker = el("div", "insp-kicker");
        const kLeft = el("span", "insp-kicker-left");
        kLeft.appendChild(fdot(node.folder));
        kLeft.appendChild(el("span", "", folderName(node.folder) + (node.status ? " · " + node.status : "")));
        kicker.appendChild(kLeft);
        kicker.appendChild(btn("link-btn", "Clear", () => selectNode(null, false)));
        box.appendChild(kicker);

        box.appendChild(el("h2", "insp-title", cleanTitle(node.label)));
        box.appendChild(el("p", "insp-sub", node.missing ? "Referenced by wiki-link, file not created yet" : node.path + (node.modified ? " · " + node.modified : "")));

        if (node.folder === "Projects" && node.total !== undefined) {
          const prog = el("div", "insp-prog");
          const pTop = el("div", "insp-prog-top");
          pTop.appendChild(el("span", "", "Milestone progress"));
          pTop.appendChild(el("span", "mono", node.done + " / " + node.total + " (" + Math.round(node.percent || 0) + "%)"));
          prog.appendChild(pTop);
          const track = el("div", "bar-track");
          const fill = el("div", "bar-fill" + ((node.percent || 0) >= 100 ? " done" : ""));
          fill.style.width = Math.max(0, Math.min(100, node.percent || 0)) + "%";
          track.appendChild(fill);
          prog.appendChild(track);
          box.appendChild(prog);
        }

        if (node.excerpt) {
          box.appendChild(el("p", "insp-excerpt", node.excerpt));
        }

        const stats = el("div", "insp-stats");
        [
          ["Outgoing links", node.out_degree, "out-c"],
          ["Backlinks", node.in_degree, "in-c"],
        ].forEach((triple) => {
          const d = el("div", "insp-stat");
          d.appendChild(el("span", "insp-stat-v " + triple[2], String(triple[1])));
          d.appendChild(el("span", "insp-stat-l", triple[0]));
          stats.appendChild(d);
        });
        box.appendChild(stats);

        const actions = el("div", "insp-actions");
        if (!node.missing && node.path) actions.appendChild(btn("btn primary", "Open note", () => openNote(node.path)));
        const focused1 = state.graph.scope === 1;
        actions.appendChild(btn("btn", focused1 ? "Show full graph" : "Focus 1 hop", () => setGraphScope(focused1 ? 0 : 1)));
        if (G.nodeEls.has(node.id)) actions.appendChild(btn("btn subtle", "Center", () => centerOn(node.id)));
        box.appendChild(actions);

        const byId = new Map(graph.nodes.map((n) => [n.id, n]));
        const out = graph.edges.filter((e) => e.source === node.id).map((e) => byId.get(e.target)).filter(Boolean);
        const inc = graph.edges.filter((e) => e.target === node.id).map((e) => byId.get(e.source)).filter(Boolean);

        [["Links to", out], ["Linked from", inc]].forEach((pair) => {
          if (!pair[1].length) return;
          const lbl = el("p", "insp-label");
          lbl.appendChild(el("span", "", pair[0]));
          lbl.appendChild(el("span", "mono", String(pair[1].length)));
          box.appendChild(lbl);
          const ul = el("ul", "hub-list");
          pair[1].forEach((t) => ul.appendChild(hubButton(t, () => selectNode(t.id, true), t.folder)));
          box.appendChild(ul);
        });
      }

      function renderLegend() {
        const box = $("graph-legend");
        clear(box);
        const graph = state.snap.graph || { nodes: [] };
        const counts = new Map();
        graph.nodes.forEach((n) => {
          if (!state.graph.orphans && n.in_degree + n.out_degree === 0 && n.folder !== "Projects") return;
          counts.set(n.folder, (counts.get(n.folder) || 0) + 1);
        });
        const order = Array.from(counts.keys()).sort((a, b) => {
          const ia = FOLDER_ORDER.indexOf(a);
          const ib = FOLDER_ORDER.indexOf(b);
          if (ia !== -1 && ib !== -1) return ia - ib;
          if (ia !== -1) return -1;
          if (ib !== -1) return 1;
          return counts.get(b) - counts.get(a);
        });
        order.forEach((f) => {
          const on = !state.graph.hidden.has(f);
          const b = btn("chip", "", () => {
            if (on) state.graph.hidden.add(f);
            else state.graph.hidden.delete(f);
            state.graph.fitted = false;
            buildGraph(false);
          });
          b.setAttribute("aria-pressed", String(on));
          b.appendChild(fdot(f));
          b.appendChild(el("span", "", folderName(f)));
          b.appendChild(el("span", "chip-count", String(counts.get(f))));
          box.appendChild(b);
        });
      }

      function renderGraphStats(data) {
        const allNodes = (state.snap.graph || { nodes: [] }).nodes;
        const hiddenOrphans = allNodes.filter((n) => !n.missing && n.in_degree + n.out_degree === 0 && n.folder !== "Projects").length;
        const shownNotes = data.nodes.filter((n) => !n.missing).length;
        const broken = data.edges.filter((e) => e.broken).length;
        let text = shownNotes + " notes · " + data.edges.length + " links";
        if (!state.graph.orphans && hiddenOrphans > 0 && state.graph.scope === 0) {
          text += " · " + hiddenOrphans + " unlinked hidden";
        }
        if (state.graph.scope > 0) {
          text += " · " + state.graph.scope + "-hop focus";
        }
        if (broken) text += " · " + broken + " broken";
        $("g-stats").textContent = text;
      }

      function renderGraphTable(data) {
        const body = $("g-table-body");
        clear(body);
        const top = data.nodes.slice().sort((a, b) => b._deg - a._deg).slice(0, 12);
        $("g-table-meta").textContent = "top " + top.length + " of " + data.nodes.length;
        if (!top.length) {
          const tr = el("tr");
          const td = el("td", "empty", "No notes to show");
          td.colSpan = 5;
          tr.appendChild(td);
          body.appendChild(tr);
          return;
        }
        for (const n of top) {
          const tr = el("tr");
          const name = el("th");
          name.scope = "row";
          const wrap = el("div", "name-cell");
          wrap.appendChild(fdot(n.folder));
          wrap.appendChild(btn("row-link", cleanTitle(n.label), () => selectNode(n.id, true)));
          name.appendChild(wrap);
          tr.appendChild(name);

          const fCell = el("td", "", folderName(n.folder));
          fCell.dataset.label = "Folder";
          tr.appendChild(fCell);

          const outCell = el("td", "num", String(n.out_degree));
          outCell.dataset.label = "Links out";
          tr.appendChild(outCell);

          const inCell = el("td", "num", String(n.in_degree));
          inCell.dataset.label = "Backlinks";
          tr.appendChild(inCell);

          const totCell = el("td", "num", String(n.in_degree + n.out_degree));
          totCell.dataset.label = "Total";
          tr.appendChild(totCell);

          body.appendChild(tr);
        }
      }

      $("g-labels").addEventListener("click", (e) => {
        state.graph.labels = !state.graph.labels;
        e.currentTarget.setAttribute("aria-pressed", String(state.graph.labels));
        updateLabels();
      });

      $("g-orphans").addEventListener("click", (e) => {
        state.graph.orphans = !state.graph.orphans;
        e.currentTarget.setAttribute("aria-pressed", String(state.graph.orphans));
        state.graph.fitted = false;
        buildGraph(true);
      });

      function zoomCenter(factor) {
        const r = graphSvg.getBoundingClientRect();
        zoomPoint(r.width / 2, r.height / 2, factor);
      }

      $("g-zoom-in").addEventListener("click", () => { state.graph.touched = true; zoomCenter(1.25); });
      $("g-zoom-out").addEventListener("click", () => { state.graph.touched = true; zoomCenter(0.8); });
      $("g-fit").addEventListener("click", () => { state.graph.touched = false; fitGraph(true); });

      /* ---------- Projects, Decisions, Inbox, Notes, Doctor Views ---------- */

      function renderProjects(snap) {
        const body = $("projects-body");
        clear(body);
        const rows = snap.projects.filter((p) => matchesQuery([p.name, p.status, p.next_step, p.objective || ""]));
        $("projects-meta").textContent = rows.length + " of " + snap.projects.length;
        if (!rows.length) {
          const tr = el("tr");
          const td = el("td", "empty", "No matching projects");
          td.colSpan = 6;
          tr.appendChild(td);
          body.appendChild(tr);
          return;
        }
        for (const p of rows) {
          const tr = el("tr");
          const name = el("th");
          name.scope = "row";
          const wrap = el("div", "name-cell");
          wrap.appendChild(buildProgressRing(p.percent, 34));
          const titleCol = el("div");
          titleCol.appendChild(btn("row-link", p.name, () => openNote(p.path)));
          if (p.objective) {
            const obj = el("div", "muted");
            obj.style.fontSize = "12px";
            appendInline(obj, p.objective);
            titleCol.appendChild(obj);
          }
          wrap.appendChild(titleCol);
          name.appendChild(wrap);
          tr.appendChild(name);

          const st = el("td");
          st.dataset.label = "Status";
          const tag = el("span", "status");
          tag.appendChild(el("span", "dot " + statusDot(p.status)));
          tag.appendChild(el("span", "", p.status));
          st.appendChild(tag);
          tr.appendChild(st);

          const prog = el("td");
          prog.dataset.label = "Progress";
          const bar = el("div", "bar");
          bar.style.minWidth = "160px";
          const track = el("div", "bar-track");
          const fill = el("div", "bar-fill" + (p.percent >= 100 ? " done" : ""));
          fill.style.width = Math.max(0, Math.min(100, p.percent)) + "%";
          track.appendChild(fill);
          bar.appendChild(track);
          bar.appendChild(el("span", "bar-num", p.done + "/" + p.total));
          prog.appendChild(bar);
          tr.appendChild(prog);

          const linksTd = el("td", "num", String(p.link_count || 0));
          linksTd.dataset.label = "Links";
          tr.appendChild(linksTd);

          const next = el("td", "next");
          next.dataset.label = "Next step";
          appendInline(next, p.next_step || "");
          tr.appendChild(next);

          const act = el("td");
          act.appendChild(btn("btn sm subtle", "Focus", () => focusInGraph(p.path, true)));
          tr.appendChild(act);

          body.appendChild(tr);
        }
      }

      function renderDecisions(snap) {
        const filters = $("dec-filters");
        clear(filters);
        const counts = { all: snap.decisions.length };
        snap.decisions.forEach((d) => {
          const key = d.status.includes("confirm") ? "confirmed" : d.status.includes("propos") ? "proposed" : d.status.includes("replace") ? "replaced" : "other";
          d._key = key;
          counts[key] = (counts[key] || 0) + 1;
        });
        ["all", "confirmed", "proposed", "replaced", "other"].forEach((key) => {
          if (key !== "all" && !counts[key]) return;
          const b = btn("chip solid", "", () => { state.decFilter = key; renderDecisions(snap); });
          b.setAttribute("aria-pressed", String(state.decFilter === key));
          b.appendChild(el("span", "", key === "all" ? "All" : key[0].toUpperCase() + key.slice(1)));
          b.appendChild(el("span", "chip-count", String(counts[key])));
          filters.appendChild(b);
        });

        const list = $("decisions-list");
        clear(list);
        const rows = snap.decisions
          .filter((d) => state.decFilter === "all" || d._key === state.decFilter)
          .filter((d) => matchesQuery([d.title, d.status, d.project, d.date, d.excerpt]))
          .slice().sort((a, b) => (b.date_ts || 0) - (a.date_ts || 0));
        if (!rows.length) { list.appendChild(emptyItem("li", "No decisions match")); return; }
        for (const d of rows) {
          const li = el("li", "tl-item");
          li.appendChild(el("span", "tl-date", d.date));
          const rail = el("span", "tl-rail");
          rail.appendChild(el("span", "tl-dot " + (d._key === "proposed" ? "proposed" : d._key === "replaced" ? "replaced" : "")));
          li.appendChild(rail);
          const bodyEl = el("div", "tl-body");
          const head = el("div", "tl-head");
          head.appendChild(btn("row-link", d.title, () => openNote(d.path)));
          bodyEl.appendChild(head);
          if (d.excerpt) bodyEl.appendChild(el("p", "tl-excerpt", d.excerpt));
          const meta = el("div", "tl-meta");
          const tag = el("span", "tag");
          tag.appendChild(el("span", "dot " + statusDot(d.status)));
          tag.appendChild(el("span", "", d.status));
          meta.appendChild(tag);
          if (d.project) meta.appendChild(btn("wikilink", d.project, () => openNote(d.project)));
          meta.appendChild(btn("link-btn", "Graph", () => focusInGraph(d.path, false)));
          if (d.replaces) {
            const rep = el("span");
            rep.appendChild(document.createTextNode("replaces "));
            appendInline(rep, d.replaces);
            meta.appendChild(rep);
          }
          bodyEl.appendChild(meta);
          li.appendChild(bodyEl);
          list.appendChild(li);
        }
      }

      function noteRow(n, metaText) {
        const li = el("li", "note-row");
        const head = el("div", "note-head");
        head.appendChild(btn("row-link", n.title, () => openNote(n.path)));
        head.appendChild(el("span", "mini-meta", metaText));
        li.appendChild(head);
        if (n.excerpt) li.appendChild(el("p", "note-excerpt", n.excerpt));
        return li;
      }

      function renderInbox(snap) {
        const list = $("inbox-list");
        clear(list);
        const rows = snap.inbox.filter((n) => matchesQuery([n.title, n.origin, n.excerpt]));
        $("inbox-meta").textContent = rows.length + (rows.length === 1 ? " note" : " notes");
        if (!rows.length) { list.appendChild(emptyItem("li", state.query ? "No inbox notes match" : "Inbox is clear")); return; }
        rows.forEach((n) => list.appendChild(noteRow(n, n.origin + " · " + n.captured)));
      }

      function renderNotes(snap) {
        const list = $("notes-list");
        clear(list);
        const rows = snap.notes.filter((n) => matchesQuery([n.title, n.path, n.folder, n.excerpt]));
        if (!rows.length) { list.appendChild(emptyItem("li", "No notes match")); return; }
        const groups = new Map();
        rows.forEach((n) => {
          if (!groups.has(n.folder)) groups.set(n.folder, []);
          groups.get(n.folder).push(n);
        });
        const order = Array.from(groups.keys()).sort((a, b) => {
          const ia = FOLDER_ORDER.indexOf(a);
          const ib = FOLDER_ORDER.indexOf(b);
          if (ia !== -1 && ib !== -1) return ia - ib;
          if (ia !== -1) return -1;
          if (ib !== -1) return 1;
          return a.localeCompare(b);
        });
        for (const folder of order) {
          const head = el("li", "group-head");
          head.appendChild(fdot(folder));
          head.appendChild(el("span", "", folder));
          head.appendChild(el("span", "chip-count", String(groups.get(folder).length)));
          list.appendChild(head);
          groups.get(folder)
            .sort((a, b) => a.title.localeCompare(b.title))
            .forEach((n) => list.appendChild(noteRow(n, n.path + (n.modified ? " · edited " + n.modified : ""))));
        }
      }

      function doctorCard(title, meta, rows) {
        const card = el("section", "card");
        const head = el("div", "card-head");
        head.appendChild(el("h2", "card-title", title));
        head.appendChild(el("span", "card-meta", meta));
        card.appendChild(head);
        const ul = el("ul", "check-list");
        rows.forEach((r) => ul.appendChild(r));
        card.appendChild(ul);
        return card;
      }

      function renderDoctor(snap) {
        const doc = snap.doctor || { broken_links: [], secret_findings: [], missing_ignores: [], tracked_sensitive: [] };
        const s = snap.summary;
        const issues = doctorIssues(doc);

        const banner = $("doctor-banner");
        clear(banner);
        const mark = svgEl("svg", { class: "doctor-mark", viewBox: "0 0 44 44", "aria-hidden": "true" });
        const color = issues ? "var(--err)" : "var(--ok)";
        mark.appendChild(svgEl("circle", { class: "ring", cx: "22", cy: "22", r: "20", stroke: color }));
        mark.appendChild(svgEl("circle", { class: "core", cx: "22", cy: "22", r: "13", fill: color }));
        mark.appendChild(svgEl("path", { d: issues ? "M22 16v7M22 27.5v.5" : "M16.5 22.5l3.5 3.5 7.5-8", fill: "none", stroke: "#ffffff", "stroke-width": "2.4", "stroke-linecap": "round", "stroke-linejoin": "round" }));
        banner.appendChild(mark);
        const text = el("div", "doctor-text");
        text.appendChild(el("p", "doctor-title", issues ? issues + (issues === 1 ? " issue needs attention" : " issues need attention") : "Vault healthy"));
        text.appendChild(el("p", "doctor-sub", (doc.note_count || s.note_count) + " notes scanned · " + snap.generated_at));
        banner.appendChild(text);
        banner.appendChild(el("code", "", "notehelm doctor --check-remote"));

        const grid = $("doctor-grid");
        clear(grid);

        const linkRows = [];
        if (!doc.broken_links.length) linkRows.push(checkRow("Every wiki-link points to a real note", "ok", "ok"));
        doc.broken_links.forEach((b) => {
          const li = el("li", "check-row");
          li.appendChild(el("span", "dot err"));
          const label = el("span", "check-label");
          label.appendChild(btn("row-link", b.path, () => openNote(b.path)));
          li.appendChild(label);
          li.appendChild(el("span", "check-val err", "[[" + b.target + "]]"));
          linkRows.push(li);
        });
        grid.appendChild(doctorCard("Wiki-links", doc.broken_links.length + " broken", linkRows));

        const secretRows = [];
        if (!doc.secret_findings.length) secretRows.push(checkRow("No tokens, keys, or passwords found", "clean", "ok"));
        doc.secret_findings.forEach((f) => secretRows.push(checkRow(f.path + ":" + f.line + " · " + f.kind, f.redacted, "err")));
        grid.appendChild(doctorCard("Secret scan", doc.secret_findings.length ? doc.secret_findings.length + " found" : "clean", secretRows));

        const gitRows = [
          checkRow(".gitignore rules", doc.missing_ignores.length ? "missing " + doc.missing_ignores.join(", ") : "present", doc.missing_ignores.length ? "err" : "ok"),
          checkRow("Sensitive files in Git", doc.tracked_sensitive.length ? doc.tracked_sensitive.join(", ") : "none", doc.tracked_sensitive.length ? "err" : "ok"),
        ];
        if (s.branch) gitRows.push(checkRow("Working tree", s.uncommitted ? s.uncommitted + " uncommitted" : "clean", s.uncommitted ? "warn" : "ok"));
        if (s.upstream) gitRows.push(checkRow("Sync with " + s.upstream, s.behind ? "behind " + s.behind : s.ahead ? s.ahead + " to push" : "in sync", s.behind ? "err" : s.ahead ? "warn" : "ok"));
        if (doc.remote_repo) {
          const vis = doc.remote_visibility || "unverified";
          gitRows.push(checkRow("GitHub " + doc.remote_repo, vis.toLowerCase(), vis === "PRIVATE" ? "ok" : "err"));
        }
        grid.appendChild(doctorCard("Git and backup", s.branch ? s.branch + " @ " + (s.head || "init") : STATIC ? "snapshot" : "no git", gitRows));

        const agentRows = ((snap.agents || {}).items || []).map((item) =>
          checkRow(item.path, item.action.replace(/_/g, " "), item.action === "in_sync" ? "ok" : "warn"));
        if (!agentRows.length) agentRows.push(checkRow("No agent files checked", "", ""));
        grid.appendChild(doctorCard("Agent files", s.agents_in_sync + "/" + s.agents_total + " synced", agentRows));
      }

      /* ---------- View routing & bootstrap ---------- */

      function setView(v) {
        if (!VIEWS.includes(v)) v = "overview";
        state.view = v;
        document.querySelectorAll(".nav-btn").forEach((b) => {
          if (b.dataset.view === v) b.setAttribute("aria-current", "page");
          else b.removeAttribute("aria-current");
        });
        VIEWS.forEach((name) => { $("view-" + name).hidden = name !== v; });
        $("view-heading").textContent = VIEW_META[v][0];
        $("view-sub").textContent = VIEW_META[v][1];
        document.title = VIEW_META[v][0] + " · NoteHelm";
        if (location.hash !== "#" + v) {
          try { history.replaceState(null, "", "#" + v); } catch (e) {}
        }
        if (v === "graph") enterGraph();
      }

      function renderLists() {
        renderOverview(state.snap);
        renderProjects(state.snap);
        renderDecisions(state.snap);
        renderInbox(state.snap);
        renderNotes(state.snap);
      }

      function renderAll() {
        if (!state.snap) return;
        renderSidebar(state.snap);
        renderLists();
        renderDoctor(state.snap);
        renderInspector();
        if (state.view === "graph") enterGraph();
      }

      async function load() {
        const refresh = $("refresh-btn");
        if (STATIC) {
          state.snap = STATIC.snapshot;
        } else {
          refresh.disabled = true;
          refresh.textContent = "Refreshing";
          try {
            const res = await fetch("/api/vault", { cache: "no-store" });
            state.snap = await res.json();
          } catch (e) {
            $("view-sub").textContent = "Could not reach the local NoteHelm server. Is notehelm serve still running?";
          }
          refresh.disabled = false;
          refresh.textContent = "Refresh";
        }
        G.key = null;
        renderAll();
      }

      document.querySelectorAll(".nav-btn").forEach((b) => b.addEventListener("click", () => setView(b.dataset.view)));
      document.querySelectorAll("[data-goto]").forEach((b) => b.addEventListener("click", () => setView(b.dataset.goto)));
      $("ov-map-btn").addEventListener("click", () => setView("graph"));

      const search = $("search-input");

      function onSearch() {
        state.query = search.value.trim().toLowerCase();
        if (!state.snap) return;
        renderLists();
        if (state.view === "graph") applyHighlight();
      }

      search.addEventListener("input", onSearch);
      search.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && state.view === "graph" && G.matches.size) {
          const first = Array.from(G.nodeEls.values()).find((item) => G.matches.has(item.n.id));
          if (first) selectNode(first.n.id, true);
        }
      });

      document.addEventListener("keydown", (e) => {
        if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
          e.preventDefault();
          if (cmdDialog.open) cmdDialog.close();
          else openCmdPalette();
          return;
        }
        const tag = (e.target && e.target.tagName) || "";
        const typing = tag === "INPUT" || tag === "TEXTAREA" || (e.target && e.target.isContentEditable);
        if (e.key === "/" && !typing && !dialog.open && !cmdDialog.open) {
          e.preventDefault();
          search.focus();
        } else if (e.key === "Escape" && e.target === search) {
          if (search.value) { search.value = ""; onSearch(); } else search.blur();
        } else if (e.key === "Escape" && state.view === "graph" && !typing && !dialog.open && !cmdDialog.open && state.graph.selected) {
          selectNode(null, false);
        }
      });

      if (STATIC) $("refresh-btn").hidden = true;
      $("refresh-btn").addEventListener("click", load);
      window.addEventListener("hashchange", () => setView(location.hash.slice(1)));

      syncThemeButton();
      setView(location.hash.slice(1) || "overview");
      load();
    })();
  </script>
</body>
</html>
"""


def render_dashboard_html(
    *,
    static_mode: bool = False,
    static_payload: dict[str, Any] | None = None,
) -> str:
    """Render the self-contained dashboard HTML for live serving or static export."""
    bootstrap = ""
    if static_mode and static_payload is not None:
        safe_json = _safe_json_for_script(static_payload)
        bootstrap = f"<script>window.__NOTEHELM_STATIC__ = {safe_json};</script>"
    return _HTML_TEMPLATE.replace("<!-- __NOTEHELM_BOOTSTRAP__ -->", bootstrap)
