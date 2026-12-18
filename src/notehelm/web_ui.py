"""Editorial light HTML/CSS/JS shell for `notehelm serve` (zero external dependencies)."""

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
  <title>NoteHelm · Local Second Brain</title>
  <style>
    :root {
      --bg: #fafaf8;
      --surface: #ffffff;
      --surface-subtle: #f4f4f0;
      --border: rgba(20, 20, 19, 0.09);
      --border-strong: rgba(20, 20, 19, 0.16);
      --ink: #141413;
      --ink-secondary: #52524e;
      --ink-muted: #787872;
      --accent: #1e56c5;
      --accent-soft: rgba(30, 86, 197, 0.09);
      --ok: #0f766e;
      --ok-soft: rgba(15, 118, 110, 0.1);
      --warn: #b45309;
      --warn-soft: rgba(180, 83, 9, 0.1);
      --err: #b91c1c;
      --err-soft: rgba(185, 28, 28, 0.1);
      --font-sans: -apple-system, BlinkMacSystemFont, "Segoe UI", "Inter", Helvetica, Arial, sans-serif;
      --font-mono: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      --radius-sm: 6px;
      --radius-md: 10px;
      --radius-lg: 14px;
      --ease: cubic-bezier(0.2, 0, 0, 1);
    }

    *, *::before, *::after { box-sizing: border-box; }

    html, body {
      margin: 0;
      padding: 0;
      background: var(--bg);
      color: var(--ink);
      font-family: var(--font-sans);
      font-size: 15px;
      line-height: 1.55;
      -webkit-font-smoothing: antialiased;
    }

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
      padding: 8px 14px;
      background: var(--ink);
      color: var(--surface);
      border-radius: var(--radius-sm);
      text-decoration: none;
      font-size: 14px;
    }

    :where(a, button, input, [tabindex]):focus-visible {
      outline: 2px solid var(--accent);
      outline-offset: 2px;
    }

    .app {
      min-height: 100vh;
      display: grid;
      grid-template-columns: 248px minmax(0, 1fr);
    }

    /* Sidebar */
    .sidebar {
      background: var(--surface);
      border-right: 1px solid var(--border);
      padding: 20px 16px;
      display: flex;
      flex-direction: column;
      gap: 24px;
      position: sticky;
      top: 0;
      height: 100vh;
      overflow-y: auto;
    }

    .brand {
      display: flex;
      align-items: center;
      gap: 10px;
      padding: 4px 8px;
    }

    .brand-name {
      font-size: 16px;
      font-weight: 600;
      color: var(--ink);
      line-height: 1.2;
    }

    .brand-vault {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-muted);
    }

    .nav-list {
      list-style: none;
      margin: 0;
      padding: 0;
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .nav-btn {
      width: 100%;
      min-height: 36px;
      padding: 6px 10px;
      border: 1px solid transparent;
      border-radius: var(--radius-sm);
      background: transparent;
      color: var(--ink-secondary);
      font: inherit;
      font-size: 14px;
      font-weight: 500;
      display: flex;
      align-items: center;
      gap: 10px;
      cursor: pointer;
      text-align: left;
      position: relative;
      transition: background-color 140ms var(--ease), color 140ms var(--ease);
    }

    .nav-btn:hover {
      background: var(--surface-subtle);
      color: var(--ink);
    }

    .nav-btn[aria-current="page"] {
      background: var(--surface-subtle);
      border-color: var(--border);
      color: var(--ink);
    }

    .nav-btn[aria-current="page"]::before {
      content: "";
      position: absolute;
      left: 0;
      top: 8px;
      bottom: 8px;
      width: 3px;
      border-radius: 2px;
      background: var(--accent);
    }

    .nav-icon {
      width: 16px;
      height: 16px;
      flex: none;
      color: var(--ink-muted);
    }

    .nav-btn[aria-current="page"] .nav-icon {
      color: var(--accent);
    }

    .nav-count {
      margin-left: auto;
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-muted);
    }

    .sidebar-foot {
      margin-top: auto;
      padding-top: 16px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 8px;
      font-size: 12px;
      color: var(--ink-muted);
    }

    .health-pill {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 13px;
      color: var(--ink-secondary);
    }

    .dot {
      width: 8px;
      height: 8px;
      border-radius: 50%;
      flex: none;
      display: inline-block;
    }

    .dot.ok { background: var(--ok); }
    .dot.warn { background: var(--warn); }
    .dot.err { background: var(--err); }
    .dot.accent { background: var(--accent); }

    /* Main area */
    .main {
      padding: 28px 32px 48px;
      max-width: 1200px;
      width: 100%;
    }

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
      color: var(--ink);
    }

    .page-sub {
      margin: 4px 0 0;
      font-size: 14px;
      color: var(--ink-secondary);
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
      min-height: 36px;
      padding: 6px 12px 6px 32px;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--ink);
      font: inherit;
      font-size: 14px;
    }

    .search-icon {
      position: absolute;
      left: 10px;
      width: 15px;
      height: 15px;
      color: var(--ink-muted);
      pointer-events: none;
    }

    .btn {
      min-height: 36px;
      padding: 6px 12px;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-sm);
      background: var(--surface);
      color: var(--ink);
      font: inherit;
      font-size: 13px;
      font-weight: 500;
      cursor: pointer;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      transition: background-color 140ms var(--ease), border-color 140ms var(--ease);
    }

    .btn:hover {
      background: var(--surface-subtle);
    }

    /* Summary strip */
    .stats {
      display: grid;
      grid-template-columns: repeat(4, minmax(0, 1fr));
      gap: 12px;
      margin-bottom: 24px;
    }

    .stat {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-md);
      padding: 16px 20px;
    }

    .stat-label {
      font-size: 13px;
      color: var(--ink-secondary);
      margin: 0 0 6px;
    }

    .stat-value {
      font-size: 24px;
      font-weight: 600;
      font-variant-numeric: tabular-nums;
      letter-spacing: -0.02em;
      color: var(--ink);
      margin: 0;
    }

    .stat-meta {
      margin: 4px 0 0;
      font-size: 12px;
      font-family: var(--font-mono);
      color: var(--ink-muted);
    }

    /* View containers */
    .view[hidden] { display: none; }

    .panel {
      background: var(--surface);
      border: 1px solid var(--border);
      border-radius: var(--radius-lg);
      overflow: hidden;
    }

    .panel-head {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
    }

    .panel-title {
      margin: 0;
      font-size: 15px;
      font-weight: 600;
    }

    .panel-meta {
      font-size: 13px;
      color: var(--ink-muted);
      font-variant-numeric: tabular-nums;
    }

    /* Projects table */
    .table-wrap {
      overflow-x: auto;
    }

    table {
      width: 100%;
      border-collapse: collapse;
      text-align: left;
    }

    caption {
      text-align: left;
      padding: 0;
    }

    th {
      padding: 12px 20px;
      font-size: 12px;
      font-weight: 500;
      color: var(--ink-muted);
      border-bottom: 1px solid var(--border);
      background: var(--bg);
      white-space: nowrap;
    }

    td {
      padding: 14px 20px;
      border-bottom: 1px solid var(--border);
      vertical-align: middle;
      font-size: 14px;
    }

    tbody tr:last-child td { border-bottom: 0; }

    tbody tr:hover {
      background: var(--bg);
    }

    .row-link {
      background: none;
      border: 0;
      padding: 0;
      font: inherit;
      font-weight: 500;
      color: var(--ink);
      cursor: pointer;
      text-align: left;
    }

    .row-link:hover {
      color: var(--accent);
      text-decoration: underline;
    }

    .status-tag {
      display: inline-flex;
      align-items: center;
      gap: 6px;
      font-size: 13px;
      color: var(--ink-secondary);
      white-space: nowrap;
    }

    .bar-wrap {
      display: flex;
      align-items: center;
      gap: 10px;
      min-width: 168px;
    }

    .bar-track {
      flex: 1;
      height: 6px;
      border-radius: 3px;
      background: var(--surface-subtle);
      overflow: hidden;
    }

    .bar-fill {
      height: 100%;
      border-radius: 3px;
      background: var(--accent);
    }

    .bar-fill.high { background: var(--ok); }
    .bar-fill.low { background: var(--warn); }

    .bar-num {
      font-family: var(--font-mono);
      font-size: 12px;
      font-variant-numeric: tabular-nums;
      color: var(--ink-secondary);
      min-width: 72px;
      text-align: right;
    }

    .next-cell {
      color: var(--ink-secondary);
      max-width: 380px;
    }

    /* Decisions timeline */
    .timeline {
      list-style: none;
      margin: 0;
      padding: 8px 20px 20px;
      display: flex;
      flex-direction: column;
    }

    .timeline-item {
      position: relative;
      padding: 16px 0 16px 24px;
      border-bottom: 1px solid var(--border);
    }

    .timeline-item:last-child { border-bottom: 0; }

    .timeline-item::before {
      content: "";
      position: absolute;
      left: 5px;
      top: 0;
      bottom: 0;
      width: 1px;
      background: var(--border-strong);
    }

    .timeline-dot {
      position: absolute;
      left: 1px;
      top: 22px;
      width: 9px;
      height: 9px;
      border-radius: 50%;
      background: var(--ok);
      border: 2px solid var(--surface);
    }

    .timeline-dot.proposed { background: var(--warn); }
    .timeline-dot.replaced { background: var(--ink-muted); }

    .item-head {
      display: flex;
      flex-wrap: wrap;
      align-items: baseline;
      gap: 8px 12px;
    }

    .item-meta {
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-muted);
    }

    .item-excerpt {
      margin: 6px 0 0;
      font-size: 14px;
      color: var(--ink-secondary);
    }

    /* Inbox list */
    .note-list {
      list-style: none;
      margin: 0;
      padding: 0;
    }

    .note-row {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .note-row:last-child { border-bottom: 0; }
    .note-row:hover { background: var(--bg); }

    .empty {
      padding: 36px 20px;
      text-align: center;
      color: var(--ink-muted);
      font-size: 14px;
    }

    /* Native modal dialog for reading notes */
    dialog.note-dialog {
      width: min(760px, calc(100vw - 32px));
      max-height: calc(100vh - 48px);
      padding: 0;
      border: 1px solid var(--border-strong);
      border-radius: var(--radius-lg);
      background: var(--surface);
      color: var(--ink);
      box-shadow: 0 20px 50px rgba(20, 20, 19, 0.14);
      overflow: hidden;
    }

    dialog.note-dialog::backdrop {
      background: rgba(20, 20, 19, 0.36);
    }

    .dialog-shell {
      display: flex;
      flex-direction: column;
      max-height: calc(100vh - 48px);
    }

    .dialog-head {
      padding: 16px 20px;
      border-bottom: 1px solid var(--border);
      display: flex;
      align-items: flex-start;
      justify-content: space-between;
      gap: 16px;
      background: var(--bg);
    }

    .dialog-title {
      margin: 0;
      font-size: 18px;
      font-weight: 600;
    }

    .dialog-path {
      margin: 4px 0 0;
      font-family: var(--font-mono);
      font-size: 12px;
      color: var(--ink-muted);
    }

    .dialog-body {
      padding: 20px 24px 28px;
      overflow-y: auto;
      font-size: 15px;
      line-height: 1.65;
    }

    .dialog-body h1, .dialog-body h2, .dialog-body h3 {
      margin: 20px 0 8px;
      font-weight: 600;
      line-height: 1.3;
    }

    .dialog-body h1 { font-size: 20px; margin-top: 0; }
    .dialog-body h2 { font-size: 16px; }
    .dialog-body h3 { font-size: 15px; }
    .dialog-body p { margin: 0 0 12px; }
    .dialog-body ul { margin: 0 0 12px; padding-left: 20px; }
    .dialog-body li { margin-bottom: 4px; }

    .dialog-body pre {
      margin: 0 0 12px;
      padding: 12px 14px;
      background: var(--surface-subtle);
      border: 1px solid var(--border);
      border-radius: var(--radius-sm);
      overflow-x: auto;
      font-family: var(--font-mono);
      font-size: 13px;
    }

    .dialog-body code {
      font-family: var(--font-mono);
      font-size: 13px;
      background: var(--surface-subtle);
      padding: 1px 5px;
      border-radius: 4px;
    }

    .dialog-body pre code {
      background: none;
      padding: 0;
    }

    .dialog-body blockquote {
      margin: 0 0 12px;
      padding: 4px 14px;
      border-left: 3px solid var(--border-strong);
      color: var(--ink-secondary);
    }

    .wikilink-btn {
      background: var(--accent-soft);
      color: var(--accent);
      border: 0;
      border-radius: 4px;
      padding: 1px 6px;
      font: inherit;
      font-size: 14px;
      cursor: pointer;
    }

    .wikilink-btn:hover {
      text-decoration: underline;
    }

    .dialog-links {
      margin-top: 20px;
      padding-top: 16px;
      border-top: 1px solid var(--border);
      display: flex;
      flex-wrap: wrap;
      gap: 8px;
      align-items: center;
      font-size: 13px;
      color: var(--ink-muted);
    }

    @media (max-width: 900px) {
      .app { grid-template-columns: 1fr; }
      .sidebar {
        position: static;
        height: auto;
        border-right: 0;
        border-bottom: 1px solid var(--border);
        padding: 16px;
        gap: 12px;
      }
      .nav-list {
        flex-direction: row;
        overflow-x: auto;
      }
      .nav-btn { width: auto; flex: none; }
      .nav-btn[aria-current="page"]::before {
        left: 8px; right: 8px; top: auto; bottom: 0; width: auto; height: 2px;
      }
      .sidebar-foot { display: none; }
      .main { padding: 20px 16px 40px; }
      .stats { grid-template-columns: repeat(2, minmax(0, 1fr)); }
      .search-input { width: 180px; }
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
          <div class="brand-vault" id="vault-name">Loading...</div>
        </div>
      </div>

      <nav aria-label="Vault views">
        <ul class="nav-list">
          <li>
            <button type="button" class="nav-btn" data-view="projects" aria-current="page">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><rect x="3" y="4" width="7" height="7" rx="1.5"/><rect x="14" y="4" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/></svg>
              <span>Projects</span>
              <span class="nav-count" id="count-projects">0</span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="decisions">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><path d="M6 8.5v7M11 6h9M11 12h9M11 18h6"/></svg>
              <span>Decisions</span>
              <span class="nav-count" id="count-decisions">0</span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="inbox">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M3 13l2.5-8h13L21 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-6z"/><path d="M3 13h5l2 3h4l2-3h5"/></svg>
              <span>Inbox</span>
              <span class="nav-count" id="count-inbox">0</span>
            </button>
          </li>
          <li>
            <button type="button" class="nav-btn" data-view="notes">
              <svg class="nav-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M6 3h9l5 5v13a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1z"/><path d="M14 3v6h6M9 13h6M9 17h4"/></svg>
              <span>All notes</span>
              <span class="nav-count" id="count-notes">0</span>
            </button>
          </li>
        </ul>
      </nav>

      <div class="sidebar-foot">
        <div class="health-pill" id="sidebar-health">
          <span class="dot ok" aria-hidden="true"></span>
          <span>Checking vault</span>
        </div>
        <div id="sidebar-git">Local read-only view</div>
      </div>
    </aside>

    <main class="main" id="main-content" tabindex="-1">
      <header class="topbar">
        <div>
          <h1 class="page-title" id="view-heading">Projects</h1>
          <p class="page-sub" id="view-sub">Active hubs and milestone progress across 10 Projects/</p>
        </div>
        <div class="controls">
          <div class="search-box">
            <label for="search-input" class="visually-hidden">Filter notes</label>
            <svg class="search-icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/></svg>
            <input id="search-input" class="search-input" type="search" placeholder="Filter">
          </div>
          <button type="button" class="btn" id="refresh-btn">Refresh</button>
        </div>
      </header>

      <section class="stats" aria-label="Vault summary">
        <div class="stat">
          <p class="stat-label">Notes</p>
          <p class="stat-value" id="stat-notes">0</p>
          <p class="stat-meta" id="stat-agents">agents synced</p>
        </div>
        <div class="stat">
          <p class="stat-label">Milestones</p>
          <p class="stat-value" id="stat-milestones">0 / 0</p>
          <p class="stat-meta" id="stat-projects">0 projects</p>
        </div>
        <div class="stat">
          <p class="stat-label">Decisions</p>
          <p class="stat-value" id="stat-decisions">0</p>
          <p class="stat-meta">in 30 Decisions/</p>
        </div>
        <div class="stat">
          <p class="stat-label">Inbox</p>
          <p class="stat-value" id="stat-inbox">0</p>
          <p class="stat-meta" id="stat-health-meta">checking</p>
        </div>
      </section>

      <section class="view" id="view-projects">
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Project hubs</h2>
            <span class="panel-meta" id="projects-meta"></span>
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
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Decisions timeline</h2>
            <span class="panel-meta" id="decisions-meta"></span>
          </div>
          <ol class="timeline" id="decisions-list"></ol>
        </div>
      </section>

      <section class="view" id="view-inbox" hidden>
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">Inbox triage</h2>
            <span class="panel-meta" id="inbox-meta"></span>
          </div>
          <ul class="note-list" id="inbox-list"></ul>
        </div>
      </section>

      <section class="view" id="view-notes" hidden>
        <div class="panel">
          <div class="panel-head">
            <h2 class="panel-title">All vault notes</h2>
            <span class="panel-meta" id="notes-meta"></span>
          </div>
          <ul class="note-list" id="notes-list"></ul>
        </div>
      </section>
    </main>
  </div>

  <dialog id="note-dialog" class="note-dialog" closedby="any" aria-labelledby="note-dialog-title">
    <div class="dialog-shell">
      <div class="dialog-head">
        <div>
          <h2 class="dialog-title" id="note-dialog-title">Note</h2>
          <p class="dialog-path" id="note-dialog-path"></p>
        </div>
        <button type="button" class="btn" id="dialog-close-btn">Close</button>
      </div>
      <div class="dialog-body" id="note-dialog-body"></div>
    </div>
  </dialog>

  <script>
    (function () {
      const state = {
        snapshot: null,
        view: "projects",
        query: "",
        staticMode: Boolean(window.__NOTEHELM_STATIC__),
      };

      const VIEW_META = {
        projects: { title: "Projects", sub: "Active hubs and milestone progress across 10 Projects/" },
        decisions: { title: "Decisions", sub: "Recorded choices, dates, and status from 30 Decisions/" },
        inbox: { title: "Inbox", sub: "Quick captures waiting to be sorted in 00 Inbox/" },
        notes: { title: "All notes", sub: "Plain Markdown notes across your vault" },
      };

      const dialog = document.getElementById("note-dialog");
      const dialogTitle = document.getElementById("note-dialog-title");
      const dialogPath = document.getElementById("note-dialog-path");
      const dialogBody = document.getElementById("note-dialog-body");
      const searchInput = document.getElementById("search-input");
      const refreshBtn = document.getElementById("refresh-btn");

      if (state.staticMode) {
        refreshBtn.hidden = true;
      }

      // Fallback light-dismiss for browsers without native closedby support (Safari)
      if (!("closedBy" in HTMLDialogElement.prototype)) {
        dialog.addEventListener("click", (event) => {
          if (event.target !== dialog) return;
          const rect = dialog.getBoundingClientRect();
          const inside = (
            rect.top <= event.clientY && event.clientY <= rect.top + rect.height &&
            rect.left <= event.clientX && event.clientX <= rect.left + rect.width
          );
          if (!inside) dialog.close();
        });
      }

      document.getElementById("dialog-close-btn").addEventListener("click", () => dialog.close());

      function el(tag, className, text) {
        const node = document.createElement(tag);
        if (className) node.className = className;
        if (text !== undefined) node.textContent = text;
        return node;
      }

      function clear(node) {
        while (node.firstChild) node.removeChild(node.firstChild);
      }

      function matchesQuery(parts) {
        if (!state.query) return true;
        const hay = parts.join(" ").toLowerCase();
        return state.query.split(/\s+/).every((term) => hay.includes(term));
      }

      function appendInline(parent, text) {
        const pattern = /(`[^`]+`|\[\[[^\]|]+(?:\|[^\]]+)?\]\])/g;
        let last = 0;
        let match;
        while ((match = pattern.exec(text)) !== null) {
          if (match.index > last) {
            parent.appendChild(document.createTextNode(text.slice(last, match.index)));
          }
          const tok = match[0];
          if (tok.startsWith("`")) {
            parent.appendChild(el("code", "", tok.slice(1, -1)));
          } else {
            const inner = tok.slice(2, -2);
            const parts = inner.split("|");
            const target = parts[0].trim();
            const label = (parts[1] || parts[0]).trim();
            const btn = el("button", "wikilink-btn", label);
            btn.type = "button";
            btn.addEventListener("click", () => openNote(target));
            parent.appendChild(btn);
          }
          last = pattern.lastIndex;
        }
        if (last < text.length) {
          parent.appendChild(document.createTextNode(text.slice(last)));
        }
      }

      function renderMarkdownSafe(container, markdown) {
        clear(container);
        const lines = (markdown || "").replace(/\r\n/g, "\n").split("\n");
        let inCode = false;
        let codeLines = [];
        let listEl = null;

        function flushList() {
          if (listEl) {
            container.appendChild(listEl);
            listEl = null;
          }
        }

        for (const line of lines) {
          if (line.trim().startsWith("```")) {
            flushList();
            if (inCode) {
              const pre = el("pre");
              pre.appendChild(el("code", "", codeLines.join("\n")));
              container.appendChild(pre);
              codeLines = [];
              inCode = false;
            } else {
              inCode = true;
            }
            continue;
          }
          if (inCode) {
            codeLines.push(line);
            continue;
          }
          const trimmed = line.trim();
          if (!trimmed) {
            flushList();
            continue;
          }
          if (trimmed.startsWith("### ")) {
            flushList();
            container.appendChild(el("h3", "", trimmed.slice(4)));
          } else if (trimmed.startsWith("## ")) {
            flushList();
            container.appendChild(el("h2", "", trimmed.slice(3)));
          } else if (trimmed.startsWith("# ")) {
            flushList();
            container.appendChild(el("h1", "", trimmed.slice(2)));
          } else if (trimmed.startsWith("> ")) {
            flushList();
            const bq = el("blockquote");
            appendInline(bq, trimmed.slice(2));
            container.appendChild(bq);
          } else if (/^[-*]\s+/.test(trimmed)) {
            if (!listEl) listEl = el("ul");
            const li = el("li");
            appendInline(li, trimmed.replace(/^[-*]\s+/, ""));
            listEl.appendChild(li);
          } else {
            flushList();
            const p = el("p");
            appendInline(p, trimmed);
            container.appendChild(p);
          }
        }
        flushList();
      }

      async function openNote(pathOrStem) {
        let note = null;
        if (state.staticMode) {
          const notesMap = window.__NOTEHELM_STATIC__.note_bodies || {};
          note = notesMap[pathOrStem] || Object.values(notesMap).find(
            (n) => n.path.toLowerCase().endsWith("/" + pathOrStem.toLowerCase() + ".md") ||
                   n.path.toLowerCase() === pathOrStem.toLowerCase() + ".md"
          ) || null;
        } else {
          const res = await fetch("/api/note?path=" + encodeURIComponent(pathOrStem));
          if (res.ok) note = await res.json();
        }

        if (!note) {
          dialogTitle.textContent = pathOrStem;
          dialogPath.textContent = "Note not found in vault";
          clear(dialogBody);
          dialogBody.appendChild(el("p", "", "This note could not be opened."));
          dialog.showModal();
          return;
        }

        dialogTitle.textContent = note.title;
        dialogPath.textContent = note.path + (note.source_date ? " · " + note.source_date : "");
        renderMarkdownSafe(dialogBody, note.content);

        if (note.backlinks && note.backlinks.length) {
          const footer = el("div", "dialog-links");
          footer.appendChild(el("span", "", "Linked from:"));
          for (const bl of note.backlinks) {
            const b = el("button", "wikilink-btn", bl.title);
            b.type = "button";
            b.addEventListener("click", () => openNote(bl.path));
            footer.appendChild(b);
          }
          dialogBody.appendChild(footer);
        }

        if (!dialog.open) dialog.showModal();
      }

      function renderSummary(snap) {
        const s = snap.summary;
        document.getElementById("vault-name").textContent = snap.vault_name;
        document.getElementById("count-projects").textContent = String(s.project_count);
        document.getElementById("count-decisions").textContent = String(s.decision_count);
        document.getElementById("count-inbox").textContent = String(s.inbox_count);
        document.getElementById("count-notes").textContent = String(s.note_count);

        document.getElementById("stat-notes").textContent = String(s.note_count);
        document.getElementById("stat-agents").textContent = s.agents_in_sync + "/" + s.agents_total + " agent files synced";
        document.getElementById("stat-milestones").textContent = s.milestones_done + " / " + s.milestones_total;
        document.getElementById("stat-projects").textContent = s.project_count + " active hubs";
        document.getElementById("stat-decisions").textContent = String(s.decision_count);
        document.getElementById("stat-inbox").textContent = String(s.inbox_count);
        document.getElementById("stat-health-meta").textContent = s.healthy ? "vault healthy" : "check doctor";

        const sideHealth = document.getElementById("sidebar-health");
        clear(sideHealth);
        sideHealth.appendChild(el("span", "dot " + (s.healthy ? "ok" : "err")));
        sideHealth.appendChild(el("span", "", s.healthy ? "Vault healthy" : "Issues found"));

        const gitLabel = s.branch
          ? s.branch + " @ " + (s.head || "init") + (s.uncommitted ? " · " + s.uncommitted + " changed" : " · clean")
          : (state.staticMode ? "Static demo snapshot" : "Local read-only view");
        document.getElementById("sidebar-git").textContent = gitLabel;
      }

      function renderProjects(snap) {
        const body = document.getElementById("projects-body");
        clear(body);
        const rows = snap.projects.filter((p) => matchesQuery([p.name, p.status, p.next_step]));
        document.getElementById("projects-meta").textContent = rows.length + " shown";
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

          const nameCell = el("td");
          const btn = el("button", "row-link", p.name);
          btn.type = "button";
          btn.addEventListener("click", () => openNote(p.path));
          nameCell.appendChild(btn);
          tr.appendChild(nameCell);

          const stCell = el("td");
          const tag = el("span", "status-tag");
          const stLow = (p.status || "").toLowerCase();
          const dotClass = stLow.includes("active") ? "ok" : (stLow.includes("wait") ? "warn" : "accent");
          tag.appendChild(el("span", "dot " + dotClass));
          tag.appendChild(el("span", "", p.status));
          stCell.appendChild(tag);
          tr.appendChild(stCell);

          const progCell = el("td");
          const wrap = el("div", "bar-wrap");
          const track = el("div", "bar-track");
          const fillClass = p.percent >= 75 ? "bar-fill high" : (p.percent < 25 ? "bar-fill low" : "bar-fill");
          const fill = el("div", fillClass);
          fill.style.width = Math.max(0, Math.min(100, p.percent)) + "%";
          track.appendChild(fill);
          wrap.appendChild(track);
          wrap.appendChild(el("span", "bar-num", p.done + "/" + p.total + " (" + Math.round(p.percent) + "%)"));
          progCell.appendChild(wrap);
          tr.appendChild(progCell);

          const nextCell = el("td", "next-cell");
          appendInline(nextCell, p.next_step || "");
          tr.appendChild(nextCell);

          body.appendChild(tr);
        }
      }

      function renderDecisions(snap) {
        const list = document.getElementById("decisions-list");
        clear(list);
        const rows = snap.decisions.filter((d) => matchesQuery([d.title, d.status, d.project, d.date, d.excerpt]));
        document.getElementById("decisions-meta").textContent = rows.length + " recorded";
        if (!rows.length) {
          list.appendChild(el("li", "empty", "No matching decisions in 30 Decisions/"));
          return;
        }
        for (const d of rows) {
          const li = el("li", "timeline-item");
          const dotCls = d.status.includes("replace") ? "replaced" : (d.status.includes("propos") ? "proposed" : "");
          li.appendChild(el("span", "timeline-dot " + dotCls));

          const head = el("div", "item-head");
          const btn = el("button", "row-link", d.title);
          btn.type = "button";
          btn.addEventListener("click", () => openNote(d.path));
          head.appendChild(btn);

          const metaBits = [d.status, d.date, d.project].filter(Boolean);
          head.appendChild(el("span", "item-meta", metaBits.join(" · ")));
          li.appendChild(head);

          if (d.excerpt) {
            li.appendChild(el("p", "item-excerpt", d.excerpt));
          }
          list.appendChild(li);
        }
      }

      function renderInbox(snap) {
        const list = document.getElementById("inbox-list");
        clear(list);
        const rows = snap.inbox.filter((n) => matchesQuery([n.title, n.origin, n.excerpt]));
        document.getElementById("inbox-meta").textContent = rows.length + " waiting";
        if (!rows.length) {
          list.appendChild(el("li", "empty", "Inbox is clear"));
          return;
        }
        for (const n of rows) {
          const li = el("li", "note-row");
          const head = el("div", "item-head");
          const btn = el("button", "row-link", n.title);
          btn.type = "button";
          btn.addEventListener("click", () => openNote(n.path));
          head.appendChild(btn);
          head.appendChild(el("span", "item-meta", n.origin + " · " + n.captured));
          li.appendChild(head);
          if (n.excerpt) li.appendChild(el("p", "item-excerpt", n.excerpt));
          list.appendChild(li);
        }
      }

      function renderAllNotes(snap) {
        const list = document.getElementById("notes-list");
        clear(list);
        const rows = snap.notes.filter((n) => matchesQuery([n.title, n.path, n.folder, n.excerpt]));
        document.getElementById("notes-meta").textContent = rows.length + " notes";
        if (!rows.length) {
          list.appendChild(el("li", "empty", "No notes match that filter"));
          return;
        }
        for (const n of rows) {
          const li = el("li", "note-row");
          const head = el("div", "item-head");
          const btn = el("button", "row-link", n.title);
          btn.type = "button";
          btn.addEventListener("click", () => openNote(n.path));
          head.appendChild(btn);
          head.appendChild(el("span", "item-meta", n.path + (n.source_date ? " · " + n.source_date : "")));
          li.appendChild(head);
          if (n.excerpt) li.appendChild(el("p", "item-excerpt", n.excerpt));
          list.appendChild(li);
        }
      }

      function renderActiveView() {
        if (!state.snapshot) return;
        renderSummary(state.snapshot);
        renderProjects(state.snapshot);
        renderDecisions(state.snapshot);
        renderInbox(state.snapshot);
        renderAllNotes(state.snapshot);
      }

      function setView(viewName) {
        state.view = viewName;
        for (const btn of document.querySelectorAll(".nav-btn")) {
          if (btn.dataset.view === viewName) {
            btn.setAttribute("aria-current", "page");
          } else {
            btn.removeAttribute("aria-current");
          }
        }
        for (const sec of document.querySelectorAll(".view")) {
          sec.hidden = sec.id !== "view-" + viewName;
        }
        const meta = VIEW_META[viewName] || VIEW_META.projects;
        document.getElementById("view-heading").textContent = meta.title;
        document.getElementById("view-sub").textContent = meta.sub;
        document.title = meta.title + " · NoteHelm";
      }

      for (const btn of document.querySelectorAll(".nav-btn")) {
        btn.addEventListener("click", () => setView(btn.dataset.view));
      }

      searchInput.addEventListener("input", () => {
        state.query = searchInput.value.trim().toLowerCase();
        renderActiveView();
      });

      async function loadSnapshot() {
        if (state.staticMode) {
          state.snapshot = window.__NOTEHELM_STATIC__.snapshot;
          renderActiveView();
          return;
        }
        const res = await fetch("/api/vault");
        state.snapshot = await res.json();
        renderActiveView();
      }

      refreshBtn.addEventListener("click", loadSnapshot);
      setView("projects");
      loadSnapshot();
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
