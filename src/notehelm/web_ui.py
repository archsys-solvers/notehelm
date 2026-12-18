"""Minimal web dashboard and 2D/3D Cosmograph-style cluster graph for `notehelm serve`."""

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
        var t = localStorage.getItem("notehelm-theme");
        var q = new URLSearchParams(location.search).get("theme");
        if (q === "light" || q === "dark") t = q;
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
      --graph-hud: rgba(255, 255, 255, 0.88);
      --c-projects: #2563eb;
      --c-decisions: #0d9488;
      --c-runbooks: #d97706;
      --c-learning: #0284c7;
      --c-sources: #65a30d;
      --c-inbox: #78716c;
      --c-root: #334155;
      --c-agents: #64748b;
      --c-archive: #a8a29e;
      --c-other: #6b7280;
      --c-missing: #dc2626;
      --shadow-sm: 0 1px 2px rgba(26, 26, 24, 0.05);
      --shadow-md: 0 8px 24px rgba(26, 26, 24, 0.08);
      --shadow-lg: 0 24px 60px rgba(26, 26, 24, 0.18);
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", Inter, Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --r-sm: 6px;
      --r-md: 10px;
      --r-lg: 14px;
      --ease: cubic-bezier(0.22, 1, 0.36, 1);
    }

    :root:has(> head > meta[name="color-scheme"][content="light"]) {
      color-scheme: light;
    }

    :root:has(> head > meta[name="color-scheme"][content="dark"]),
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
      --graph-bg: #141413;
      --graph-hud: rgba(26, 26, 25, 0.88);
      --c-projects: #60a5fa;
      --c-decisions: #2dd4bf;
      --c-runbooks: #fbbf24;
      --c-learning: #38bdf8;
      --c-sources: #a3e635;
      --c-inbox: #a8a29e;
      --c-root: #e2e8f0;
      --c-agents: #94a3b8;
      --c-archive: #57534e;
      --c-other: #9ca3af;
      --c-missing: #f87171;
      --shadow-sm: none;
      --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.35);
      --shadow-lg: 0 24px 60px rgba(0, 0, 0, 0.55);
    }

    @media (prefers-color-scheme: dark) {
      :root:not([data-theme="light"]):not(:has(> head > meta[name="color-scheme"][content="light"])) {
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
        --graph-bg: #141413;
        --graph-hud: rgba(26, 26, 25, 0.88);
        --c-projects: #60a5fa;
        --c-decisions: #2dd4bf;
        --c-runbooks: #fbbf24;
        --c-learning: #38bdf8;
        --c-sources: #a3e635;
        --c-inbox: #a8a29e;
        --c-root: #e2e8f0;
        --c-agents: #94a3b8;
        --c-archive: #57534e;
        --c-other: #9ca3af;
        --c-missing: #f87171;
        --shadow-sm: none;
        --shadow-md: 0 8px 24px rgba(0, 0, 0, 0.35);
        --shadow-lg: 0 24px 60px rgba(0, 0, 0, 0.55);
      }
    }

    *, *::before, *::after { box-sizing: border-box; }
    [hidden] { display: none !important; }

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

    .mono { font-family: var(--font-mono); font-variant-numeric: tabular-nums; }
    .muted { color: var(--ink-3); }

    .fdot, .cbar-fill { --node-c: var(--c-other); }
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

    /* Minimal App Shell */
    .app {
      min-height: 100vh;
      display: grid;
      grid-template-columns: 232px minmax(0, 1fr);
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
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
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
      gap: 6px;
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

    /* Main Workspace */
    .main {
      width: 100%;
      max-width: 1340px;
      padding: 28px 32px 56px;
    }

    .main:focus { outline: none; }

    .topbar {
      display: flex;
      flex-wrap: wrap;
      align-items: center;
      justify-content: space-between;
      gap: 16px;
      margin-bottom: 20px;
    }

    .page-title {
      margin: 0;
      font-size: 22px;
      font-weight: 600;
      letter-spacing: -0.015em;
    }

    .page-sub {
      margin: 2px 0 0;
      color: var(--ink-2);
      font-size: 13.5px;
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
      width: 240px;
      min-height: 34px;
      padding: 6px 32px 6px 32px;
      border: 1px solid var(--line-strong);
      border-radius: var(--r-sm);
      background: var(--surface);
      color: var(--ink);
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
      border-radius: 4px;
      background: var(--surface-2);
      color: var(--ink-3);
      font-family: var(--font-mono);
      font-size: 11px;
      pointer-events: none;
    }

    .search-input:focus ~ .kbd { opacity: 0; }

    .btn {
      min-height: 34px;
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
      transition: background-color 120ms var(--ease);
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

    /* Cards */
    .card {
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      box-shadow: var(--shadow-sm);
      min-width: 0;
    }

    .card-head {
      min-height: 48px;
      padding: 12px 20px;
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

    /* Simple Overview */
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

    .stat-label { margin: 0 0 6px; color: var(--ink-3); font-size: 12.5px; }

    .stat-value {
      margin: 0;
      font-size: 26px;
      font-weight: 600;
      letter-spacing: -0.02em;
      font-variant-numeric: tabular-nums;
      line-height: 1.1;
    }

    .stat-value .of { color: var(--ink-3); font-weight: 400; }
    .stat-meta { margin: 6px 0 0; color: var(--ink-3); font-size: 12px; }

    .ov-grid {
      display: grid;
      grid-template-columns: minmax(0, 1.55fr) minmax(0, 1fr);
      gap: 16px;
      align-items: start;
    }

    .ov-col { display: flex; flex-direction: column; gap: 16px; min-width: 0; }

    .proj-list, .mini-list, .note-list, .check-list, .hub-list {
      list-style: none;
      margin: 0;
      padding: 0;
    }

    .proj-row {
      padding: 14px 20px;
      display: grid;
      grid-template-columns: minmax(0, 1fr) 172px;
      gap: 4px 20px;
      align-items: center;
      border-bottom: 1px solid var(--line);
    }

    .proj-row:last-child { border-bottom: 0; }
    .proj-name { display: flex; align-items: center; gap: 10px; min-width: 0; }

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
      gap: 10px;
    }

    .bar-track {
      flex: 1;
      height: 5px;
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
      min-width: 42px;
      text-align: right;
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-2);
    }

    .mini-row {
      padding: 11px 20px;
      display: flex;
      align-items: center;
      gap: 10px;
      border-bottom: 1px solid var(--line);
      min-width: 0;
    }

    .mini-row:last-child { border-bottom: 0; }
    .mini-main { min-width: 0; flex: 1; display: flex; flex-direction: column; gap: 1px; }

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

    .map-card { overflow: hidden; }

    .map-btn {
      display: block;
      width: 100%;
      padding: 0;
      border: 0;
      background: var(--graph-bg);
      cursor: pointer;
    }

    .map-btn canvas {
      display: block;
      width: 100%;
      height: 248px;
    }

    .map-meta {
      margin: 0;
      padding: 10px 20px;
      border-top: 1px solid var(--line);
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-3);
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

    /* Responsive Tables */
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
    td.next { color: var(--ink-2); max-width: 440px; }
    .name-cell { display: flex; align-items: center; gap: 10px; }

    @container (width < 560px) {
      .resp-table, .resp-table thead, .resp-table tbody, .resp-table tr, .resp-table th, .resp-table td {
        display: block;
      }
      .resp-table thead { display: none; }
      .resp-table tbody tr { padding: 12px 16px; border-bottom: 1px solid var(--line); }
      .resp-table tbody th, .resp-table tbody td { padding: 4px 0; border: 0; background: transparent; }
      .resp-table tbody td[data-label]::before {
        content: attr(data-label) ": ";
        font-size: 12px;
        color: var(--ink-3);
      }
    }

    /* Filter Chips & Decisions */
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

    .chip[aria-pressed="true"].solid .chip-count { color: inherit; opacity: 0.72; }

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

    /* Cosmograph-inspired 2D/3D Canvas Knowledge Graph */
    .graph-shell {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 304px;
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

    #graph-canvas {
      display: block;
      width: 100%;
      height: clamp(540px, calc(100vh - 180px), 860px);
      touch-action: none;
      cursor: grab;
      user-select: none;
      -webkit-user-select: none;
    }

    #graph-canvas.dragging { cursor: grabbing; }
    #graph-canvas.hovering { cursor: pointer; }

    .graph-hud-top {
      position: absolute;
      top: 12px;
      right: 12px;
      display: flex;
      align-items: center;
      gap: 8px;
      pointer-events: none;
    }

    .graph-hud-top > * { pointer-events: auto; }

    .tool-group {
      display: flex;
      align-items: center;
      gap: 2px;
      padding: 3px;
      background: var(--graph-hud);
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      border: 1px solid var(--line-strong);
      border-radius: var(--r-md);
      box-shadow: var(--shadow-sm);
    }

    .tool-btn {
      min-width: 28px;
      height: 26px;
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
    .tool-btn[aria-pressed="true"] {
      background: var(--primary-bg);
      color: var(--primary-ink);
    }
    .tool-btn.soft[aria-pressed="true"] {
      background: var(--surface-3);
      color: var(--ink);
    }
    .tool-sep { width: 1px; height: 14px; margin: 0 2px; background: var(--line-strong); }

    .graph-tip {
      position: absolute;
      top: 12px;
      left: 12px;
      max-width: 260px;
      padding: 8px 12px;
      background: var(--graph-hud);
      backdrop-filter: blur(8px);
      -webkit-backdrop-filter: blur(8px);
      border: 1px solid var(--line-strong);
      border-radius: var(--r-md);
      box-shadow: var(--shadow-md);
      pointer-events: none;
      opacity: 0;
      transform: translateY(-2px);
      transition: opacity 120ms var(--ease), transform 120ms var(--ease);
    }

    .graph-tip.visible { opacity: 1; transform: translateY(0); }
    .tip-head { display: flex; align-items: center; gap: 6px; font-size: 11.5px; color: var(--ink-3); }
    .tip-name { margin-top: 2px; font-size: 13.5px; font-weight: 600; color: var(--ink); line-height: 1.25; }
    .tip-sub { margin-top: 2px; font-family: var(--font-mono); font-size: 11px; color: var(--ink-2); }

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

    /* Cosmograph Side Analytics & Filter Panel */
    .graph-panel {
      padding: 16px 18px;
      display: flex;
      flex-direction: column;
      gap: 16px;
      background: var(--surface);
      border: 1px solid var(--line);
      border-radius: var(--r-lg);
      box-shadow: var(--shadow-sm);
      min-width: 0;
      max-height: clamp(540px, calc(100vh - 180px), 860px);
      overflow-y: auto;
    }

    .panel-sec {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .panel-head {
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }

    .panel-label {
      margin: 0;
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-3);
    }

    /* Cosmograph Category Bar Filters */
    .cluster-bars {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .cbar-btn {
      position: relative;
      width: 100%;
      height: 28px;
      padding: 0 8px;
      display: flex;
      align-items: center;
      gap: 8px;
      border: 0;
      border-radius: var(--r-sm);
      background: var(--surface-2);
      overflow: hidden;
      cursor: pointer;
      text-align: left;
      transition: opacity 120ms var(--ease);
    }

    .cbar-btn[aria-pressed="false"] { opacity: 0.4; }
    .cbar-btn:hover { box-shadow: inset 0 0 0 1px var(--line-strong); }

    .cbar-fill {
      position: absolute;
      inset: 0 auto 0 0;
      background: var(--node-c);
      opacity: 0.16;
      pointer-events: none;
    }

    .cbar-name {
      position: relative;
      flex: 1;
      font-size: 12.5px;
      font-weight: 500;
      color: var(--ink);
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }

    .cbar-count {
      position: relative;
      font-family: var(--font-mono);
      font-size: 11.5px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-2);
    }

    /* Cosmograph Degree Histogram */
    .deg-hist {
      height: 52px;
      padding: 6px 6px 0;
      display: flex;
      align-items: flex-end;
      gap: 4px;
      background: var(--surface-2);
      border-radius: var(--r-sm);
    }

    .hist-col {
      flex: 1;
      height: 100%;
      padding: 0;
      border: 0;
      background: transparent;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: flex-end;
      gap: 3px;
      cursor: pointer;
    }

    .hist-bar {
      width: 100%;
      min-height: 3px;
      border-radius: 2px 2px 0 0;
      background: var(--accent);
      opacity: 0.72;
      transition: opacity 120ms var(--ease);
    }

    .hist-col.inactive .hist-bar {
      background: var(--ink-3);
      opacity: 0.22;
    }

    .hist-col:hover .hist-bar { opacity: 1; }

    .hist-lbl {
      font-family: var(--font-mono);
      font-size: 10px;
      color: var(--ink-3);
      line-height: 1.2;
      padding-bottom: 3px;
    }

    /* Selected Node Inspector inside Panel */
    .insp-box {
      padding-top: 12px;
      border-top: 1px solid var(--line);
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .insp-kicker {
      margin: 0;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
      color: var(--ink-3);
      font-size: 12px;
    }

    .insp-kicker-left { display: inline-flex; align-items: center; gap: 6px; }
    .insp-title { margin: 0; font-size: 16px; font-weight: 600; letter-spacing: -0.01em; overflow-wrap: anywhere; line-height: 1.25; }
    .insp-sub { margin: -4px 0 0; font-family: var(--font-mono); font-size: 11.5px; color: var(--ink-3); overflow-wrap: anywhere; }
    .insp-excerpt { margin: 0; color: var(--ink-2); font-size: 13px; }
    .insp-actions { display: flex; flex-wrap: wrap; gap: 6px; }

    .hub-list { display: flex; flex-direction: column; gap: 2px; margin: 0 -6px; }

    .hub-btn {
      width: 100%;
      min-height: 28px;
      padding: 4px 6px;
      display: flex;
      align-items: center;
      gap: 8px;
      border: 0;
      border-radius: var(--r-sm);
      background: transparent;
      text-align: left;
      cursor: pointer;
    }

    .hub-btn:hover { background: var(--surface-2); }
    .hub-btn.broken .hub-name { color: var(--err); }
    .hub-name { flex: 1; min-width: 0; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font-size: 13px; }
    .hub-deg { font-family: var(--font-mono); font-size: 11.5px; color: var(--ink-3); font-variant-numeric: tabular-nums; }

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

    /* Note Dialog */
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
      .graph-panel { max-height: none; }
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
      .doctor-grid { grid-template-columns: 1fr; }
      .search-input { width: 180px; }
      .proj-row { grid-template-columns: 1fr; }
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
          <circle cx="350.75" cy="161.25" r="18" fill="#D97706"/>
          <path d="M 212 186 L 278 186 L 314 222 L 314 312 A 14 14 0 0 1 300 326 L 212 326 A 14 14 0 0 1 198 312 L 198 200 A 14 14 0 0 1 212 186 Z" fill="#0F172A"/>
          <path d="M 278 186 L 278 214 Q 278 222 286 222 L 314 222 Z" fill="#D97706"/>
        </svg>
        <div style="min-width:0">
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
            <section class="card" aria-labelledby="ov-dec-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-dec-h">Recent decisions</h2>
                <button type="button" class="link-btn" data-goto="decisions">Timeline</button>
              </div>
              <ol class="mini-list" id="ov-decisions"></ol>
            </section>
          </div>
          <div class="ov-col">
            <section class="card map-card" aria-labelledby="ov-map-h">
              <div class="card-head">
                <h2 class="card-title" id="ov-map-h">Knowledge graph</h2>
                <button type="button" class="link-btn" data-goto="graph">Open graph</button>
              </div>
              <button type="button" class="map-btn" id="ov-map-btn" aria-label="Open the knowledge graph">
                <canvas id="ov-map" aria-hidden="true"></canvas>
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
            <canvas id="graph-canvas" role="img" aria-label="Interactive 2D and 3D cluster knowledge graph"></canvas>
            <div class="graph-tip" id="graph-tip" aria-hidden="true"></div>
            <div class="graph-hud-top">
              <div class="tool-group" role="group" aria-label="Graph dimension">
                <button type="button" class="tool-btn" id="g-dim-2d" aria-pressed="true">2D</button>
                <button type="button" class="tool-btn" id="g-dim-3d" aria-pressed="false">3D</button>
              </div>
              <div class="tool-group" role="toolbar" aria-label="Graph controls">
                <button type="button" class="tool-btn soft" id="g-labels" aria-pressed="false">Labels</button>
                <button type="button" class="tool-btn soft" id="g-orphans" aria-pressed="false">Unlinked</button>
                <span class="tool-sep" aria-hidden="true"></span>
                <button type="button" class="tool-btn icon" id="g-zoom-out" aria-label="Zoom out">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14"/></svg>
                </button>
                <button type="button" class="tool-btn icon" id="g-fit" aria-label="Fit graph">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 9V4h5M20 9V4h-5M4 15v5h5M20 15v5h-5"/></svg>
                </button>
                <button type="button" class="tool-btn icon" id="g-zoom-in" aria-label="Zoom in">
                  <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M5 12h14M12 5v14"/></svg>
                </button>
              </div>
            </div>
            <div class="graph-foot">
              <span id="g-stats"></span>
              <span class="g-hint" id="g-hint">drag to move · scroll to zoom · double-click to open</span>
            </div>
          </div>

          <aside class="graph-panel" aria-label="Graph clusters and filters">
            <div class="panel-sec">
              <div class="panel-head">
                <p class="panel-label">Clusters</p>
                <button type="button" class="link-btn" id="g-reset-clusters" hidden>Show all</button>
              </div>
              <div class="cluster-bars" id="graph-legend" role="group" aria-label="Filter clusters"></div>
            </div>

            <div class="panel-sec">
              <div class="panel-head">
                <p class="panel-label">Connections</p>
                <span class="card-meta" id="g-deg-label">all</span>
              </div>
              <div class="deg-hist" id="g-deg-hist" role="group" aria-label="Filter by minimum connections"></div>
            </div>

            <div class="insp-box" id="inspector"></div>
          </aside>
        </div>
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
      const urlParams = new URLSearchParams(location.search);
      const initDim = urlParams.get("dim") === "3d" ? "3d" : "2d";

      const VIEWS = ["overview", "projects", "decisions", "inbox", "graph", "doctor", "notes"];
      const VIEW_META = {
        overview: ["Overview", "Your vault at a glance"],
        projects: ["Projects", "Hubs and milestone progress from 10 Projects/"],
        decisions: ["Decisions", "Recorded choices from 30 Decisions/, newest first"],
        inbox: ["Inbox", "Quick captures waiting in 00 Inbox/"],
        graph: ["Knowledge graph", "Cluster visualization and interactive filters across your vault"],
        doctor: ["Vault doctor", "Links, secrets, Git safety, and agent files"],
        notes: ["All notes", "Every Markdown note in the vault, by folder"],
      };

      const FOLDER_ORDER = ["Projects", "Decisions", "Runbooks", "Learning", "Sources", "Root", "Inbox", "Agents", "Archive", "Missing"];

      const PALETTE = {
        light: {
          bg: "#fbfaf8",
          ink: "#1a1a18",
          ink2: "#57564f",
          ink3: "#8a8980",
          edgeAlpha: 0.24,
          haloAlpha: 0.08,
          Projects: "#2563eb",
          Decisions: "#0d9488",
          Runbooks: "#d97706",
          Learning: "#0284c7",
          Sources: "#65a30d",
          Inbox: "#78716c",
          Root: "#334155",
          Agents: "#64748b",
          Archive: "#a8a29e",
          Missing: "#dc2626",
          other: "#6b7280",
        },
        dark: {
          bg: "#141413",
          ink: "#ecebe6",
          ink2: "#aeada5",
          ink3: "#7c7b74",
          edgeAlpha: 0.3,
          haloAlpha: 0.11,
          Projects: "#60a5fa",
          Decisions: "#2dd4bf",
          Runbooks: "#fbbf24",
          Learning: "#38bdf8",
          Sources: "#a3e635",
          Inbox: "#a8a29e",
          Root: "#e2e8f0",
          Agents: "#94a3b8",
          Archive: "#57534e",
          Missing: "#f87171",
          other: "#9ca3af",
        },
      };

      const state = {
        snap: null,
        view: "overview",
        query: "",
        decFilter: "all",
        noteOpen: null,
        coords: new Map(),
        graph: {
          dim: initDim,
          hidden: new Set(),
          minDeg: 0,
          focusHop: false,
          labels: false,
          orphans: false,
          selected: null,
          hover: null,
          cam: { x: 0, y: 0, k: 1, yaw: 0.48, pitch: 0.32, spin: true },
          fitted: false,
          touched: false,
        },
      };

      const G = {
        key: null,
        nodes: [],
        edges: [],
        proj: [],
        clusters: [],
        neigh: new Set(),
        outIds: new Set(),
        inIds: new Set(),
        matches: new Set(),
        raf: 0,
        spinRaf: 0,
        alpha: 0,
      };

      /* ---------- Helpers ---------- */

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
      function emptyItem(tag, text) { return el(tag || "li", "empty", text); }

      function statusDot(status) {
        const s = String(status || "").toLowerCase();
        if (s.includes("active") || s.includes("confirm") || s.includes("done")) return "ok";
        if (s.includes("wait") || s.includes("propos") || s.includes("block")) return "warn";
        if (s.includes("replace") || s.includes("archiv")) return "";
        return "accent";
      }

      function hexToRgba(hex, alpha) {
        const h = hex.replace("#", "");
        const r = parseInt(h.slice(0, 2), 16);
        const g = parseInt(h.slice(2, 4), 16);
        const b = parseInt(h.slice(4, 6), 16);
        return "rgba(" + r + "," + g + "," + b + "," + alpha + ")";
      }

      /* ---------- Theme ---------- */

      const rootEl = document.documentElement;
      const metaScheme = $("meta-color-scheme");
      const osDarkMedia = window.matchMedia("(prefers-color-scheme: dark)");

      function currentTheme() {
        const explicit = rootEl.dataset.theme;
        if (explicit === "light" || explicit === "dark") return explicit;
        return osDarkMedia.matches ? "dark" : "light";
      }

      function pal() {
        return PALETTE[currentTheme()];
      }

      function clusterColor(folder) {
        const p = pal();
        return p[folder] || p.other;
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
        drawMiniMap();
        if (state.view === "graph") drawGraph();
      }

      function syncThemeButton() {
        const dark = currentTheme() === "dark";
        $("theme-label").textContent = dark ? "Light theme" : "Dark theme";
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

      osDarkMedia.addEventListener("change", () => {
        syncThemeButton();
        drawMiniMap();
        if (state.view === "graph") drawGraph();
      });

      window.addEventListener("storage", (ev) => {
        if (ev.key === "notehelm-theme") applyStoredTheme(ev.newValue);
      });

      /* ---------- Safe Markdown (DOM nodes only) ---------- */

      const INLINE = /(`[^`]+`|\*\*[^*]+\*\*|\[\[[^\]|]+(?:\|[^\]]+)?\]\]|\[[^\]]+\]\(https?:[^)\s]+\))/g;

      function stripBadgesAndHtml(raw) {
        return String(raw || "")
          .replace(/\[!\[[^\]]*\]\([^)\n]*\)\]\([^)\n]*\)/g, "")
          .replace(/!\[[^\]]*\]\([^)\n]*\)/g, "")
          .replace(/<[^>]+>/g, "")
          .replace(/\[\s*\]\([^)\n]*\)/g, "");
      }

      function appendInline(parent, raw) {
        const text = stripBadgesAndHtml(raw).replace(/\s{2,}/g, " ").trim();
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
          const cleanedLine = stripBadgesAndHtml(t).trim();
          if (!cleanedLine) { i++; continue; }
          const p = el("p");
          appendInline(p, cleanedLine);
          container.appendChild(p);
          i++;
        }
        flush();
      }

      /* ---------- Note Dialog ---------- */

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
        state.graph.hidden.clear();
        state.graph.minDeg = 0;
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

      /* ---------- Sidebar & Simple Overview ---------- */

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
        stats.appendChild(statCard("Milestones", s.milestones_done, s.milestones_total, pct(s.milestones_done, s.milestones_total) + "% across " + s.project_count + " projects"));
        stats.appendChild(statCard("Notes", s.note_count, null, (s.edge_count || 0) + " wiki-links"));
        stats.appendChild(statCard("Decisions", s.decision_count, null, confirmed + " confirmed"));
        stats.appendChild(statCard("Inbox", s.inbox_count, null, s.inbox_count ? "waiting to sort" : "clear"));

        const projects = $("ov-projects");
        clear(projects);
        const rows = snap.projects.filter((p) => matchesQuery([p.name, p.status, p.next_step]));
        if (!rows.length) projects.appendChild(emptyItem("li", state.query ? "No projects match" : "No project hubs yet"));
        rows.forEach((p) => projects.appendChild(projectRow(p)));

        const decs = $("ov-decisions");
        clear(decs);
        const recentDecs = snap.decisions.slice().sort((a, b) => (b.date_ts || 0) - (a.date_ts || 0)).slice(0, 4);
        if (!recentDecs.length) decs.appendChild(emptyItem("li", "No decisions recorded"));
        recentDecs.forEach((d) => decs.appendChild(miniRow({ folder: "Decisions", title: d.title, sub: String(d.status || "").split("(")[0].trim(), meta: d.date, onClick: () => openNote(d.path) })));

        const health = $("ov-health");
        clear(health);
        healthRows(snap).forEach((r) => health.appendChild(checkRow(r[0], r[1], r[2])));

        ensureSpatialLayout();
        drawMiniMap();
      }

      /* ---------- Cosmograph Spatial Cluster Force Engine (O(N) Grid + 2D/3D) ---------- */

      function nodeRadius(n) {
        if (n.missing) return 4.5;
        const d = n.in_degree + n.out_degree;
        if (n.folder === "Projects") return Math.min(15, 7.5 + Math.sqrt(d) * 2.1);
        return Math.min(13, 4.8 + Math.sqrt(d) * 1.95);
      }

      function ensureSpatialLayout() {
        if (!state.snap) return;
        const graph = state.snap.graph || { nodes: [], edges: [] };
        if (!graph.nodes.length) return;
        if (!graph.nodes.some((n) => !state.coords.has(n.id))) return;

        // Assign distinct 3D semantic cluster centers by folder + primary linked project
        const folders = Array.from(new Set(graph.nodes.map((n) => n.folder))).sort((a, b) => {
          const ia = FOLDER_ORDER.indexOf(a);
          const ib = FOLDER_ORDER.indexOf(b);
          return (ia === -1 ? 99 : ia) - (ib === -1 ? 99 : ib);
        });

        const anchors = new Map();
        const nonCenter = folders.filter((f) => f !== "Projects");
        anchors.set("Projects", { x: 0, y: 0, z: 0 });
        nonCenter.forEach((f, idx) => {
          const a = -Math.PI / 2 + (idx / Math.max(1, nonCenter.length)) * Math.PI * 2;
          const r = f === "Missing" ? 235 : f === "Agents" ? 255 : 168;
          const z = ((idx % 3) - 1) * 95;
          anchors.set(f, { x: Math.cos(a) * r, y: Math.sin(a) * r, z: z });
        });

        const sim = graph.nodes.map((n, i) => {
          const existing = state.coords.get(n.id);
          if (existing) {
            return { n: n, x: existing.x, y: existing.y, z: existing.z, vx: 0, vy: 0, vz: 0, r: nodeRadius(n), deg: n.in_degree + n.out_degree };
          }
          const an = anchors.get(n.folder) || { x: 0, y: 0, z: 0 };
          const phi = i * 2.399963;
          const rad = 22 + Math.sqrt(i + 1) * 14;
          const zz = an.z + Math.sin(i * 1.71) * 44;
          return {
            n: n,
            x: an.x + Math.cos(phi) * rad,
            y: an.y + Math.sin(phi) * rad,
            z: zz,
            vx: 0,
            vy: 0,
            vz: 0,
            r: nodeRadius(n),
            deg: n.in_degree + n.out_degree,
          };
        });

        const byId = new Map(sim.map((s) => [s.n.id, s]));
        const links = graph.edges.map((e) => ({ s: byId.get(e.source), t: byId.get(e.target) })).filter((l) => l.s && l.t);

        // Fast spatial-hashed force simulation (scales cleanly to thousands of nodes)
        const cell = 135;
        let alpha = 1.0;
        for (let iter = 0; iter < 240; iter++) {
          const grid = new Map();
          for (let i = 0; i < sim.length; i++) {
            const s = sim[i];
            if (s.deg === 0 && s.n.folder !== "Projects") continue;
            const gx = Math.floor(s.x / cell);
            const gy = Math.floor(s.y / cell);
            const key = gx + "," + gy;
            let bucket = grid.get(key);
            if (!bucket) { bucket = []; grid.set(key, bucket); }
            bucket.push(s);
          }

          for (let i = 0; i < sim.length; i++) {
            const a = sim[i];
            if (a.deg === 0 && a.n.folder !== "Projects") continue;
            const gx = Math.floor(a.x / cell);
            const gy = Math.floor(a.y / cell);
            for (let ox = -1; ox <= 1; ox++) {
              for (let oy = -1; oy <= 1; oy++) {
                const bucket = grid.get((gx + ox) + "," + (gy + oy));
                if (!bucket) continue;
                for (let k = 0; k < bucket.length; k++) {
                  const b = bucket[k];
                  if (b === a) continue;
                  let dx = a.x - b.x;
                  let dy = a.y - b.y;
                  let dz = (a.z - b.z) * 0.45;
                  let d2 = dx * dx + dy * dy + dz * dz;
                  if (d2 < 0.05) { dx = 0.4; dy = -0.3; d2 = 0.25; }
                  if (d2 > 32000) continue;
                  const d = Math.sqrt(d2);
                  let rep = (1950 * alpha) / d2;
                  const minSep = a.r + b.r + (a.n.folder === b.n.folder ? 26 : 38);
                  if (d < minSep) rep += (minSep - d) * 0.22;
                  a.vx += (dx / d) * rep;
                  a.vy += (dy / d) * rep;
                  a.vz += (dz / d) * rep * 0.5;
                }
              }
            }
          }

          for (let i = 0; i < links.length; i++) {
            const l = links[i];
            const dx = l.t.x - l.s.x;
            const dy = l.t.y - l.s.y;
            const dz = l.t.z - l.s.z;
            const d = Math.sqrt(dx * dx + dy * dy + dz * dz * 0.35) || 1;
            const sameCluster = l.s.n.folder === l.t.n.folder;
            const rest = (sameCluster ? 64 : 104) + l.s.r + l.t.r;
            const f = (d - rest) * 0.046 * alpha;
            const fx = (dx / d) * f;
            const fy = (dy / d) * f;
            const fz = (dz / d) * f * 0.6;
            l.s.vx += fx; l.s.vy += fy; l.s.vz += fz;
            l.t.vx -= fx; l.t.vy -= fy; l.t.vz -= fz;
          }

          for (let i = 0; i < sim.length; i++) {
            const s = sim[i];
            if (s.deg === 0 && s.n.folder !== "Projects") continue;
            const an = anchors.get(s.n.folder) || { x: 0, y: 0, z: 0 };
            s.vx += ((an.x - s.x) * 0.015 - s.x * 0.002) * alpha;
            s.vy += ((an.y - s.y) * 0.015 - s.y * 0.002) * alpha;
            s.vz += ((an.z - s.z) * 0.018 - s.z * 0.004) * alpha;
            s.vx *= 0.58; s.vy *= 0.58; s.vz *= 0.58;
            const sp = Math.hypot(s.vx, s.vy);
            if (sp > 20) { s.vx *= 20 / sp; s.vy *= 20 / sp; }
            s.x += s.vx; s.y += s.vy; s.z += s.vz;
          }
          alpha *= 0.982;
        }

        // Park unlinked notes along an outer arc when shown
        let outerR = 175;
        sim.forEach((s) => {
          if (s.deg > 0 || s.n.folder === "Projects") outerR = Math.max(outerR, Math.hypot(s.x, s.y) + 64);
        });
        const unlinked = sim.filter((s) => s.deg === 0 && s.n.folder !== "Projects");
        unlinked.forEach((s, idx) => {
          const span = Math.min(Math.PI * 1.15, unlinked.length * 0.24);
          const ang = Math.PI / 2 - span / 2 + (unlinked.length === 1 ? span / 2 : (idx / (unlinked.length - 1)) * span);
          s.x = Math.cos(ang) * outerR;
          s.y = Math.sin(ang) * outerR;
          s.z = -50 + (idx % 3) * 40;
        });

        sim.forEach((s) => state.coords.set(s.n.id, { x: s.x, y: s.y, z: s.z }));
      }

      function computeClusters(nodes, projectedMap) {
        const groups = new Map();
        for (const n of nodes) {
          if (n.missing) continue;
          const p = projectedMap.get(n.id);
          if (!p) continue;
          if (!groups.has(n.folder)) groups.set(n.folder, []);
          groups.get(n.folder).push(p);
        }
        const out = [];
        for (const [folder, pts] of groups.entries()) {
          if (pts.length < 2) continue;
          let cx = 0, cy = 0;
          for (const p of pts) { cx += p.sx; cy += p.sy; }
          cx /= pts.length;
          cy /= pts.length;
          let maxD = 28;
          for (const p of pts) {
            const d = Math.hypot(p.sx - cx, p.sy - cy) + p.sr * 2.2;
            if (d > maxD) maxD = d;
          }
          out.push({ folder: folder, cx: cx, cy: cy, r: Math.min(260, maxD + 22), count: pts.length });
        }
        return out;
      }

      /* ---------- Overview Mini Cosmograph Canvas ---------- */

      function drawMiniMap() {
        const canvas = $("ov-map");
        if (!canvas || !state.snap) return;
        const fullGraph = state.snap.graph || { nodes: [], edges: [] };
        const meta = $("ov-map-meta");
        if (!fullGraph.nodes.length) {
          meta.textContent = "No notes to map yet";
          return;
        }
        ensureSpatialLayout();

        const connected = fullGraph.nodes.filter((n) => n.in_degree + n.out_degree > 0 || n.folder === "Projects");
        const nodes = connected.length ? connected : fullGraph.nodes;
        const idSet = new Set(nodes.map((n) => n.id));
        const edges = fullGraph.edges.filter((e) => idSet.has(e.source) && idSet.has(e.target));

        const rect = canvas.getBoundingClientRect();
        const w = Math.max(280, rect.width || 380);
        const h = Math.max(200, rect.height || 248);
        const dpr = Math.min(2, window.devicePixelRatio || 1);
        canvas.width = Math.round(w * dpr);
        canvas.height = Math.round(h * dpr);
        const ctx = canvas.getContext("2d");
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const pTheme = pal();
        ctx.fillStyle = pTheme.bg;
        ctx.fillRect(0, 0, w, h);

        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        for (const n of nodes) {
          const c = state.coords.get(n.id);
          if (!c) continue;
          const r = nodeRadius(n);
          x0 = Math.min(x0, c.x - r); x1 = Math.max(x1, c.x + r);
          y0 = Math.min(y0, c.y - r); y1 = Math.max(y1, c.y + r);
        }
        const pad = 34;
        const k = Math.min((w - pad * 2) / Math.max(1, x1 - x0), (h - pad * 2) / Math.max(1, y1 - y0));
        const ox = w / 2 - ((x0 + x1) / 2) * k;
        const oy = h / 2 - ((y0 + y1) / 2) * k;

        const pMap = new Map();
        for (const n of nodes) {
          const c = state.coords.get(n.id) || { x: 0, y: 0 };
          pMap.set(n.id, { sx: c.x * k + ox, sy: c.y * k + oy, sr: Math.max(3, nodeRadius(n) * Math.min(1.05, Math.sqrt(k))) });
        }

        // Soft cluster glows
        for (const cl of computeClusters(nodes, pMap)) {
          const col = clusterColor(cl.folder);
          const grad = ctx.createRadialGradient(cl.cx, cl.cy, 4, cl.cx, cl.cy, cl.r);
          grad.addColorStop(0, hexToRgba(col, pTheme.haloAlpha));
          grad.addColorStop(1, hexToRgba(col, 0));
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(cl.cx, cl.cy, cl.r, 0, Math.PI * 2);
          ctx.fill();
        }

        // Gradient filaments
        const byId = new Map(nodes.map((n) => [n.id, n]));
        for (const e of edges) {
          const sn = byId.get(e.source);
          const tn = byId.get(e.target);
          const ps = pMap.get(e.source);
          const pt = pMap.get(e.target);
          if (!sn || !tn || !ps || !pt) continue;
          const dx = pt.sx - ps.sx;
          const dy = pt.sy - ps.sy;
          const mx = (ps.sx + pt.sx) / 2 - dy * 0.1;
          const my = (ps.sy + pt.sy) / 2 + dx * 0.1;
          const g = ctx.createLinearGradient(ps.sx, ps.sy, pt.sx, pt.sy);
          g.addColorStop(0, hexToRgba(clusterColor(sn.folder), pTheme.edgeAlpha));
          g.addColorStop(1, hexToRgba(clusterColor(tn.folder), pTheme.edgeAlpha));
          ctx.strokeStyle = g;
          ctx.lineWidth = 1.1;
          ctx.beginPath();
          ctx.moveTo(ps.sx, ps.sy);
          ctx.quadraticCurveTo(mx, my, pt.sx, pt.sy);
          ctx.stroke();
        }

        // Nodes
        for (const n of nodes) {
          const pt = pMap.get(n.id);
          const col = clusterColor(n.folder);
          if (n.folder === "Projects") {
            ctx.fillStyle = hexToRgba(col, 0.18);
            ctx.beginPath();
            ctx.arc(pt.sx, pt.sy, pt.sr + 3.5, 0, Math.PI * 2);
            ctx.fill();
          }
          ctx.fillStyle = col;
          ctx.beginPath();
          ctx.arc(pt.sx, pt.sy, pt.sr, 0, Math.PI * 2);
          ctx.fill();
        }

        // Collision-free top labels (avoiding both other labels and other node circles)
        ctx.font = "500 11px " + getComputedStyle(document.body).fontFamily;
        ctx.textAlign = "center";
        ctx.textBaseline = "top";
        const nodeBoxes = nodes.map((n) => {
          const pt = pMap.get(n.id);
          return { id: n.id, x0: pt.sx - pt.sr - 2, x1: pt.sx + pt.sr + 2, y0: pt.sy - pt.sr - 2, y1: pt.sy + pt.sr + 2 };
        });
        const placed = [];
        const sorted = nodes.filter((n) => !n.missing).slice()
          .sort((a, b) => (b.folder === "Projects") - (a.folder === "Projects") || (b.in_degree + b.out_degree) - (a.in_degree + a.out_degree));
        for (const n of sorted) {
          if (placed.length >= 5) break;
          const pt = pMap.get(n.id);
          const raw = cleanTitle(n.label);
          const txt = raw.length > 20 ? raw.slice(0, 18) + "..." : raw;
          const tw = ctx.measureText(txt).width + 8;
          const lx = pt.sx;
          const ly = pt.sy + pt.sr + 4;
          if (lx - tw / 2 < 6 || lx + tw / 2 > w - 6 || ly + 14 > h - 4) continue;
          const box = { x0: lx - tw / 2, x1: lx + tw / 2, y0: ly - 1, y1: ly + 13 };
          const hitsLabel = placed.some((q) => !(box.x1 < q.x0 || box.x0 > q.x1 || box.y1 < q.y0 || box.y0 > q.y1));
          const hitsDot = nodeBoxes.some((q) => q.id !== n.id && !(box.x1 < q.x0 || box.x0 > q.x1 || box.y1 < q.y0 || box.y0 > q.y1));
          if (hitsLabel || hitsDot) continue;
          placed.push(box);
          ctx.lineWidth = 3;
          ctx.strokeStyle = pTheme.bg;
          ctx.strokeText(txt, lx, ly);
          ctx.fillStyle = pTheme.ink;
          ctx.fillText(txt, lx, ly);
        }

        const totalNotes = fullGraph.nodes.filter((n) => !n.missing).length;
        const clustersCount = new Set(nodes.map((n) => n.folder)).size;
        meta.textContent = totalNotes + " notes · " + fullGraph.edges.length + " links · " + clustersCount + " clusters";
      }

      /* ---------- Full 2D / 3D Cosmograph Canvas Engine ---------- */

      const graphCanvas = $("graph-canvas");
      const graphTip = $("graph-tip");

      function graphKey() {
        return [
          state.snap ? state.snap.generated_at : "",
          Array.from(state.graph.hidden).sort().join(","),
          state.graph.orphans,
          state.graph.minDeg,
          state.graph.focusHop ? (state.graph.selected || "") : "",
        ].join("|");
      }

      function filteredGraphData() {
        const g = state.snap.graph || { nodes: [], edges: [] };
        let nodes = g.nodes.filter((n) => !state.graph.hidden.has(n.folder));
        if (!state.graph.orphans) {
          nodes = nodes.filter((n) => n.in_degree + n.out_degree > 0 || n.folder === "Projects" || n.id === state.graph.selected);
        }
        if (state.graph.minDeg > 0) {
          nodes = nodes.filter((n) => (n.in_degree + n.out_degree) >= state.graph.minDeg || n.id === state.graph.selected);
        }
        if (state.graph.focusHop && state.graph.selected) {
          const keep = new Set([state.graph.selected]);
          for (const e of g.edges) {
            if (e.source === state.graph.selected) keep.add(e.target);
            if (e.target === state.graph.selected) keep.add(e.source);
          }
          nodes = nodes.filter((n) => keep.has(n.id));
        }
        const ids = new Set(nodes.map((n) => n.id));
        const edges = g.edges.filter((e) => ids.has(e.source) && ids.has(e.target));
        return { nodes: nodes, edges: edges };
      }

      function projectPoint(coord, w, h) {
        const cam = state.graph.cam;
        if (state.graph.dim === "3d") {
          const cy = Math.cos(cam.yaw);
          const sy = Math.sin(cam.yaw);
          const cp = Math.cos(cam.pitch);
          const sp = Math.sin(cam.pitch);
          const x1 = coord.x * cy - coord.z * sy;
          const z1 = coord.x * sy + coord.z * cy;
          const y2 = coord.y * cp - z1 * sp;
          const z2 = coord.y * sp + z1 * cp;
          const fov = 720;
          const depth = Math.max(120, fov + z2);
          const persp = (fov / depth) * cam.k;
          return {
            sx: w / 2 + cam.x + x1 * persp,
            sy: h / 2 + cam.y + y2 * persp,
            z: z2,
            scale: persp,
            fog: Math.max(0.32, Math.min(1, 1.18 - (z2 + 260) / 720)),
          };
        }
        return {
          sx: w / 2 + cam.x + coord.x * cam.k,
          sy: h / 2 + cam.y + coord.y * cam.k,
          z: 0,
          scale: cam.k,
          fog: 1,
        };
      }

      function fitCamera() {
        const rect = graphCanvas.getBoundingClientRect();
        if (!rect.width || !G.nodes.length) return;
        let maxSpanX = 80, maxSpanY = 80;
        let cx = 0, cy = 0;
        for (const n of G.nodes) {
          const c = state.coords.get(n.id) || { x: 0, y: 0 };
          cx += c.x; cy += c.y;
        }
        cx /= G.nodes.length;
        cy /= G.nodes.length;
        for (const n of G.nodes) {
          const c = state.coords.get(n.id) || { x: 0, y: 0, z: 0 };
          const r = state.graph.dim === "3d" ? Math.hypot(c.x, c.z) + 24 : Math.abs(c.x - cx) + 24;
          const ry = state.graph.dim === "3d" ? Math.hypot(c.y, c.z * 0.5) + 28 : Math.abs(c.y - cy) + 28;
          if (r > maxSpanX) maxSpanX = r;
          if (ry > maxSpanY) maxSpanY = ry;
        }
        const pad = 64;
        const kx = (rect.width - pad * 2) / (maxSpanX * 2);
        const ky = (rect.height - pad * 2) / (maxSpanY * 2);
        const k = Math.max(0.35, Math.min(1.65, Math.min(kx, ky)));
        state.graph.cam.k = k;
        if (state.graph.dim === "3d") {
          state.graph.cam.x = 0;
          state.graph.cam.y = 0;
        } else {
          state.graph.cam.x = -cx * k;
          state.graph.cam.y = -cy * k;
        }
        state.graph.fitted = true;
        drawGraph();
      }

      function computeFocusSets() {
        const focus = state.graph.hover || state.graph.selected;
        const neigh = new Set();
        const outIds = new Set();
        const inIds = new Set();
        if (focus) {
          neigh.add(focus);
          for (const e of G.edges) {
            if (e.source === focus) { neigh.add(e.target); outIds.add(e.target); }
            if (e.target === focus) { neigh.add(e.source); inIds.add(e.source); }
          }
        }
        const matches = new Set();
        if (state.query) {
          for (const n of G.nodes) {
            if (matchesQuery([n.label, n.path || "", n.folder])) matches.add(n.id);
          }
        }
        G.neigh = neigh;
        G.outIds = outIds;
        G.inIds = inIds;
        G.matches = matches;
      }

      function drawArrowTip(ctx, x0, y0, x1, y1, rTarget, color, alpha) {
        const dx = x1 - x0;
        const dy = y1 - y0;
        const d = Math.hypot(dx, dy);
        if (d < rTarget + 10) return;
        const ux = dx / d;
        const uy = dy / d;
        const tx = x1 - ux * (rTarget + 2.5);
        const ty = y1 - uy * (rTarget + 2.5);
        const sz = 5.5;
        ctx.save();
        ctx.strokeStyle = hexToRgba(color, alpha);
        ctx.lineWidth = 1.6;
        ctx.beginPath();
        ctx.moveTo(tx - ux * sz - uy * sz * 0.58, ty - uy * sz + ux * sz * 0.58);
        ctx.lineTo(tx, ty);
        ctx.lineTo(tx - ux * sz + uy * sz * 0.58, ty - uy * sz - ux * sz * 0.58);
        ctx.stroke();
        ctx.restore();
      }

      function drawGraph() {
        if (!graphCanvas || !state.snap) return;
        const rect = graphCanvas.getBoundingClientRect();
        const w = rect.width;
        const h = rect.height;
        if (!w || !h) return;

        const dpr = Math.min(2, window.devicePixelRatio || 1);
        if (graphCanvas.width !== Math.round(w * dpr) || graphCanvas.height !== Math.round(h * dpr)) {
          graphCanvas.width = Math.round(w * dpr);
          graphCanvas.height = Math.round(h * dpr);
        }
        const ctx = graphCanvas.getContext("2d");
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

        const pTheme = pal();
        ctx.fillStyle = pTheme.bg;
        ctx.fillRect(0, 0, w, h);

        // Subtle coordinate dot field
        const step = 28;
        ctx.fillStyle = currentTheme() === "dark" ? "rgba(236,235,230,0.055)" : "rgba(26,26,24,0.065)";
        const offX = ((state.graph.cam.x % step) + step) % step;
        const offY = ((state.graph.cam.y % step) + step) % step;
        for (let gx = offX; gx < w; gx += step) {
          for (let gy = offY; gy < h; gy += step) {
            ctx.fillRect(gx, gy, 1.2, 1.2);
          }
        }

        if (!G.nodes.length) return;
        computeFocusSets();
        const focus = state.graph.hover || state.graph.selected;
        const hasQuery = Boolean(state.query);

        const pMap = new Map();
        const projList = [];
        for (const n of G.nodes) {
          const c = state.coords.get(n.id) || { x: 0, y: 0, z: 0 };
          const pr = projectPoint(c, w, h);
          const baseR = nodeRadius(n);
          const sr = Math.max(3.2, baseR * Math.pow(Math.max(0.4, pr.scale), 0.55));
          const item = { n: n, sx: pr.sx, sy: pr.sy, z: pr.z, sr: sr, fog: pr.fog };
          pMap.set(n.id, item);
          projList.push(item);
        }

        // 1. Cosmograph soft cluster radial fields + subtle cluster watermarks
        const clusters = computeClusters(G.nodes, pMap);
        for (const cl of clusters) {
          const col = clusterColor(cl.folder);
          const grad = ctx.createRadialGradient(cl.cx, cl.cy, 6, cl.cx, cl.cy, cl.r);
          grad.addColorStop(0, hexToRgba(col, focus ? pTheme.haloAlpha * 0.45 : pTheme.haloAlpha));
          grad.addColorStop(1, hexToRgba(col, 0));
          ctx.fillStyle = grad;
          ctx.beginPath();
          ctx.arc(cl.cx, cl.cy, cl.r, 0, Math.PI * 2);
          ctx.fill();
        }

        // Sort nodes back-to-front in 3D mode
        if (state.graph.dim === "3d") {
          projList.sort((a, b) => b.z - a.z);
        }
        G.proj = projList;

        // 2. Gradient-blended curved cluster filaments
        const byId = new Map(G.nodes.map((n) => [n.id, n]));
        for (const e of G.edges) {
          const ps = pMap.get(e.source);
          const pt = pMap.get(e.target);
          const sn = byId.get(e.source);
          const tn = byId.get(e.target);
          if (!ps || !pt || !sn || !tn) continue;

          const active = focus && (e.source === focus || e.target === focus);
          const qMatch = hasQuery && G.matches.has(e.source) && G.matches.has(e.target);
          const dimmed = focus ? !active : (hasQuery ? !qMatch : false);

          const dx = pt.sx - ps.sx;
          const dy = pt.sy - ps.sy;
          const mx = (ps.sx + pt.sx) / 2 - dy * 0.09;
          const my = (ps.sy + pt.sy) / 2 + dx * 0.09;

          const c0 = clusterColor(sn.folder);
          const c1 = clusterColor(tn.folder);
          const fog = Math.min(ps.fog, pt.fog);
          const alpha = active ? 0.88 : dimmed ? 0.045 : pTheme.edgeAlpha * fog;

          ctx.save();
          if (e.broken) ctx.setLineDash([4, 4]);
          const grad = ctx.createLinearGradient(ps.sx, ps.sy, pt.sx, pt.sy);
          grad.addColorStop(0, hexToRgba(c0, alpha));
          grad.addColorStop(1, hexToRgba(c1, alpha));
          ctx.strokeStyle = grad;
          ctx.lineWidth = active ? 2.1 : 1.2;
          ctx.beginPath();
          ctx.moveTo(ps.sx, ps.sy);
          ctx.quadraticCurveTo(mx, my, pt.sx, pt.sy);
          ctx.stroke();
          ctx.restore();

          if (active) {
            drawArrowTip(ctx, mx, my, pt.sx, pt.sy, pt.sr, c1, 0.92);
          }
        }

        // 3. Multi-layer luminous nodes
        for (const item of projList) {
          const n = item.n;
          const id = n.id;
          const isFocus = focus === id;
          const isSel = state.graph.selected === id;
          const isNeigh = focus && G.neigh.has(id);
          const isMatch = hasQuery && G.matches.has(id);
          const dimmed = focus ? !isNeigh : (hasQuery ? !isMatch : false);

          const col = clusterColor(n.folder);
          const alpha = dimmed ? 0.14 : item.fog;

          // Ambient hub glow
          if (!dimmed && (n.folder === "Projects" || isFocus || isSel || (n.in_degree + n.out_degree) >= 4)) {
            ctx.fillStyle = hexToRgba(col, isFocus || isSel ? 0.26 : 0.15 * alpha);
            ctx.beginPath();
            ctx.arc(item.sx, item.sy, item.sr + (isFocus || isSel ? 6 : 4), 0, Math.PI * 2);
            ctx.fill();
          }

          if (n.missing) {
            ctx.save();
            ctx.strokeStyle = hexToRgba(col, alpha);
            ctx.lineWidth = 1.6;
            ctx.setLineDash([3, 2]);
            ctx.beginPath();
            ctx.arc(item.sx, item.sy, item.sr, 0, Math.PI * 2);
            ctx.stroke();
            ctx.restore();
          } else {
            ctx.fillStyle = hexToRgba(col, alpha);
            ctx.beginPath();
            ctx.arc(item.sx, item.sy, item.sr, 0, Math.PI * 2);
            ctx.fill();

            ctx.strokeStyle = hexToRgba(pTheme.bg, dimmed ? 0.3 : 0.85);
            ctx.lineWidth = 1.6;
            ctx.stroke();
          }

          if (isSel || isFocus || isMatch) {
            ctx.strokeStyle = hexToRgba(isMatch && !isSel ? pTheme.ink : col, 0.95);
            ctx.lineWidth = 1.8;
            ctx.beginPath();
            ctx.arc(item.sx, item.sy, item.sr + 3.5, 0, Math.PI * 2);
            ctx.stroke();
          }
        }

        // 4. Subtle cluster centroid watermarks when zoomed out
        const fontStack = getComputedStyle(document.body).fontFamily;
        if (!focus && state.graph.cam.k <= 1.2) {
          ctx.font = "600 11px " + fontStack;
          ctx.textAlign = "center";
          ctx.textBaseline = "middle";
          for (const cl of clusters) {
            ctx.fillStyle = hexToRgba(clusterColor(cl.folder), currentTheme() === "dark" ? 0.34 : 0.38);
            ctx.fillText(folderName(cl.folder), cl.cx, cl.cy - cl.r + 12);
          }
        }

        // 5. Screen-space collision-culled labels (avoiding both labels and node dots)
        const dotBoxes = projList.map((p) => ({
          id: p.n.id,
          x0: p.sx - p.sr - 2,
          x1: p.sx + p.sr + 2,
          y0: p.sy - p.sr - 2,
          y1: p.sy + p.sr + 2,
        }));
        const labelCands = projList.slice().sort((a, b) => {
          const pa = (a.n.id === focus ? 1000 : 0) + (G.matches.has(a.n.id) ? 500 : 0) + (focus && G.neigh.has(a.n.id) ? 250 : 0) + (a.n.folder === "Projects" ? 100 : 0) + (a.n.in_degree + a.n.out_degree);
          const pb = (b.n.id === focus ? 1000 : 0) + (G.matches.has(b.n.id) ? 500 : 0) + (focus && G.neigh.has(b.n.id) ? 250 : 0) + (b.n.folder === "Projects" ? 100 : 0) + (b.n.in_degree + b.n.out_degree);
          return pb - pa;
        });

        const placed = [];
        for (const item of labelCands) {
          const n = item.n;
          const deg = n.in_degree + n.out_degree;
          const must = n.id === focus || G.matches.has(n.id);
          const eligible = state.graph.labels || must || (focus ? G.neigh.has(n.id) : (n.folder === "Projects" || deg >= 2 || state.graph.cam.k >= 1.35));
          if (!eligible) continue;
          if (focus && !G.neigh.has(n.id) && !state.graph.labels) continue;

          const isBold = n.id === focus || n.id === state.graph.selected || n.folder === "Projects";
          ctx.font = (isBold ? "600 12px " : "500 11.5px ") + fontStack;
          const raw = cleanTitle(n.label);
          const txt = raw.length > 28 ? raw.slice(0, 26) + "..." : raw;
          const tw = ctx.measureText(txt).width + 10;
          const th = 16;
          const lx = item.sx;
          const ly = item.sy + item.sr + 4;
          if (lx < -20 || lx > w + 20 || ly < 0 || ly > h - 18) continue;

          const box = { x0: lx - tw / 2, x1: lx + tw / 2, y0: ly, y1: ly + th };
          const hitsLabel = placed.some((q) => !(box.x1 < q.x0 || box.x0 > q.x1 || box.y1 < q.y0 || box.y0 > q.y1));
          const hitsDot = dotBoxes.some((q) => q.id !== n.id && !(box.x1 < q.x0 || box.x0 > q.x1 || box.y1 < q.y0 || box.y0 > q.y1));
          if (!must && !state.graph.labels && (hitsLabel || hitsDot)) {
            continue;
          }
          placed.push(box);

          ctx.textAlign = "center";
          ctx.textBaseline = "top";
          ctx.lineWidth = 3.4;
          ctx.lineJoin = "round";
          ctx.strokeStyle = hexToRgba(pTheme.bg, 0.92);
          ctx.strokeText(txt, lx, ly);
          ctx.fillStyle = hexToRgba(isBold ? pTheme.ink : pTheme.ink2, Math.max(0.45, item.fog));
          ctx.fillText(txt, lx, ly);
        }
      }

      /* ---------- Hit testing & 2D/3D Canvas Interaction ---------- */

      function hitNodeAt(clientX, clientY) {
        const rect = graphCanvas.getBoundingClientRect();
        const mx = clientX - rect.left;
        const my = clientY - rect.top;
        // Iterate front-to-back (reverse of painter's order)
        for (let i = G.proj.length - 1; i >= 0; i--) {
          const item = G.proj[i];
          const hitR = Math.max(10, item.sr + 4);
          if (Math.hypot(mx - item.sx, my - item.sy) <= hitR) return item.n;
        }
        return null;
      }

      function showHoverTip(node) {
        if (!node) {
          graphTip.classList.remove("visible");
          return;
        }
        clear(graphTip);
        const head = el("div", "tip-head");
        head.appendChild(fdot(node.folder));
        head.appendChild(el("span", "", folderName(node.folder) + (node.status ? " · " + node.status : "")));
        graphTip.appendChild(head);
        graphTip.appendChild(el("div", "tip-name", cleanTitle(node.label)));
        graphTip.appendChild(el("div", "tip-sub", node.out_degree + " links out · " + node.in_degree + " backlinks"));
        graphTip.classList.add("visible");
      }

      graphCanvas.addEventListener("pointermove", (e) => {
        if (graphCanvas.classList.contains("dragging")) return;
        const hit = hitNodeAt(e.clientX, e.clientY);
        const nextId = hit ? hit.id : null;
        graphCanvas.classList.toggle("hovering", Boolean(hit));
        if (nextId !== state.graph.hover) {
          state.graph.hover = nextId;
          showHoverTip(hit);
          drawGraph();
        }
      });

      graphCanvas.addEventListener("pointerleave", () => {
        if (state.graph.hover) {
          state.graph.hover = null;
          showHoverTip(null);
          drawGraph();
        }
      });

      graphCanvas.addEventListener("dblclick", (e) => {
        const hit = hitNodeAt(e.clientX, e.clientY);
        if (hit && hit.path) {
          selectNode(hit.id, false);
          openNote(hit.path);
        }
      });

      graphCanvas.addEventListener("pointerdown", (e) => {
        if (e.button !== 0) return;
        const hit = hitNodeAt(e.clientX, e.clientY);
        const cam = state.graph.cam;
        cam.spin = false;
        const sx = e.clientX;
        const sy = e.clientY;
        let moved = false;

        if (hit && state.graph.dim === "2d") {
          const coord = state.coords.get(hit.id) || { x: 0, y: 0, z: 0 };
          const ox = coord.x;
          const oy = coord.y;
          graphCanvas.classList.add("dragging");
          const onMove = (ev) => {
            const dx = ev.clientX - sx;
            const dy = ev.clientY - sy;
            if (!moved && Math.hypot(dx, dy) < 4) return;
            moved = true;
            state.graph.touched = true;
            coord.x = ox + dx / cam.k;
            coord.y = oy + dy / cam.k;
            drawGraph();
          };
          const onUp = () => {
            graphCanvas.classList.remove("dragging");
            window.removeEventListener("pointermove", onMove);
            window.removeEventListener("pointerup", onUp);
            if (!moved) selectNode(state.graph.selected === hit.id ? null : hit.id, false);
            else drawMiniMap();
          };
          window.addEventListener("pointermove", onMove);
          window.addEventListener("pointerup", onUp);
          return;
        }

        const ox = cam.x;
        const oy = cam.y;
        const oYaw = cam.yaw;
        const oPitch = cam.pitch;
        graphCanvas.classList.add("dragging");
        const onMove = (ev) => {
          const dx = ev.clientX - sx;
          const dy = ev.clientY - sy;
          if (!moved && Math.hypot(dx, dy) < 3) return;
          moved = true;
          state.graph.touched = true;
          if (state.graph.dim === "3d" && !ev.shiftKey) {
            cam.yaw = oYaw + dx * 0.0075;
            cam.pitch = Math.max(-1.25, Math.min(1.25, oPitch + dy * 0.0075));
          } else {
            cam.x = ox + dx;
            cam.y = oy + dy;
          }
          drawGraph();
        };
        const onUp = () => {
          graphCanvas.classList.remove("dragging");
          window.removeEventListener("pointermove", onMove);
          window.removeEventListener("pointerup", onUp);
          if (!moved) {
            if (hit) selectNode(state.graph.selected === hit.id ? null : hit.id, false);
            else if (state.graph.selected) selectNode(null, false);
          }
        };
        window.addEventListener("pointermove", onMove);
        window.addEventListener("pointerup", onUp);
      });

      graphCanvas.addEventListener("wheel", (e) => {
        e.preventDefault();
        state.graph.touched = true;
        const cam = state.graph.cam;
        const factor = Math.exp(-e.deltaY * 0.0016);
        const k2 = Math.max(0.25, Math.min(3.6, cam.k * factor));
        if (state.graph.dim === "2d") {
          const rect = graphCanvas.getBoundingClientRect();
          const mx = e.clientX - rect.left - rect.width / 2;
          const my = e.clientY - rect.top - rect.height / 2;
          const ratio = k2 / cam.k;
          cam.x = mx - (mx - cam.x) * ratio;
          cam.y = my - (my - cam.y) * ratio;
        }
        cam.k = k2;
        drawGraph();
      }, { passive: false });

      function start3DSpin() {
        stop3DSpin();
        if (reduceMotion || state.graph.dim !== "3d" || !state.graph.cam.spin) return;
        const tick = () => {
          if (state.view !== "graph" || state.graph.dim !== "3d" || !state.graph.cam.spin) {
            G.spinRaf = 0;
            return;
          }
          state.graph.cam.yaw += 0.0022;
          drawGraph();
          G.spinRaf = requestAnimationFrame(tick);
        };
        G.spinRaf = requestAnimationFrame(tick);
      }

      function stop3DSpin() {
        if (G.spinRaf) { cancelAnimationFrame(G.spinRaf); G.spinRaf = 0; }
      }

      /* ---------- Cosmograph Side Analytics Filters & Inspector ---------- */

      function renderClusterBars() {
        const box = $("graph-legend");
        clear(box);
        const graph = state.snap.graph || { nodes: [] };
        const counts = new Map();
        let maxC = 1;
        graph.nodes.forEach((n) => {
          if (!state.graph.orphans && n.in_degree + n.out_degree === 0 && n.folder !== "Projects") return;
          const c = (counts.get(n.folder) || 0) + 1;
          counts.set(n.folder, c);
          if (c > maxC) maxC = c;
        });

        $("g-reset-clusters").hidden = state.graph.hidden.size === 0;

        const order = Array.from(counts.keys()).sort((a, b) => counts.get(b) - counts.get(a));
        order.forEach((f) => {
          const on = !state.graph.hidden.has(f);
          const c = counts.get(f);
          const row = btn("cbar-btn", "", () => {
            if (on) state.graph.hidden.add(f);
            else state.graph.hidden.delete(f);
            state.graph.fitted = false;
            rebuildGraphView();
          });
          row.setAttribute("aria-pressed", String(on));
          const fill = el("span", "cbar-fill " + folderKey(f));
          fill.style.width = Math.round((c / maxC) * 100) + "%";
          row.appendChild(fill);
          row.appendChild(fdot(f));
          row.appendChild(el("span", "cbar-name", folderName(f)));
          row.appendChild(el("span", "cbar-count", String(c)));
          box.appendChild(row);
        });
      }

      $("g-reset-clusters").addEventListener("click", () => {
        state.graph.hidden.clear();
        state.graph.fitted = false;
        rebuildGraphView();
      });

      function renderDegreeHistogram() {
        const hist = $("g-deg-hist");
        clear(hist);
        const graph = state.snap.graph || { nodes: [] };
        const pool = graph.nodes.filter((n) => !state.graph.hidden.has(n.folder) && (state.graph.orphans || n.in_degree + n.out_degree > 0 || n.folder === "Projects"));
        const buckets = [
          { min: 0, label: "0", count: 0 },
          { min: 1, label: "1", count: 0 },
          { min: 2, label: "2", count: 0 },
          { min: 3, label: "3", count: 0 },
          { min: 4, label: "4+", count: 0 },
        ];
        pool.forEach((n) => {
          const d = n.in_degree + n.out_degree;
          buckets[Math.min(4, d)].count++;
        });
        const maxB = Math.max(1, ...buckets.map((b) => b.count));

        $("g-deg-label").textContent = state.graph.minDeg > 0 ? ">= " + state.graph.minDeg + " links" : "all";

        buckets.forEach((b) => {
          if (b.min === 0 && !state.graph.orphans && b.count === 0) return;
          const col = btn("hist-col" + (b.min < state.graph.minDeg ? " inactive" : ""), "", () => {
            state.graph.minDeg = state.graph.minDeg === b.min ? 0 : b.min;
            state.graph.fitted = false;
            rebuildGraphView();
          });
          col.title = "Filter notes with >= " + b.min + " connections (" + b.count + ")";
          const bar = el("span", "hist-bar");
          bar.style.height = Math.max(4, Math.round((b.count / maxB) * 32)) + "px";
          col.appendChild(bar);
          col.appendChild(el("span", "hist-lbl", b.label));
          hist.appendChild(col);
        });
      }

      function hubButton(n, onClick, rightText) {
        const li = el("li");
        const b = btn("hub-btn" + (n.missing ? " broken" : ""), "", onClick);
        b.appendChild(fdot(n.folder));
        b.appendChild(el("span", "hub-name", cleanTitle(n.label)));
        if (rightText !== undefined) b.appendChild(el("span", "hub-deg", String(rightText)));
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
          box.appendChild(el("p", "panel-label", "Top hubs"));
          const hubs = G.nodes.filter((n) => !n.missing).slice()
            .sort((a, b) => (b.in_degree + b.out_degree) - (a.in_degree + a.out_degree)).slice(0, 7);
          const ul = el("ul", "hub-list");
          hubs.forEach((h) => ul.appendChild(hubButton(h, () => selectNode(h.id, true), h.in_degree + h.out_degree)));
          box.appendChild(ul);
          return;
        }

        const kicker = el("div", "insp-kicker");
        const left = el("span", "insp-kicker-left");
        left.appendChild(fdot(node.folder));
        left.appendChild(el("span", "", folderName(node.folder)));
        kicker.appendChild(left);
        kicker.appendChild(btn("link-btn", "Clear", () => selectNode(null, false)));
        box.appendChild(kicker);

        box.appendChild(el("h2", "insp-title", cleanTitle(node.label)));
        box.appendChild(el("p", "insp-sub", node.missing ? "Missing target note" : node.path));
        if (node.excerpt) {
          const ex = el("p", "insp-excerpt");
          appendInline(ex, node.excerpt);
          box.appendChild(ex);
        }

        const actions = el("div", "insp-actions");
        if (!node.missing && node.path) actions.appendChild(btn("btn primary", "Open note", () => openNote(node.path)));
        actions.appendChild(btn("btn", state.graph.focusHop ? "All clusters" : "Isolate cluster", () => {
          state.graph.focusHop = !state.graph.focusHop;
          state.graph.fitted = false;
          rebuildGraphView();
        }));
        box.appendChild(actions);

        const byId = new Map(graph.nodes.map((n) => [n.id, n]));
        const out = graph.edges.filter((e) => e.source === node.id).map((e) => byId.get(e.target)).filter(Boolean);
        const inc = graph.edges.filter((e) => e.target === node.id).map((e) => byId.get(e.source)).filter(Boolean);
        [["Links to", out], ["Linked from", inc]].forEach((pair) => {
          if (!pair[1].length) return;
          box.appendChild(el("p", "panel-label", pair[0] + " (" + pair[1].length + ")"));
          const ul = el("ul", "hub-list");
          pair[1].forEach((t) => ul.appendChild(hubButton(t, () => selectNode(t.id, true))));
          box.appendChild(ul);
        });
      }

      function selectNode(id, center) {
        state.graph.selected = id;
        if (!id && state.graph.focusHop) {
          state.graph.focusHop = false;
          state.graph.fitted = false;
          rebuildGraphView();
          return;
        }
        if (center && id && state.coords.has(id) && state.graph.dim === "2d") {
          const c = state.coords.get(id);
          const k = Math.max(state.graph.cam.k, 1.15);
          state.graph.cam.k = k;
          state.graph.cam.x = -c.x * k;
          state.graph.cam.y = -c.y * k;
        }
        renderInspector();
        drawGraph();
      }

      function rebuildGraphView() {
        if (!state.snap) return;
        ensureSpatialLayout();
        const data = filteredGraphData();
        G.nodes = data.nodes;
        G.edges = data.edges;
        G.key = graphKey();

        renderClusterBars();
        renderDegreeHistogram();
        renderInspector();

        const clustersCount = new Set(data.nodes.map((n) => n.folder)).size;
        $("g-stats").textContent = data.nodes.length + " nodes · " + data.edges.length + " links · " + clustersCount + " clusters";
        $("g-hint").textContent = state.graph.dim === "3d"
          ? "drag to orbit 3D · scroll to zoom · click node to inspect"
          : "drag to move · scroll to zoom · double-click to open";

        if (!state.graph.fitted) fitCamera();
        else drawGraph();
      }

      function setDimension(dim) {
        state.graph.dim = dim;
        $("g-dim-2d").setAttribute("aria-pressed", String(dim === "2d"));
        $("g-dim-3d").setAttribute("aria-pressed", String(dim === "3d"));
        state.graph.cam.spin = dim === "3d";
        state.graph.fitted = false;
        rebuildGraphView();
        if (dim === "3d") start3DSpin();
        else stop3DSpin();
      }

      $("g-dim-2d").addEventListener("click", () => setDimension("2d"));
      $("g-dim-3d").addEventListener("click", () => setDimension("3d"));

      $("g-labels").addEventListener("click", (e) => {
        state.graph.labels = !state.graph.labels;
        e.currentTarget.setAttribute("aria-pressed", String(state.graph.labels));
        drawGraph();
      });

      $("g-orphans").addEventListener("click", (e) => {
        state.graph.orphans = !state.graph.orphans;
        e.currentTarget.setAttribute("aria-pressed", String(state.graph.orphans));
        state.graph.fitted = false;
        rebuildGraphView();
      });

      $("g-zoom-in").addEventListener("click", () => {
        state.graph.cam.k = Math.min(3.6, state.graph.cam.k * 1.25);
        drawGraph();
      });
      $("g-zoom-out").addEventListener("click", () => {
        state.graph.cam.k = Math.max(0.25, state.graph.cam.k * 0.8);
        drawGraph();
      });
      $("g-fit").addEventListener("click", () => {
        state.graph.cam.yaw = 0.48;
        state.graph.cam.pitch = 0.32;
        fitCamera();
      });

      window.addEventListener("resize", () => {
        drawMiniMap();
        if (state.view === "graph") drawGraph();
      });

      /* ---------- Projects, Decisions, Inbox, Notes, Doctor ---------- */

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
          const name = el("th");
          name.scope = "row";
          const wrap = el("div", "name-cell");
          wrap.appendChild(fdot("Projects"));
          wrap.appendChild(btn("row-link", p.name, () => openNote(p.path)));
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
          bar.appendChild(el("span", "bar-num", Math.round(p.percent) + "%"));
          prog.appendChild(bar);
          tr.appendChild(prog);

          const next = el("td", "next");
          next.dataset.label = "Next step";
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
          if (d.excerpt) {
            const ex = el("p", "tl-excerpt");
            appendInline(ex, d.excerpt);
            bodyEl.appendChild(ex);
          }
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
        if (n.excerpt) {
          const ex = el("p", "note-excerpt");
          appendInline(ex, n.excerpt);
          li.appendChild(ex);
        }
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

      /* ---------- Views & Loading ---------- */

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
        if (v === "graph") {
          requestAnimationFrame(() => {
            rebuildGraphView();
            if (state.graph.dim === "3d") start3DSpin();
          });
        } else {
          stop3DSpin();
          if (v === "overview") requestAnimationFrame(drawMiniMap);
        }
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
        if (state.view === "graph") rebuildGraphView();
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
        state.coords.clear();
        state.graph.fitted = false;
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
        if (state.view === "graph") drawGraph();
      }

      search.addEventListener("input", onSearch);
      search.addEventListener("keydown", (e) => {
        if (e.key === "Enter" && state.view === "graph" && G.matches.size) {
          const first = G.nodes.find((n) => G.matches.has(n.id));
          if (first) selectNode(first.id, true);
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

      $("g-dim-2d").setAttribute("aria-pressed", String(state.graph.dim === "2d"));
      $("g-dim-3d").setAttribute("aria-pressed", String(state.graph.dim === "3d"));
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
