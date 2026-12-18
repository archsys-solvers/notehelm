"""Editorial HTML/CSS/JS shell for `notehelm serve` (single file, zero external dependencies)."""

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
  <meta name="color-scheme" content="light dark">
  <title>NoteHelm</title>
  <script>
    (function () {
      try {
        var t = localStorage.getItem("notehelm-theme");
        var q = new URLSearchParams(location.search).get("theme");
        if (q === "light" || q === "dark") t = q;
        if (t === "light" || t === "dark") document.documentElement.dataset.theme = t;
      } catch (e) {}
    })();
  </script>
  <style>
    :root {
      color-scheme: light;
      --bg: #f7f6f3;
      --surface: #ffffff;
      --surface-2: #f2f1ed;
      --surface-3: #e9e8e3;
      --line: rgba(26, 26, 24, 0.08);
      --line-strong: rgba(26, 26, 24, 0.15);
      --ink: #1a1a18;
      --ink-2: #57564f;
      --ink-3: #8a8980;
      --accent: #1e56c5;
      --accent-soft: rgba(30, 86, 197, 0.09);
      --ok: #0f8a74;
      --warn: #b8640a;
      --err: #c0392b;
      --primary-bg: #1a1a18;
      --primary-ink: #ffffff;
      --graph-bg: #fbfaf8;
      --edge: rgba(26, 26, 24, 0.2);
      --ring: rgba(26, 26, 24, 0.12);
      --grid-dot: rgba(26, 26, 24, 0.09);
      --c-projects: #1e56c5;
      --c-decisions: #0f8a74;
      --c-runbooks: #c46a06;
      --c-inbox: #8f8e86;
      --c-learning: #2f7f9a;
      --c-sources: #6b7a33;
      --c-archive: #b4b3ab;
      --c-root: #2a2a27;
      --c-other: #77766f;
      --c-missing: #c0392b;
      --shadow-sm: 0 1px 2px rgba(26, 26, 24, 0.05);
      --shadow-md: 0 8px 24px rgba(26, 26, 24, 0.08);
      --shadow-lg: 0 24px 60px rgba(26, 26, 24, 0.18);
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --r-sm: 6px;
      --r-md: 10px;
      --r-lg: 14px;
      --ease: cubic-bezier(0.2, 0, 0, 1);
    }

    :root[data-theme="dark"] {
      color-scheme: dark;
      --bg: #111110;
      --surface: #1a1a19;
      --surface-2: #222220;
      --surface-3: #2b2b29;
      --line: rgba(236, 235, 230, 0.08);
      --line-strong: rgba(236, 235, 230, 0.15);
      --ink: #ecebe6;
      --ink-2: #aeada5;
      --ink-3: #7c7b74;
      --accent: #7aa5ff;
      --accent-soft: rgba(122, 165, 255, 0.12);
      --ok: #3cc4a6;
      --warn: #f0a63a;
      --err: #f26b5b;
      --primary-bg: #ecebe6;
      --primary-ink: #111110;
      --graph-bg: #151514;
      --edge: rgba(236, 235, 230, 0.2);
      --ring: rgba(236, 235, 230, 0.09);
      --grid-dot: rgba(236, 235, 230, 0.07);
      --c-projects: #7aa5ff;
      --c-decisions: #3cc4a6;
      --c-runbooks: #f0a63a;
      --c-inbox: #a3a29a;
      --c-learning: #5fb3cf;
      --c-sources: #a9b85e;
      --c-archive: #5f5e58;
      --c-root: #ecebe6;
      --c-other: #8f8e87;
      --c-missing: #f26b5b;
      --shadow-sm: none;
      --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.35);
      --shadow-lg: 0 24px 60px rgba(0, 0, 0, 0.55);
    }

    @media (prefers-color-scheme: dark) {
      :root:not([data-theme="light"]) {
        color-scheme: dark;
        --bg: #111110;
        --surface: #1a1a19;
        --surface-2: #222220;
        --surface-3: #2b2b29;
        --line: rgba(236, 235, 230, 0.08);
        --line-strong: rgba(236, 235, 230, 0.15);
        --ink: #ecebe6;
        --ink-2: #aeada5;
        --ink-3: #7c7b74;
        --accent: #7aa5ff;
        --accent-soft: rgba(122, 165, 255, 0.12);
        --ok: #3cc4a6;
        --warn: #f0a63a;
        --err: #f26b5b;
        --primary-bg: #ecebe6;
        --primary-ink: #111110;
        --graph-bg: #151514;
        --edge: rgba(236, 235, 230, 0.2);
        --ring: rgba(236, 235, 230, 0.09);
        --grid-dot: rgba(236, 235, 230, 0.07);
        --c-projects: #7aa5ff;
        --c-decisions: #3cc4a6;
        --c-runbooks: #f0a63a;
        --c-inbox: #a3a29a;
        --c-learning: #5fb3cf;
        --c-sources: #a9b85e;
        --c-archive: #5f5e58;
        --c-root: #ecebe6;
        --c-other: #8f8e87;
        --c-missing: #f26b5b;
        --shadow-sm: none;
        --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.35);
        --shadow-lg: 0 24px 60px rgba(0, 0, 0, 0.55);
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

    button { font: inherit; color: inherit; }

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
      z-index: 100;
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

    .mono { font-family: var(--font-mono); }
    .muted { color: var(--ink-3); }

    /* Folder colors (shared by graph nodes and list dots) */
    .g-node, .fdot { --node-c: var(--c-other); }
    .f-projects { --node-c: var(--c-projects); }
    .f-decisions { --node-c: var(--c-decisions); }
    .f-runbooks { --node-c: var(--c-runbooks); }
    .f-inbox { --node-c: var(--c-inbox); }
    .f-learning { --node-c: var(--c-learning); }
    .f-sources { --node-c: var(--c-sources); }
    .f-archive { --node-c: var(--c-archive); }
    .f-root { --node-c: var(--c-root); }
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
      grid-template-columns: 240px minmax(0, 1fr);
    }

    .sidebar {
      position: sticky;
      top: 0;
      height: 100vh;
      padding: 20px 12px 16px;
      display: flex;
      flex-direction: column;
      gap: 24px;
      background: var(--surface);
      border-right: 1px solid var(--line);
      overflow-y: auto;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 0 8px;
    }

    .brand-name {
      font-size: 15px;
      font-weight: 600;
      line-height: 1.2;
    }

    .brand-vault {
      font-family: var(--font-mono);
      font-size: 12px;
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
      min-height: 34px;
      padding: 6px 8px;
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
      transition: background-color 120ms var(--ease), color 120ms var(--ease);
    }

    .nav-btn:hover { background: var(--surface-2); color: var(--ink); }

    .nav-btn[aria-current="page"] {
      background: var(--surface-2);
      color: var(--ink);
      box-shadow: inset 0 0 0 1px var(--line);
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

    .nav-count.err { color: var(--err); }

    .sidebar-foot {
      margin-top: auto;
      padding: 16px 8px 0;
      border-top: 1px solid var(--line);
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 12px;
      color: var(--ink-3);
    }

    .foot-row {
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: var(--ink-2);
    }

    .foot-git {
      font-family: var(--font-mono);
      font-size: 12px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .theme-btn {
      align-self: flex-start;
      min-height: 28px;
      padding: 4px 8px 4px 6px;
      margin-left: -6px;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 0;
      border-radius: var(--r-sm);
      background: transparent;
      color: var(--ink-2);
      font-size: 12px;
      cursor: pointer;
    }

    .theme-btn:hover { background: var(--surface-2); color: var(--ink); }
    .theme-btn svg { width: 14px; height: 14px; }

    /* Main area */
    .main {
      width: 100%;
      max-width: 1320px;
      padding: 28px 32px 56px;
    }

    .main:focus { outline: none; }

    .topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: flex-end;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 24px;
    }

    .page-title {
      margin: 0;
      font-size: 22px;
      font-weight: 600;
      letter-spacing: -0.015em;
    }

    .page-sub {
      margin: 4px 0 0;
      color: var(--ink-2);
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
      width: 260px;
      min-height: 36px;
      padding: 6px 36px 6px 32px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink);
      font: inherit;
    }

    .search-input::placeholder { color: var(--ink-3); }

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
      border-bottom-width: 2px;
      border-radius: 4px;
      background: var(--surface-2);
      color: var(--ink-3);
      font-family: var(--font-mono);
      font-size: 11px;
      pointer-events: none;
    }

    .search-input:focus ~ .kbd { opacity: 0; }

    .btn {
      min-height: 36px;
      padding: 6px 12px;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink);
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      transition: background-color 120ms var(--ease), border-color 120ms var(--ease);
    }

    .btn:hover { background: var(--surface-2); }
    .btn:disabled { opacity: 0.6; cursor: progress; }

    .btn.primary {
      background: var(--primary-bg);
      border-color: var(--primary-bg);
      color: var(--primary-ink);
    }

    .btn.primary:hover { opacity: 0.88; background: var(--primary-bg); }

    .link-btn {
      min-height: 24px;
      padding: 2px 4px;
      border: 0;
      border-radius: 4px;
      background: transparent;
      color: var(--ink-3);
      font-size: 13px;
      cursor: pointer;
    }

    .link-btn:hover { color: var(--accent); }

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
      color: var(--ink-3);
    }

    .empty {
      padding: 32px 20px;
      text-align: center;
      color: var(--ink-3);
    }

    /* Stats */
    .stats {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 16px;
    }

    .stat {
      padding: 16px 20px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-md);
      box-shadow: var(--shadow-sm);
    }

    .stat-label { margin: 0 0 8px; color: var(--ink-2); font-size: 13px; }

    .stat-value {
      margin: 0;
      font-size: 26px;
      font-weight: 600;
      letter-spacing: -0.02em;
      font-variant-numeric: tabular-nums;
      line-height: 1.1;
    }

    .stat-value .of { color: var(--ink-3); font-weight: 400; }
    .stat-meta { margin: 8px 0 0; color: var(--ink-3); font-size: 12px; }

    /* Overview */
    .ov-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.6fr) minmax(0, 1fr);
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
      grid-template-columns: minmax(0, 1fr) 200px;
      gap: 4px 24px;
      align-items: center;
      border-bottom: 1px solid var(--line);
    }

    .proj-row:last-child { border-bottom: 0; }

    .proj-name { display: flex; align-items: center; gap: 12px; min-width: 0; }

    .status {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      color: var(--ink-3);
      font-size: 12px;
      white-space: nowrap;
    }

    .status .dot { width: 6px; height: 6px; }

    .proj-next {
      grid-column: 1 / -1;
      margin: 0;
      color: var(--ink-2);
      font-size: 13px;
      overflow-wrap: anywhere;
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
      align-items: baseline;
      gap: 12px;
      border-bottom: 1px solid var(--line);
      min-width: 0;
    }

    .mini-row:last-child { border-bottom: 0; }
    .mini-row .fdot { align-self: center; }
    .mini-main { min-width: 0; flex: 1; display: flex; flex-direction: column; gap: 2px; }

    .mini-main .row-link {
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .mini-meta {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
      white-space: nowrap;
    }

    .map-card { overflow: hidden; }

    .map-btn {
      display: block;
      width: 100%;
      padding: 0;
      border: 0;
      background: var(--graph-bg);
      cursor: pointer;
    }

    .map-btn svg { display: block; width: 100%; height: 240px; }
    .map-btn:hover .mm-dot { opacity: 1; }

    .map-meta {
      margin: 0;
      padding: 12px 20px;
      border-top: 1px solid var(--line);
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
    }

    .mm-edge { stroke: var(--edge); stroke-width: 1; vector-effect: non-scaling-stroke; }
    .mm-edge.broken { stroke: var(--c-missing); stroke-dasharray: 3 3; opacity: 0.6; }
    .mm-dot { fill: var(--node-c); stroke: var(--graph-bg); stroke-width: 1.5; vector-effect: non-scaling-stroke; opacity: 0.92; transition: opacity 120ms var(--ease); }
    .mm-dot.f-missing { fill: var(--graph-bg); stroke: var(--c-missing); stroke-dasharray: 2 2; }
    .mm-ring { fill: none; stroke: var(--ring); stroke-dasharray: 2 6; vector-effect: non-scaling-stroke; }

    .mm-label {
      fill: var(--ink-2);
      font-family: var(--font-sans);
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
      color: var(--ink-3);
      text-align: right;
      overflow-wrap: anywhere;
    }

    .check-val.ok { color: var(--ok); }
    .check-val.warn { color: var(--warn); }
    .check-val.err { color: var(--err); }

    /* Tables */
    .table-wrap { overflow-x: auto; }

    table {
      width: 100%;
      border-collapse: collapse;
      text-align: left;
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

    td {
      padding: 14px 20px;
      border-bottom: 1px solid var(--line);
      vertical-align: middle;
    }

    tbody tr:last-child td { border-bottom: 0; }
    tbody tr:hover td { background: var(--surface-2); }
    td.num { font-family: var(--font-mono); font-size: 12px; font-variant-numeric: tabular-nums; color: var(--ink-2); }
    td.next { color: var(--ink-2); max-width: 420px; }

    .name-cell { display: flex; align-items: center; gap: 10px; }

    /* Chips */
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
      transition: background-color 120ms var(--ease), color 120ms var(--ease), opacity 120ms var(--ease);
    }

    .chip:hover { color: var(--ink); }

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

    .chip[aria-pressed="true"].solid .chip-count { color: inherit; opacity: 0.7; }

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
      grid-template-columns: 120px 24px minmax(0, 1fr);
      gap: 0 4px;
    }

    .tl-date {
      padding: 2px 0 0 20px;
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
      white-space: nowrap;
    }

    .tl-rail { position: relative; }

    .tl-rail::before {
      content: "";
      position: absolute;
      left: 11px;
      top: -16px;
      bottom: -16px;
      width: 1px;
      background: var(--line-strong);
    }

    .tl-item:first-child .tl-rail::before { top: 8px; }
    .tl-item:last-child .tl-rail::before { bottom: calc(100% - 12px); }

    .tl-dot {
      position: absolute;
      left: 6px;
      top: 4px;
      width: 11px;
      height: 11px;
      border-radius: 50%;
      background: var(--surface);
      border: 2px solid var(--ok);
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

    /* Lists */
    .note-row {
      padding: 14px 20px;
      display: flex;
      flex-direction: column;
      gap: 4px;
      border-bottom: 1px solid var(--line);
    }

    .note-row:last-child { border-bottom: 0; }
    .note-head { display: flex; flex-wrap: wrap; align-items: center; gap: 4px 12px; }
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
      border-radius: 4px;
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
      border-radius: 4px;
      background: var(--surface-2);
      font-family: var(--font-mono);
      font-size: 12.5px;
    }

    /* Knowledge graph */
    .graph-shell {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 300px;
      gap: 16px;
      align-items: stretch;
    }

    .graph-card {
      position: relative;
      background: var(--graph-bg);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      overflow: hidden;
      box-shadow: var(--shadow-sm);
    }

    #graph-svg {
      display: block;
      width: 100%;
      height: clamp(520px, calc(100vh - 200px), 880px);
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
      stroke-dasharray: 2 7;
      vector-effect: non-scaling-stroke;
    }

    .g-edge {
      fill: none;
      stroke: var(--edge);
      stroke-width: 1.2;
      vector-effect: non-scaling-stroke;
      transition: opacity 160ms var(--ease), stroke 160ms var(--ease);
    }

    .g-edge.broken { stroke: var(--c-missing); stroke-dasharray: 4 4; opacity: 0.65; }
    .g-edge.active { stroke: var(--accent); stroke-width: 2; opacity: 1; }
    .g-edge.dim { opacity: 0.07; }

    .g-node {
      cursor: pointer;
      outline: none;
      transition: opacity 160ms var(--ease);
    }

    .g-node.dim { opacity: 0.16; }

    .g-dot {
      fill: var(--node-c);
      stroke: var(--graph-bg);
      stroke-width: 2;
      vector-effect: non-scaling-stroke;
    }

    .g-node.missing .g-dot {
      fill: var(--graph-bg);
      stroke: var(--c-missing);
      stroke-width: 1.5;
      stroke-dasharray: 3 2;
    }

    .g-ring {
      fill: none;
      stroke: var(--node-c);
      stroke-width: 1.5;
      stroke-dasharray: 3 3;
      vector-effect: non-scaling-stroke;
      opacity: 0;
      transition: opacity 160ms var(--ease);
    }

    .g-node.selected .g-ring,
    .g-node:focus-visible .g-ring { opacity: 1; }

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
      transition: opacity 160ms var(--ease);
    }

    .g-node.show-label .g-label { opacity: 1; }
    .g-node.focus .g-label, .g-node.selected .g-label { fill: var(--ink); font-weight: 600; }

    .graph-toolbar {
      position: absolute;
      top: 12px;
      left: 12px;
      right: 12px;
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 12px;
      pointer-events: none;
    }

    .graph-toolbar > * { pointer-events: auto; }

    .legend {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      max-width: 70%;
    }

    .legend .chip {
      min-height: 28px;
      background: var(--surface);
      box-shadow: var(--shadow-sm);
    }

    .legend .chip[aria-pressed="false"] { opacity: 0.5; }
    .legend .chip[aria-pressed="false"] .fdot { background: transparent; box-shadow: inset 0 0 0 1.5px var(--node-c); }

    .tool-group {
      display: flex;
      align-items: center;
      gap: 2px;
      padding: 3px;
      background: var(--surface);
      border: 1px solid var(--line-strong);
      border-radius: var(--r-md);
      box-shadow: var(--shadow-sm);
    }

    .tool-btn {
      min-width: 28px;
      height: 28px;
      padding: 0 8px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border: 0;
      border-radius: var(--r-sm);
      background: transparent;
      color: var(--ink-2);
      font-size: 12px;
      font-weight: 500;
      cursor: pointer;
    }

    .tool-btn.icon { padding: 0; }
    .tool-btn svg { width: 14px; height: 14px; }
    .tool-btn:hover { background: var(--surface-2); color: var(--ink); }
    .tool-btn[aria-pressed="true"] { background: var(--surface-3); color: var(--ink); }
    .tool-sep { width: 1px; height: 16px; margin: 0 4px; background: var(--line-strong); }

    .graph-foot {
      position: absolute;
      left: 16px;
      right: 16px;
      bottom: 12px;
      display: flex;
      justify-content: space-between;
      gap: 12px;
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
      pointer-events: none;
    }

    .inspector {
      padding: 20px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      box-shadow: var(--shadow-sm);
      min-width: 0;
      max-height: clamp(520px, calc(100vh - 200px), 880px);
      overflow-y: auto;
    }

    .insp-empty { display: flex; flex-direction: column; align-items: flex-start; gap: 8px; }
    .insp-empty svg { width: 48px; height: 48px; margin-bottom: 4px; color: var(--ink-3); }

    .insp-kicker {
      margin: 0;
      display: flex;
      align-items: center;
      gap: 8px;
      color: var(--ink-3);
      font-size: 12px;
    }

    .insp-title { margin: 0; font-size: 17px; font-weight: 600; letter-spacing: -0.01em; overflow-wrap: anywhere; }
    .insp-sub { margin: 0; font-family: var(--font-mono); font-size: 12px; color: var(--ink-3); overflow-wrap: anywhere; }
    .insp-excerpt { margin: 0; color: var(--ink-2); }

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
      border-radius: var(--r-md);
    }

    .insp-stat-v { font-size: 18px; font-weight: 600; font-variant-numeric: tabular-nums; }
    .insp-stat-l { font-size: 12px; color: var(--ink-3); }
    .insp-actions { display: flex; gap: 8px; }

    .insp-label {
      margin: 8px 0 0;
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
    }

    .hub-btn:hover { background: var(--surface-2); }
    .hub-btn.broken .hub-name { color: var(--err); }
    .hub-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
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

    /* Note dialog */
    dialog.note-dialog {
      width: min(800px, calc(100vw - 32px));
      max-height: calc(100vh - 48px);
      padding: 0;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-lg);
      background: var(--surface);
      color: var(--ink);
      box-shadow: var(--shadow-lg);
      overflow: hidden;
    }

    dialog.note-dialog::backdrop {
      background: rgba(17, 17, 16, 0.42);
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
      border-radius: 4px;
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

    /* Responsive */
    @media (max-width: 1100px) {
      .graph-shell { grid-template-columns: 1fr; }
      .inspector { max-height: none; }
      .ov-grid { grid-template-columns: 1fr; }
    }

    @media (max-width: 860px) {
      .app { grid-template-columns: 1fr; }
      .sidebar {
        position: static;
        height: auto;
        padding: 12px;
        gap: 12px;
        border-right: 0;
        border-bottom: 1px solid var(--line);
      }
      .nav-list { flex-direction: row; overflow-x: auto; }
      .nav-btn { width: auto; flex: none; }
      .sidebar-foot { display: none; }
      .main { padding: 20px 16px 40px; }
      .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .ov-split, .doctor-grid { grid-template-columns: 1fr; }
      .search-input { width: 180px; }
      .proj-row { grid-template-columns: 1fr; }
      .tl-item { grid-template-columns: 0 24px minmax(0, 1fr); }
      .tl-date { display: none; }
      .legend { max-width: 100%; }
      .graph-toolbar { flex-direction: column; }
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
        <svg width="32" height="32" viewBox="0 0 512 512" aria-hidden="true">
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
          <path d="M 212 186 L 278 186 L 314 222 L 314 312 A 14 14 0 0 1 300 326 L 212 326 A 14 14 0 0 1 198 312 L 198 200 A 14 14 0 0 1 212 186 Z" fill="#0F172A"/>
          <path d="M 278 186 L 278 214 Q 278 222 286 222 L 314 222 Z" fill="#D97706"/>
        </svg>
        <div>
          <div class="brand-name">NoteHelm</div>
          <div class="brand-vault" id="vault-name">loading</div>
        </div>
      </div>

      <nav aria-label="Vault views">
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
          <li>
            <button type="button" class="nav-btn" data-view="graph">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="6" cy="7" r="2.3"/><circle cx="18" cy="6" r="2.3"/><circle cx="12" cy="18" r="2.3"/><circle cx="12" cy="12" r="9.5" stroke-dasharray="2 3"/><path d="M8 8.4l2.9 7.6M16.2 7.6l-3.3 8.3M8.3 6.8l7.4-.6"/></svg>
              <span>Graph</span>
              <span class="nav-count" id="count-graph"></span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="doctor">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M12 3l7 3v6c0 4.5-3 7.8-7 9-4-1.2-7-4.5-7-9V6z"/><path d="M9.5 12l2 2 3.5-4"/></svg>
              <span>Doctor</span>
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
        <div class="foot-row" id="side-health"><span class="dot"></span><span>Checking vault</span></div>
        <div class="foot-git" id="side-git">local read-only view</div>
        <button type="button" class="theme-btn" id="theme-btn">
          <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z"/></svg>
          <span id="theme-label">Dark theme</span>
        </button>
      </div>
    </aside>

    <main class="main" id="main-content" tabindex="-1">
      <header class="topbar">
        <div>
          <h1 class="page-title" id="view-heading">Overview</h1>
          <p class="page-sub" id="view-sub">Your vault at a glance</p>
        </div>
        <div class="controls">
          <div class="search-box">
            <label for="search-input" class="visually-hidden">Filter notes</label>
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input id="search-input" class="search-input" type="search" placeholder="Filter" autocomplete="off">
            <kbd class="kbd" aria-hidden="true">/</kbd>
          </div>
          <button type="button" class="btn" id="refresh-btn">Refresh</button>
        </div>
      </header>

      <section class="view" id="view-overview">
        <div class="stats" id="ov-stats"></div>
        <div class="ov-grid">
          <div class="ov-col">
            <section class="card" aria-labelledby="ov-projects-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-projects-h">Projects</h2>
                <button type="button" class="link-btn" data-goto="projects">View table</button>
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
                <button type="button" class="link-btn" data-goto="graph">Open graph</button>
              </div>
              <button type="button" class="map-btn" id="ov-map-btn" aria-label="Open the knowledge graph">
                <svg id="ov-map" aria-hidden="true"></svg>
              </button>
              <p class="map-meta" id="ov-map-meta"></p>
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
            <h2 class="card-title">Project hubs</h2>
            <span class="card-meta" id="projects-meta"></span>
          </div>
          <div class="table-wrap">
            <table>
              <caption class="visually-hidden">Projects progress board</caption>
              <thead>
                <tr>
                  <th scope="col">Project</th>
                  <th scope="col">Status</th>
                  <th scope="col">Progress</th>
                  <th scope="col">Next step</th>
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
            <svg id="graph-svg" role="img" aria-label="Interactive wiki-link knowledge graph. A text version is in the table below.">
              <defs>
                <pattern id="g-grid" width="28" height="28" patternUnits="userSpaceOnUse">
                  <circle cx="14" cy="14" r="1" class="g-grid-dot"/>
                </pattern>
              </defs>
              <rect width="100%" height="100%" fill="url(#g-grid)"/>
              <g id="graph-world">
                <g id="graph-rings" class="g-rings"></g>
                <g id="graph-edges"></g>
                <g id="graph-nodes"></g>
              </g>
            </svg>
            <div class="graph-toolbar">
              <div class="legend" id="graph-legend" role="group" aria-label="Show or hide folders"></div>
              <div class="tool-group" role="toolbar" aria-label="Graph controls">
                <button type="button" class="tool-btn" id="g-labels" aria-pressed="false">Labels</button>
                <button type="button" class="tool-btn" id="g-orphans" aria-pressed="true">Orphans</button>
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
            <div class="graph-foot">
              <span id="g-stats"></span>
              <span class="g-hint">scroll to zoom · drag to move · double-click to open</span>
            </div>
          </div>
          <aside class="inspector" id="inspector" aria-label="Selected note"></aside>
        </div>
        <section class="card graph-table" aria-labelledby="g-table-h">
          <div class="card-head">
            <h2 class="card-title" id="g-table-h">Most connected notes</h2>
            <span class="card-meta" id="g-table-meta"></span>
          </div>
          <div class="table-wrap">
            <table>
              <caption class="visually-hidden">Wiki-link connections by note</caption>
              <thead>
                <tr>
                  <th scope="col">Note</th>
                  <th scope="col">Folder</th>
                  <th scope="col">Links out</th>
                  <th scope="col">Backlinks</th>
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
          <button type="button" class="btn" id="dialog-graph-btn">Show in graph</button>
          <button type="button" class="btn" id="dialog-close-btn">Close</button>
        </div>
      </div>
      <div class="dialog-body" id="note-dialog-body"></div>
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
        overview: ["Overview", "Your vault at a glance"],
        projects: ["Projects", "Hubs and milestone progress from 10 Projects/"],
        decisions: ["Decisions", "Recorded choices from 30 Decisions/, newest first"],
        inbox: ["Inbox", "Quick captures waiting in 00 Inbox/"],
        graph: ["Knowledge graph", "How your notes link to each other"],
        doctor: ["Vault doctor", "Links, secrets, Git safety, and agent files"],
        notes: ["All notes", "Every Markdown note in the vault, by folder"],
      };

      const state = {
        snap: null,
        view: "overview",
        query: "",
        decFilter: "all",
        pos: new Map(),
        noteOpen: null,
        graph: {
          hidden: new Set(),
          labels: false,
          orphans: true,
          selected: null,
          hover: null,
          view: { x: 0, y: 0, k: 1 },
          fitted: false,
          touched: false,
        },
      };

      const G = {
        key: null,
        simNodes: [],
        simEdges: [],
        edgeEls: [],
        nodeEls: new Map(),
        anchors: new Map(),
        alpha: 0,
        raf: 0,
        labelDeg: 3,
        neigh: new Set(),
        matches: new Set(),
      };

      /* ---------- small helpers ---------- */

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

      function clear(n) { while (n.firstChild) n.removeChild(n.firstChild); }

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
        const li = el(tag || "li", "empty", text);
        return li;
      }

      function statusDot(status) {
        const s = String(status || "").toLowerCase();
        if (s.includes("active") || s.includes("confirm") || s.includes("done")) return "ok";
        if (s.includes("wait") || s.includes("propos") || s.includes("block")) return "warn";
        if (s.includes("replace") || s.includes("archiv")) return "";
        return "accent";
      }

      /* ---------- theme ---------- */

      const rootEl = document.documentElement;

      function currentTheme() {
        if (rootEl.dataset.theme) return rootEl.dataset.theme;
        return window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light";
      }

      function syncThemeButton() {
        const dark = currentTheme() === "dark";
        $("theme-label").textContent = dark ? "Light theme" : "Dark theme";
        $("theme-btn").setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
      }

      $("theme-btn").addEventListener("click", () => {
        const next = currentTheme() === "dark" ? "light" : "dark";
        rootEl.dataset.theme = next;
        try { localStorage.setItem("notehelm-theme", next); } catch (e) { /* storage may be blocked */ }
        syncThemeButton();
      });

      /* ---------- safe markdown (DOM nodes only, never innerHTML) ---------- */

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

      /* ---------- note dialog ---------- */

      const dialog = $("note-dialog");

      if (!("closedBy" in HTMLDialogElement.prototype)) {
        dialog.addEventListener("click", (event) => {
          if (event.target !== dialog) return;
          const r = dialog.getBoundingClientRect();
          const inside = r.top <= event.clientY && event.clientY <= r.bottom && r.left <= event.clientX && event.clientX <= r.right;
          if (!inside) dialog.close();
        });
      }

      $("dialog-close-btn").addEventListener("click", () => dialog.close());
      $("dialog-graph-btn").addEventListener("click", () => {
        const id = state.noteOpen;
        dialog.close();
        if (!id) return;
        setView("graph");
        requestAnimationFrame(() => selectNode(id, true));
      });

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

      /* ---------- sidebar ---------- */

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
        health.appendChild(el("span", "", issues ? issues + (issues === 1 ? " issue" : " issues") : "Vault healthy"));

        $("side-git").textContent = STATIC
          ? "static snapshot"
          : s.branch
            ? s.branch + " @ " + (s.head || "init") + (s.uncommitted ? " · " + s.uncommitted + " changed" : " · clean")
            : "not a git repo";
        $("side-git").title = "Generated " + snap.generated_at;
      }

      /* ---------- overview ---------- */

      function statCard(label, value, of, meta) {
        const d = el("div", "stat");
        d.appendChild(el("p", "stat-label", label));
        const v = el("p", "stat-value", value);
        if (of !== null && of !== undefined) v.appendChild(el("span", "of", " / " + of));
        d.appendChild(v);
        d.appendChild(el("p", "stat-meta", meta));
        return d;
      }

      function projectRow(p) {
        const li = el("li", "proj-row");
        const name = el("div", "proj-name");
        name.appendChild(btn("row-link", p.name, () => openNote(p.path)));
        const st = el("span", "status");
        st.appendChild(el("span", "dot " + statusDot(p.status)));
        st.appendChild(el("span", "", p.status));
        name.appendChild(st);
        li.appendChild(name);

        const bar = el("div", "bar");
        const track = el("div", "bar-track");
        const fill = el("div", "bar-fill" + (p.percent >= 100 ? " done" : ""));
        fill.style.width = Math.max(0, Math.min(100, p.percent)) + "%";
        track.appendChild(fill);
        bar.appendChild(track);
        bar.appendChild(el("span", "bar-num", p.done + "/" + p.total));
        li.appendChild(bar);

        if (p.next_step && p.next_step !== "None") {
          const next = el("p", "proj-next");
          appendInline(next, p.next_step);
          li.appendChild(next);
        }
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
        const s = snap.summary;
        const stats = $("ov-stats");
        clear(stats);
        const confirmed = snap.decisions.filter((d) => d.status.includes("confirm")).length;
        stats.appendChild(statCard("Milestones", s.milestones_done, s.milestones_total, pct(s.milestones_done, s.milestones_total) + "% done across " + s.project_count + " projects"));
        stats.appendChild(statCard("Notes", s.note_count, null, (s.edge_count || 0) + " wiki-links between them"));
        stats.appendChild(statCard("Decisions", s.decision_count, null, confirmed + " confirmed"));
        stats.appendChild(statCard("Inbox", s.inbox_count, null, s.inbox_count ? "waiting to be sorted" : "nothing to sort"));

        const projects = $("ov-projects");
        clear(projects);
        const rows = snap.projects.filter((p) => matchesQuery([p.name, p.status, p.next_step]));
        if (!rows.length) projects.appendChild(emptyItem("li", state.query ? "No projects match" : "No project hubs in 10 Projects/ yet"));
        rows.forEach((p) => projects.appendChild(projectRow(p)));

        const decs = $("ov-decisions");
        clear(decs);
        const recentDecs = snap.decisions.slice().sort((a, b) => (b.date_ts || 0) - (a.date_ts || 0)).slice(0, 4);
        if (!recentDecs.length) decs.appendChild(emptyItem("li", "No decisions recorded"));
        recentDecs.forEach((d) => decs.appendChild(miniRow({ folder: "Decisions", title: d.title, sub: d.status, meta: d.date, onClick: () => openNote(d.path) })));

        const recent = $("ov-recent");
        clear(recent);
        const recentNotes = snap.notes.slice().sort((a, b) => (b.modified_ts || 0) - (a.modified_ts || 0)).slice(0, 5);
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

      /* ---------- graph layout (shared by mini map and full graph) ---------- */

      function nodeRadius(n) {
        if (n.missing) return 5;
        const d = n.in_degree + n.out_degree;
        return Math.min(18, 5.5 + Math.sqrt(d) * 2.6);
      }

      function simSetup(nodes, edges) {
        const folders = Array.from(new Set(nodes.map((n) => n.folder))).sort((a, b) => {
          if (a === "Projects") return -1;
          if (b === "Projects") return 1;
          if (a === "Missing") return 1;
          if (b === "Missing") return -1;
          return a.localeCompare(b);
        });
        G.anchors = new Map();
        const hasCenter = folders[0] === "Projects";
        const ringCount = folders.length - (hasCenter ? 1 : 0);
        folders.forEach((f, i) => {
          if (hasCenter && i === 0) { G.anchors.set(f, { x: 0, y: 0 }); return; }
          const k = hasCenter ? i - 1 : i;
          const a = -Math.PI / 2 + (k / Math.max(1, ringCount)) * Math.PI * 2;
          const r = f === "Missing" ? 250 : 160;
          G.anchors.set(f, { x: Math.cos(a) * r, y: Math.sin(a) * r });
        });
        nodes.forEach((n, i) => {
          let p = state.pos.get(n.id);
          if (!p) {
            const an = G.anchors.get(n.folder) || { x: 0, y: 0 };
            const ang = i * 2.39996;
            const r = 18 + Math.sqrt(i + 1) * 14;
            p = { x: an.x + Math.cos(ang) * r, y: an.y + Math.sin(ang) * r, vx: 0, vy: 0, fx: null, fy: null };
            state.pos.set(n.id, p);
          }
          n._p = p;
          n._r = nodeRadius(n);
          n._deg = n.in_degree + n.out_degree;
          n._w = Math.min(84, cleanTitle(n.label).length * 3.3 + 6);
        });
        const byId = new Map(nodes.map((n) => [n.id, n]));
        G.simNodes = nodes;
        G.simEdges = edges
          .map((e) => ({ e: e, s: byId.get(e.source), t: byId.get(e.target) }))
          .filter((l) => l.s && l.t);
      }

      function simTick(alpha) {
        const ns = G.simNodes;
        for (let i = 0; i < ns.length; i++) {
          const a = ns[i];
          const pa = a._p;
          for (let j = i + 1; j < ns.length; j++) {
            const b = ns[j];
            const pb = b._p;
            let dx = pa.x - pb.x;
            let dy = pa.y - pb.y;
            let d2 = dx * dx + dy * dy;
            if (d2 < 0.01) { dx = Math.random() - 0.5; dy = Math.random() - 0.5; d2 = dx * dx + dy * dy + 0.01; }
            if (d2 > 202500) continue;
            const d = Math.sqrt(d2);
            let f = (4200 * alpha) / d2;
            const minD = a._r + b._r + 26;
            if (d < minD) f += (minD - d) * 0.3;
            let fx = (dx / d) * f;
            let fy = (dy / d) * f;
            // Keep the labels under each dot from sitting on top of each other.
            const ox = a._w + b._w - Math.abs(dx);
            const oy = a._r + b._r + 24 - Math.abs(dy);
            if (ox > 0 && oy > 0) {
              if (ox < oy * 2.5) fx += Math.sign(dx || 1) * ox * 0.06;
              else fy += Math.sign(dy || 1) * oy * 0.06;
            }
            pa.vx += fx; pa.vy += fy;
            pb.vx -= fx; pb.vy -= fy;
          }
        }
        for (const l of G.simEdges) {
          const ps = l.s._p;
          const pt = l.t._p;
          const dx = pt.x - ps.x;
          const dy = pt.y - ps.y;
          const d = Math.sqrt(dx * dx + dy * dy) || 1;
          const len = 84 + l.s._r + l.t._r;
          const f = (d - len) * 0.04 * alpha;
          const fx = (dx / d) * f;
          const fy = (dy / d) * f;
          ps.vx += fx; ps.vy += fy;
          pt.vx -= fx; pt.vy -= fy;
        }
        for (const n of ns) {
          const p = n._p;
          if (n._deg === 0) {
            // Orphans drift to the edge of the map instead of crowding their folder.
            p.vx += -p.x * 0.006 * alpha;
            p.vy += -p.y * 0.006 * alpha;
          } else {
            const an = G.anchors.get(n.folder) || { x: 0, y: 0 };
            p.vx += ((an.x - p.x) * 0.005 - p.x * 0.002) * alpha;
            p.vy += ((an.y - p.y) * 0.005 - p.y * 0.002) * alpha;
          }
          if (p.fx !== null) { p.x = p.fx; p.y = p.fy; p.vx = 0; p.vy = 0; continue; }
          p.vx *= 0.6;
          p.vy *= 0.6;
          const sp = Math.hypot(p.vx, p.vy);
          if (sp > 24) { p.vx *= 24 / sp; p.vy *= 24 / sp; }
          p.x += p.vx;
          p.y += p.vy;
        }
      }

      function warmLayout(ticks) {
        let a = 1;
        for (let i = 0; i < ticks; i++) { simTick(a); a *= 0.982; }
      }

      function ensureLayout() {
        const graph = state.snap.graph || { nodes: [], edges: [] };
        if (!graph.nodes.some((n) => !state.pos.has(n.id))) return;
        if (G.raf) { cancelAnimationFrame(G.raf); G.raf = 0; }
        simSetup(graph.nodes, graph.edges);
        warmLayout(280);
        G.key = null;
      }

      function bounds(nodes) {
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const n of nodes) {
          const p = state.pos.get(n.id);
          if (!p) continue;
          const r = nodeRadius(n);
          x0 = Math.min(x0, p.x - r); x1 = Math.max(x1, p.x + r);
          y0 = Math.min(y0, p.y - r); y1 = Math.max(y1, p.y + r);
        }
        if (!isFinite(x0)) return { x0: -100, y0: -100, x1: 100, y1: 100 };
        return { x0, y0, x1, y1 };
      }

      function renderMiniMap() {
        const svg = $("ov-map");
        clear(svg);
        const graph = state.snap.graph || { nodes: [], edges: [] };
        const meta = $("ov-map-meta");
        if (!graph.nodes.length) { meta.textContent = "No notes to map yet"; return; }
        ensureLayout();
        const b = bounds(graph.nodes);
        const pad = 36;
        const w = b.x1 - b.x0 + pad * 2;
        const h = b.y1 - b.y0 + pad * 2;
        svg.setAttribute("viewBox", [b.x0 - pad, b.y0 - pad, w, h].map((v) => v.toFixed(1)).join(" "));
        svg.setAttribute("preserveAspectRatio", "xMidYMid meet");

        [140, 280, 420].forEach((r) => svg.appendChild(svgEl("circle", { class: "mm-ring", cx: "0", cy: "0", r: String(r) })));

        for (const e of graph.edges) {
          const a = state.pos.get(e.source);
          const c = state.pos.get(e.target);
          if (!a || !c) continue;
          svg.appendChild(svgEl("line", { class: "mm-edge" + (e.broken ? " broken" : ""), x1: a.x.toFixed(1), y1: a.y.toFixed(1), x2: c.x.toFixed(1), y2: c.y.toFixed(1) }));
        }
        for (const n of graph.nodes) {
          const p = state.pos.get(n.id);
          if (!p) continue;
          svg.appendChild(svgEl("circle", { class: "mm-dot " + folderKey(n.folder), cx: p.x.toFixed(1), cy: p.y.toFixed(1), r: (nodeRadius(n) * 0.9).toFixed(1) }));
        }
        const fs = Math.max(w, h) / 30;
        const placed = [];
        graph.nodes.filter((n) => !n.missing)
          .slice().sort((a, b2) => (b2.in_degree + b2.out_degree) - (a.in_degree + a.out_degree))
          .slice(0, 4)
          .forEach((n) => {
            const p = state.pos.get(n.id);
            const y = p.y + nodeRadius(n) + fs * 1.2;
            if (placed.some((q) => Math.abs(q.x - p.x) < fs * 7 && Math.abs(q.y - y) < fs * 1.6)) return;
            placed.push({ x: p.x, y: y });
            const t = svgEl("text", { class: "mm-label", x: p.x.toFixed(1), y: y.toFixed(1), "font-size": fs.toFixed(1), "stroke-width": (fs / 4).toFixed(1) });
            t.textContent = n.label.length > 22 ? n.label.slice(0, 20) + "..." : n.label;
            svg.appendChild(t);
          });

        const orphans = graph.nodes.filter((n) => !n.missing && n.in_degree + n.out_degree === 0).length;
        const broken = graph.edges.filter((e) => e.broken).length;
        meta.textContent = graph.nodes.filter((n) => !n.missing).length + " notes · " + graph.edges.length + " links · " + orphans + " orphans" + (broken ? " · " + broken + " broken" : "");
      }

      /* ---------- full knowledge graph ---------- */

      const graphSvg = $("graph-svg");

      function graphKey() {
        return [state.snap ? state.snap.generated_at : "", Array.from(state.graph.hidden).sort().join(","), state.graph.orphans].join("|");
      }

      function graphData() {
        const g = state.snap.graph || { nodes: [], edges: [] };
        let nodes = g.nodes.filter((n) => !state.graph.hidden.has(n.folder));
        if (!state.graph.orphans) nodes = nodes.filter((n) => n.in_degree + n.out_degree > 0);
        const ids = new Set(nodes.map((n) => n.id));
        const edges = g.edges.filter((e) => ids.has(e.source) && ids.has(e.target));
        return { nodes, edges };
      }

      function edgePath(ps, pt) {
        const dx = pt.x - ps.x;
        const dy = pt.y - ps.y;
        const mx = (ps.x + pt.x) / 2 - dy * 0.08;
        const my = (ps.y + pt.y) / 2 + dx * 0.08;
        return "M" + ps.x.toFixed(1) + " " + ps.y.toFixed(1) + "Q" + mx.toFixed(1) + " " + my.toFixed(1) + " " + pt.x.toFixed(1) + " " + pt.y.toFixed(1);
      }

      function positionGraph() {
        for (const item of G.nodeEls.values()) {
          const p = item.n._p;
          item.g.setAttribute("transform", "translate(" + p.x.toFixed(1) + "," + p.y.toFixed(1) + ")");
        }
        for (const item of G.edgeEls) item.el.setAttribute("d", edgePath(item.l.s._p, item.l.t._p));
      }

      function applyView() {
        const v = state.graph.view;
        $("graph-world").setAttribute("transform", "translate(" + v.x.toFixed(2) + "," + v.y.toFixed(2) + ") scale(" + v.k.toFixed(4) + ")");
        $("g-grid").setAttribute("patternTransform", "translate(" + v.x.toFixed(2) + "," + v.y.toFixed(2) + ") scale(" + v.k.toFixed(4) + ")");
        const fs = 11.5 / v.k;
        for (const item of G.nodeEls.values()) {
          item.t.setAttribute("font-size", fs.toFixed(2));
          item.t.setAttribute("y", (item.n._r + 4 / v.k + fs).toFixed(2));
          item.t.setAttribute("stroke-width", (3.5 / v.k).toFixed(2));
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

      function fitGraph(animate) {
        const r = graphSvg.getBoundingClientRect();
        if (!r.width || !G.simNodes.length) return;
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const n of G.simNodes) {
          const p = n._p;
          x0 = Math.min(x0, p.x - n._r); x1 = Math.max(x1, p.x + n._r);
          y0 = Math.min(y0, p.y - n._r); y1 = Math.max(y1, p.y + n._r + 20);
        }
        const padX = 64;
        const padTop = 72;
        const padBottom = 48;
        const k = Math.max(0.3, Math.min(1.6, Math.min((r.width - padX * 2) / Math.max(1, x1 - x0), (r.height - padTop - padBottom) / Math.max(1, y1 - y0))));
        const target = {
          k: k,
          x: r.width / 2 - ((x0 + x1) / 2) * k,
          y: padTop + (r.height - padTop - padBottom) / 2 - ((y0 + y1) / 2) * k,
        };
        state.graph.fitted = true;
        tweenView(target, animate ? 360 : 0);
      }

      function zoomAt(mx, my, factor) {
        const v = state.graph.view;
        const k2 = Math.max(0.25, Math.min(3.2, v.k * factor));
        v.x = mx - (mx - v.x) * (k2 / v.k);
        v.y = my - (my - v.y) * (k2 / v.k);
        v.k = k2;
        applyView();
      }

      function centerOn(id) {
        const item = G.nodeEls.get(id);
        if (!item) return;
        const r = graphSvg.getBoundingClientRect();
        const k = Math.max(state.graph.view.k, 1.1);
        const p = item.n._p;
        tweenView({ k: k, x: r.width / 2 - p.x * k, y: r.height / 2 - p.y * k }, 320);
      }

      function toWorld(e) {
        const r = graphSvg.getBoundingClientRect();
        const v = state.graph.view;
        return { x: (e.clientX - r.left - v.x) / v.k, y: (e.clientY - r.top - v.y) / v.k };
      }

      function startSim(alpha) {
        G.alpha = Math.max(G.alpha, alpha);
        if (reduceMotion) {
          let a = G.alpha;
          for (let i = 0; i < 240 && a > 0.01; i++) { simTick(a); a *= 0.97; }
          G.alpha = 0;
          positionGraph();
          if (!state.graph.touched) fitGraph(false);
          return;
        }
        if (G.raf) return;
        const loop = () => {
          simTick(G.alpha);
          G.alpha *= 0.975;
          positionGraph();
          if (G.alpha > 0.012 && state.view === "graph") {
            G.raf = requestAnimationFrame(loop);
          } else {
            G.raf = 0;
            G.alpha = 0;
            if (state.view === "graph" && !state.graph.touched) fitGraph(true);
          }
        };
        G.raf = requestAnimationFrame(loop);
      }

      function stopSim() {
        if (G.raf) cancelAnimationFrame(G.raf);
        G.raf = 0;
      }

      function attachNodeEvents(g, n) {
        g.addEventListener("pointerenter", () => { state.graph.hover = n.id; applyHighlight(); });
        g.addEventListener("pointerleave", () => {
          if (state.graph.hover === n.id) { state.graph.hover = null; applyHighlight(); }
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
          const p = n._p;
          const start = toWorld(e);
          const ox = p.x;
          const oy = p.y;
          let moved = false;
          const move = (ev) => {
            const w = toWorld(ev);
            const dx = w.x - start.x;
            const dy = w.y - start.y;
            if (!moved && Math.hypot(dx, dy) * state.graph.view.k < 4) return;
            moved = true;
            state.graph.touched = true;
            p.fx = ox + dx;
            p.fy = oy + dy;
            p.x = p.fx;
            p.y = p.fy;
            startSim(0.3);
            positionGraph();
          };
          const up = () => {
            window.removeEventListener("pointermove", move);
            window.removeEventListener("pointerup", up);
            window.removeEventListener("pointercancel", up);
            if (moved) { p.fx = null; p.fy = null; startSim(0.2); }
            else selectNode(state.graph.selected === n.id ? null : n.id, false);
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
        zoomAt(e.clientX - r.left, e.clientY - r.top, Math.exp(-e.deltaY * 0.0016));
      }, { passive: false });

      function buildGraph() {
        stopSim();
        const edgesG = $("graph-edges");
        const nodesG = $("graph-nodes");
        const ringsG = $("graph-rings");
        clear(edgesG);
        clear(nodesG);
        clear(ringsG);
        G.key = graphKey();

        const data = graphData();
        const cold = data.nodes.some((n) => !state.pos.has(n.id));
        simSetup(data.nodes, data.edges);
        if (cold) warmLayout(220);

        [140, 280, 420, 560].forEach((r) => ringsG.appendChild(svgEl("circle", { cx: "0", cy: "0", r: String(r) })));

        G.edgeEls = G.simEdges.map((l) => {
          const path = svgEl("path", { class: "g-edge" + (l.e.broken ? " broken" : "") });
          edgesG.appendChild(path);
          return { l: l, el: path };
        });

        G.nodeEls = new Map();
        for (const n of data.nodes) {
          const g = svgEl("g", {
            class: "g-node " + folderKey(n.folder) + (n.missing ? " missing" : ""),
            tabindex: "0",
            role: "button",
            "aria-label": n.label + (n.missing ? ", missing note" : ", " + n.folder),
          });
          const ring = svgEl("circle", { class: "g-ring", r: (n._r + 5).toFixed(1) });
          const dot = svgEl("circle", { class: "g-dot", r: n._r.toFixed(1) });
          const label = svgEl("text", { class: "g-label" });
          const shown = cleanTitle(n.label);
          label.textContent = shown.length > 30 ? shown.slice(0, 28) + "..." : shown;
          g.append(ring, dot, label);
          attachNodeEvents(g, n);
          nodesG.appendChild(g);
          G.nodeEls.set(n.id, { g: g, n: n, t: label });
        }

        const degrees = data.nodes.map((n) => n._deg).sort((a, b) => b - a);
        G.labelDeg = Math.max(2, degrees[Math.min(9, degrees.length - 1)] || 2);

        renderLegend();
        renderGraphStats(data);
        renderGraphTable(data);
        positionGraph();
        applyHighlight();
        if (!state.graph.fitted) fitGraph(false);
        else applyView();
        renderInspector();
        startSim(cold ? 0.35 : 0.12);
      }

      function enterGraph() {
        if (!state.snap) return;
        requestAnimationFrame(() => {
          if (G.key !== graphKey()) buildGraph();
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
        if (focus) {
          neigh.add(focus);
          for (const item of G.edgeEls) {
            if (item.l.s.id === focus) neigh.add(item.l.t.id);
            if (item.l.t.id === focus) neigh.add(item.l.s.id);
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
          const inc = Boolean(focus) && (item.l.s.id === focus || item.l.t.id === focus);
          item.el.classList.toggle("active", inc);
          item.el.classList.toggle("dim", focus ? !inc : (state.query ? !(matches.has(item.l.s.id) && matches.has(item.l.t.id)) : false));
        }
        G.neigh = neigh;
        G.matches = matches;
        updateLabels();
      }

      function updateLabels() {
        const gs = state.graph;
        const focus = gs.hover || gs.selected;
        for (const item of G.nodeEls.values()) {
          const n = item.n;
          const show = gs.labels || gs.view.k >= 1.5 || n._deg >= G.labelDeg ||
            (focus && G.neigh.has(n.id)) || G.matches.has(n.id);
          item.g.classList.toggle("show-label", Boolean(show));
        }
      }

      function selectNode(id, center) {
        state.graph.selected = id;
        applyHighlight();
        renderInspector();
        if (center && id) centerOn(id);
      }

      function ringMark() {
        const s = svgEl("svg", { viewBox: "0 0 48 48", "aria-hidden": "true" });
        s.appendChild(svgEl("circle", { cx: "24", cy: "24", r: "21", fill: "none", stroke: "currentColor", "stroke-width": "1.5", "stroke-dasharray": "3 4" }));
        s.appendChild(svgEl("path", { d: "M16 18L30 15M16 18L24 31M30 15L24 31", fill: "none", stroke: "currentColor", "stroke-width": "1.5", opacity: "0.6" }));
        s.appendChild(svgEl("circle", { cx: "16", cy: "18", r: "3.5", fill: "var(--c-projects)" }));
        s.appendChild(svgEl("circle", { cx: "30", cy: "15", r: "3", fill: "var(--c-decisions)" }));
        s.appendChild(svgEl("circle", { cx: "24", cy: "31", r: "3", fill: "var(--c-runbooks)" }));
        return s;
      }

      function hubButton(n, onClick, showDeg) {
        const li = el("li");
        const b = btn("hub-btn" + (n.missing ? " broken" : ""), "", onClick);
        b.appendChild(fdot(n.folder));
        b.appendChild(el("span", "hub-name", n.label));
        if (showDeg) b.appendChild(el("span", "hub-deg", String(n.in_degree + n.out_degree)));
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
          intro.appendChild(el("h2", "insp-title", "Pick a note"));
          intro.appendChild(el("p", "insp-excerpt", "Click a dot to see what it links to. Double-click opens the note. Drag dots to rearrange."));
          box.appendChild(intro);
          const hubs = graph.nodes.filter((n) => !n.missing).slice()
            .sort((a, b) => (b.in_degree + b.out_degree) - (a.in_degree + a.out_degree)).slice(0, 6);
          if (hubs.length) {
            box.appendChild(el("p", "insp-label", "Most connected"));
            const ul = el("ul", "hub-list");
            hubs.forEach((h) => ul.appendChild(hubButton(h, () => selectNode(h.id, true), true)));
            box.appendChild(ul);
          }
          return;
        }

        const kicker = el("p", "insp-kicker");
        kicker.appendChild(fdot(node.folder));
        kicker.appendChild(el("span", "", folderName(node.folder)));
        box.appendChild(kicker);
        box.appendChild(el("h2", "insp-title", node.label));
        box.appendChild(el("p", "insp-sub", node.missing ? "Linked from notes but not created yet" : node.path));
        const cat = (state.snap.notes || []).find((n) => n.path === node.path);
        if (cat && cat.excerpt) box.appendChild(el("p", "insp-excerpt", cat.excerpt));

        const stats = el("div", "insp-stats");
        [["Links out", node.out_degree], ["Backlinks", node.in_degree]].forEach((pair) => {
          const d = el("div", "insp-stat");
          d.appendChild(el("span", "insp-stat-v", String(pair[1])));
          d.appendChild(el("span", "insp-stat-l", pair[0]));
          stats.appendChild(d);
        });
        box.appendChild(stats);

        const actions = el("div", "insp-actions");
        if (!node.missing && node.path) actions.appendChild(btn("btn primary", "Open note", () => openNote(node.path)));
        if (G.nodeEls.has(node.id)) actions.appendChild(btn("btn", "Center", () => centerOn(node.id)));
        box.appendChild(actions);

        const byId = new Map(graph.nodes.map((n) => [n.id, n]));
        const out = graph.edges.filter((e) => e.source === node.id).map((e) => byId.get(e.target)).filter(Boolean);
        const inc = graph.edges.filter((e) => e.target === node.id).map((e) => byId.get(e.source)).filter(Boolean);
        [["Links to", out], ["Linked from", inc]].forEach((pair) => {
          if (!pair[1].length) return;
          box.appendChild(el("p", "insp-label", pair[0]));
          const ul = el("ul", "hub-list");
          pair[1].forEach((t) => ul.appendChild(hubButton(t, () => selectNode(t.id, true), false)));
          box.appendChild(ul);
        });
      }

      function renderLegend() {
        const box = $("graph-legend");
        clear(box);
        const graph = state.snap.graph || { nodes: [] };
        const counts = new Map();
        graph.nodes.forEach((n) => counts.set(n.folder, (counts.get(n.folder) || 0) + 1));
        const order = Array.from(counts.keys()).sort((a, b) => {
          if (a === "Missing") return 1;
          if (b === "Missing") return -1;
          return counts.get(b) - counts.get(a);
        });
        order.forEach((f) => {
          const on = !state.graph.hidden.has(f);
          const b = btn("chip", "", () => {
            if (on) state.graph.hidden.add(f);
            else state.graph.hidden.delete(f);
            buildGraph();
          });
          b.setAttribute("aria-pressed", String(on));
          b.appendChild(fdot(f));
          b.appendChild(el("span", "", folderName(f)));
          b.appendChild(el("span", "chip-count", String(counts.get(f))));
          box.appendChild(b);
        });
      }

      function renderGraphStats(data) {
        const notes = data.nodes.filter((n) => !n.missing).length;
        const orphans = data.nodes.filter((n) => !n.missing && n.in_degree + n.out_degree === 0).length;
        const broken = data.edges.filter((e) => e.broken).length;
        $("g-stats").textContent = notes + " notes · " + data.edges.length + " links · " + orphans + " orphans" + (broken ? " · " + broken + " broken" : "");
      }

      function renderGraphTable(data) {
        const body = $("g-table-body");
        clear(body);
        const top = data.nodes.slice().sort((a, b) => b._deg - a._deg).slice(0, 12);
        $("g-table-meta").textContent = "top " + top.length + " of " + data.nodes.length;
        if (!top.length) {
          const tr = el("tr");
          const td = el("td", "empty", "No notes to show");
          td.colSpan = 4;
          tr.appendChild(td);
          body.appendChild(tr);
          return;
        }
        for (const n of top) {
          const tr = el("tr");
          const name = el("td");
          const wrap = el("div", "name-cell");
          wrap.appendChild(fdot(n.folder));
          wrap.appendChild(btn("row-link", n.label, () => selectNode(n.id, true)));
          name.appendChild(wrap);
          tr.appendChild(name);
          tr.appendChild(el("td", "", folderName(n.folder)));
          tr.appendChild(el("td", "num", String(n.out_degree)));
          tr.appendChild(el("td", "num", String(n.in_degree)));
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
        buildGraph();
      });

      function zoomCenter(factor) {
        const r = graphSvg.getBoundingClientRect();
        zoomAt(r.width / 2, r.height / 2, factor);
      }

      $("g-zoom-in").addEventListener("click", () => { state.graph.touched = true; zoomCenter(1.25); });
      $("g-zoom-out").addEventListener("click", () => { state.graph.touched = true; zoomCenter(0.8); });
      $("g-fit").addEventListener("click", () => { state.graph.touched = false; fitGraph(true); });

      /* ---------- list views ---------- */

      function renderProjects(snap) {
        const body = $("projects-body");
        clear(body);
        const rows = snap.projects.filter((p) => matchesQuery([p.name, p.status, p.next_step]));
        $("projects-meta").textContent = rows.length + " of " + snap.projects.length;
        if (!rows.length) {
          const tr = el("tr");
          const td = el("td", "empty", "No matching projects");
          td.colSpan = 4;
          tr.appendChild(td);
          body.appendChild(tr);
          return;
        }
        for (const p of rows) {
          const tr = el("tr");
          const name = el("td");
          const wrap = el("div", "name-cell");
          wrap.appendChild(fdot("Projects"));
          wrap.appendChild(btn("row-link", p.name, () => openNote(p.path)));
          name.appendChild(wrap);
          tr.appendChild(name);

          const st = el("td");
          const tag = el("span", "status");
          tag.appendChild(el("span", "dot " + statusDot(p.status)));
          tag.appendChild(el("span", "", p.status));
          st.appendChild(tag);
          tr.appendChild(st);

          const prog = el("td");
          const bar = el("div", "bar");
          bar.style.minWidth = "180px";
          const track = el("div", "bar-track");
          const fill = el("div", "bar-fill" + (p.percent >= 100 ? " done" : ""));
          fill.style.width = Math.max(0, Math.min(100, p.percent)) + "%";
          track.appendChild(fill);
          bar.appendChild(track);
          bar.appendChild(el("span", "bar-num", Math.round(p.percent) + "%"));
          prog.appendChild(bar);
          tr.appendChild(prog);

          const next = el("td", "next");
          appendInline(next, p.next_step || "");
          tr.appendChild(next);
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
        const order = Array.from(groups.keys()).sort((a, b) => (a === "Root" ? -1 : b === "Root" ? 1 : a.localeCompare(b)));
        for (const folder of order) {
          const head = el("li", "group-head");
          head.appendChild(fdot(folder));
          head.appendChild(el("span", "", folder));
          head.appendChild(el("span", "chip-count", String(groups.get(folder).length)));
          list.appendChild(head);
          groups.get(folder)
            .sort((a, b) => a.title.localeCompare(b.title))
            .forEach((n) => list.appendChild(noteRow(n, n.path + (n.modified ? " · edited " + n.modified : ""))));        }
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

      /* ---------- views and loading ---------- */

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
          try { history.replaceState(null, "", "#" + v); } catch (e) { /* file:// may refuse */ }
        }
        if (v === "graph") enterGraph();
        else stopSim();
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
        applyHighlight();
      }

      search.addEventListener("input", onSearch);
      search.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && state.view === "graph" && G.matches.size) {
          const first = Array.from(G.nodeEls.values()).find((item) => G.matches.has(item.n.id));
          if (first) selectNode(first.n.id, true);
        }
      });

      document.addEventListener("keydown", (e) => {
        const tag = (e.target && e.target.tagName) || "";
        const typing = tag === "INPUT" || tag === "TEXTAREA" || (e.target && e.target.isContentEditable);
        if (e.key === "/" && !typing && !dialog.open) {
          e.preventDefault();
          search.focus();
        } else if (e.key === "Escape" && e.target === search) {
          if (search.value) { search.value = ""; onSearch(); } else search.blur();
        } else if (e.key === "Escape" && state.view === "graph" && !typing && !dialog.open && state.graph.selected) {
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
    """Return the complete self-contained HTML page for the local NoteHelm dashboard."""
    bootstrap = ""
    if static_mode and static_payload is not None:
        bootstrap = f"<script>window.__NOTEHELM_STATIC__ = {_safe_json_for_script(static_payload)};</script>"
    return _HTML_TEMPLATE.replace("<!-- __NOTEHELM_BOOTSTRAP__ -->", bootstrap)
