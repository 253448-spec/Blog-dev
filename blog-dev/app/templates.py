from datetime import datetime
import html
import re
from typing import Any, Optional

from app.config import settings

SPANISH_MONTHS = {
    1: "enero",
    2: "febrero",
    3: "marzo",
    4: "abril",
    5: "mayo",
    6: "junio",
    7: "julio",
    8: "agosto",
    9: "septiembre",
    10: "octubre",
    11: "noviembre",
    12: "diciembre",
}

COVER_THEMES = [
    ("linear-gradient(135deg, #0c192c 0%, #111827 55%, #091e26 100%)", "#38bdf8", "rgba(56, 189, 248, 0.25)"),
    ("linear-gradient(135deg, #1b1132 0%, #111827 55%, #1e1b4b 100%)", "#a78bfa", "rgba(167, 139, 250, 0.25)"),
    ("linear-gradient(135deg, #0b2420 0%, #111827 55%, #0f172a 100%)", "#34d399", "rgba(52, 211, 153, 0.24)"),
    ("linear-gradient(135deg, #27160c 0%, #111827 55%, #1e1b2e 100%)", "#fbbf24", "rgba(251, 191, 36, 0.22)"),
]

BASE_CSS = """
:root {
  --bg: #09090b;
  --bg-subtle: #111115;
  --surface: rgba(20, 20, 26, 0.78);
  --surface-solid: #14141a;
  --border: rgba(255, 255, 255, 0.08);
  --border-hover: rgba(56, 189, 248, 0.48);
  --text-title: #fafafa;
  --text-body: #a1a1aa;
  --text-muted: #71717a;
  --accent: #38bdf8;
  --accent-2: #818cf8;
  --accent-soft: rgba(56, 189, 248, 0.1);
  --code-bg: #0c0c10;
  --header-bg: rgba(9, 9, 11, 0.72);
  --shadow-card: 0 18px 40px -20px rgba(0, 0, 0, 0.85);
  --font-sans: "Plus Jakarta Sans", "Inter", -apple-system, BlinkMacSystemFont, sans-serif;
  --font-mono: "JetBrains Mono", ui-monospace, SFMono-Regular, Menlo, monospace;
  --font-serif: "Lora", Georgia, serif;
}

html[data-theme="light"] {
  --bg: #fafafa;
  --bg-subtle: #f4f4f5;
  --surface: rgba(255, 255, 255, 0.88);
  --surface-solid: #ffffff;
  --border: rgba(9, 9, 11, 0.09);
  --border-hover: rgba(2, 132, 199, 0.45);
  --text-title: #09090b;
  --text-body: #3f3f46;
  --text-muted: #71717a;
  --accent: #0284c7;
  --accent-2: #4f46e5;
  --accent-soft: rgba(2, 132, 199, 0.09);
  --code-bg: #0f172a;
  --header-bg: rgba(250, 250, 250, 0.78);
  --shadow-card: 0 18px 36px -22px rgba(9, 9, 11, 0.16);
}

* { box-sizing: border-box; }
html { scroll-behavior: smooth; }

body {
  margin: 0;
  font-family: var(--font-sans);
  background-color: var(--bg);
  color: var(--text-body);
  line-height: 1.7;
  overflow-x: hidden;
  -webkit-font-smoothing: antialiased;
  transition: background-color 0.25s ease, color 0.25s ease;
}

a {
  color: var(--accent);
  text-decoration: none;
  transition: color 0.18s ease, border-color 0.18s ease, background-color 0.18s ease, transform 0.18s ease;
}
code, pre { font-family: var(--font-mono); }

/* Barra de progreso */
#scrollProgress {
  position: fixed;
  top: 0;
  left: 0;
  height: 2.5px;
  width: 0%;
  z-index: 100;
  background: linear-gradient(90deg, var(--accent), var(--accent-2), #34d399);
}

/* Animaciones */
@keyframes auroraDrift {
  0%, 100% { transform: translate3d(0, 0, 0) scale(1); }
  50% { transform: translate3d(26px, -18px, 0) scale(1.06); }
}
@keyframes heroUp {
  from { opacity: 0; filter: blur(6px); transform: translateY(18px); }
  to { opacity: 1; filter: blur(0); transform: translateY(0); }
}
@keyframes pulseLive {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.45); opacity: 0.5; }
}

.anim-1 { animation: heroUp 0.65s cubic-bezier(0.16, 1, 0.3, 1) 0.04s both; }
.anim-2 { animation: heroUp 0.75s cubic-bezier(0.16, 1, 0.3, 1) 0.14s both; }
.anim-3 { animation: heroUp 0.75s cubic-bezier(0.16, 1, 0.3, 1) 0.24s both; }
.anim-4 { animation: heroUp 0.75s cubic-bezier(0.16, 1, 0.3, 1) 0.34s both; }

.reveal {
  opacity: 0;
  transform: translateY(22px);
  transition: opacity 0.6s cubic-bezier(0.16, 1, 0.3, 1), transform 0.6s cubic-bezier(0.16, 1, 0.3, 1);
  transition-delay: var(--delay, 0ms);
}
.reveal.is-visible { opacity: 1; transform: translateY(0); }

/* Preview Banner */
.preview-banner {
  background: linear-gradient(90deg, #92400e, #b45309, #92400e);
  color: #fef3c7;
  padding: 10px 20px;
  text-align: center;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  font-weight: 600;
}
.preview-banner span {
  margin-left: 10px;
  padding: 2px 8px;
  border-radius: 6px;
  background: rgba(0, 0, 0, 0.35);
  color: #fde68a;
}

/* Header Glassmorphism */
.topbar {
  position: sticky;
  top: 0;
  z-index: 50;
  background: var(--header-bg);
  backdrop-filter: blur(18px) saturate(160%);
  -webkit-backdrop-filter: blur(18px) saturate(160%);
  border-bottom: 1px solid var(--border);
}
.topbar-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding: 14px 28px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 16px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 11px;
  font-weight: 800;
  font-size: 1.05rem;
  color: var(--text-title);
  letter-spacing: -0.03em;
}
.brand-mark {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #ffffff;
  font-family: var(--font-mono);
  font-size: 0.8rem;
  font-weight: 700;
  box-shadow: 0 6px 18px -6px rgba(56, 189, 248, 0.65);
  transition: transform 0.25s cubic-bezier(0.34, 1.56, 0.64, 1);
}
.brand:hover .brand-mark { transform: rotate(-6deg) scale(1.06); }

.nav-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 4px;
  background: var(--surface);
  border: 1px solid var(--border);
  padding: 4px;
  border-radius: 999px;
}
.nav-links a {
  color: var(--text-body);
  font-size: 0.85rem;
  font-weight: 500;
  padding: 6px 14px;
  border-radius: 999px;
}
.nav-links a:hover { color: var(--text-title); }
.nav-links a.active {
  color: #ffffff;
  font-weight: 600;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
}

.theme-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text-title);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: border-color 0.2s ease, transform 0.2s ease;
}
.theme-btn:hover { border-color: var(--border-hover); transform: rotate(15deg); }

/* Hero Editorial */
.hero-band {
  position: relative;
  overflow: hidden;
  border-bottom: 1px solid var(--border);
}
.aurora-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(90px);
  pointer-events: none;
  opacity: 0.45;
}
.orb-1 {
  width: 520px;
  height: 300px;
  top: -120px;
  left: 18%;
  background: radial-gradient(circle, rgba(56, 189, 248, 0.38), transparent 70%);
  animation: auroraDrift 12s ease-in-out infinite;
}
.orb-2 {
  width: 460px;
  height: 280px;
  top: -80px;
  right: 14%;
  background: radial-gradient(circle, rgba(129, 140, 248, 0.34), transparent 70%);
  animation: auroraDrift 15s ease-in-out infinite reverse;
}
.hero-grid-bg {
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(to right, rgba(148, 163, 184, 0.06) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(148, 163, 184, 0.06) 1px, transparent 1px);
  background-size: 44px 44px;
  mask-image: radial-gradient(ellipse 75% 75% at 50% 35%, #000 25%, transparent 100%);
  -webkit-mask-image: radial-gradient(ellipse 75% 75% at 50% 35%, #000 25%, transparent 100%);
  pointer-events: none;
}

.hero-inner {
  position: relative;
  z-index: 2;
  max-width: 1200px;
  margin: 0 auto;
  padding: 76px 28px 68px;
  text-align: center;
}

.hero-pill {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  padding: 6px 15px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 0.76rem;
  color: var(--accent);
  margin-bottom: 22px;
}
.hero-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #10b981;
  box-shadow: 0 0 10px #10b981;
  animation: pulseLive 2.2s ease-in-out infinite;
}

.hero-inner h1 {
  margin: 0 auto 18px;
  max-width: 840px;
  font-size: clamp(2.35rem, 5vw, 3.75rem);
  font-weight: 800;
  line-height: 1.07;
  letter-spacing: -0.045em;
  color: var(--text-title);
}

.hero-inner p {
  margin: 0 auto 30px;
  max-width: 620px;
  font-size: 1.12rem;
  line-height: 1.68;
  color: var(--text-body);
}

.hero-actions {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 12px;
}

.btn-primary {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  border-radius: 999px;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #ffffff;
  font-weight: 700;
  font-size: 0.9rem;
  border: none;
  cursor: pointer;
  box-shadow: 0 12px 28px -8px rgba(56, 189, 248, 0.5);
}
.btn-primary:hover {
  color: #ffffff;
  transform: translateY(-2px);
  box-shadow: 0 16px 34px -8px rgba(56, 189, 248, 0.65);
}

.btn-ghost {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 22px;
  border-radius: 999px;
  background: var(--surface);
  border: 1px solid var(--border);
  color: var(--text-title);
  font-weight: 600;
  font-size: 0.9rem;
}
.btn-ghost:hover {
  border-color: var(--border-hover);
  transform: translateY(-2px);
}

/* Main container */
.page-wrap {
  max-width: 1200px;
  margin: 0 auto;
  padding: 48px 28px 96px;
}

/* Toolbar */
.toolbar-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  margin-bottom: 34px;
  padding: 12px 16px;
  border-radius: 16px;
  background: var(--surface);
  border: 1px solid var(--border);
}
.search-box { position: relative; flex: 1 1 240px; max-width: 340px; }
.search-box svg { position: absolute; left: 12px; top: 50%; transform: translateY(-50%); color: var(--text-muted); pointer-events: none; }
.search-input {
  width: 100%;
  padding: 9px 14px 9px 36px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text-title);
  font-size: 0.87rem;
  outline: none;
}
.search-input:focus { border-color: var(--accent); }

.filter-pills { display: flex; flex-wrap: wrap; gap: 7px; }
.filter-pill {
  font-family: var(--font-mono);
  font-size: 0.74rem;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--text-body);
  cursor: pointer;
}
.filter-pill:hover { border-color: var(--border-hover); color: var(--text-title); }
.filter-pill.active {
  background: var(--accent-soft);
  border-color: var(--accent);
  color: var(--accent);
  font-weight: 600;
}

.layout-grid {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 310px;
  gap: 44px;
  align-items: start;
}

/* Spotlight */
.spotlight-card {
  position: relative;
  overflow: hidden;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 18px;
  box-shadow: var(--shadow-card);
  transition: transform 0.28s cubic-bezier(0.22, 1, 0.36, 1), border-color 0.28s ease;
}
.spotlight-card::before {
  content: "";
  position: absolute;
  inset: 0;
  background: radial-gradient(
    480px circle at var(--mouse-x, -500px) var(--mouse-y, -500px),
    rgba(56, 189, 248, 0.1),
    transparent 45%
  );
  pointer-events: none;
  z-index: 1;
}

/* Feed Editorial: 1er post Destacado horizontal + Resto en Grid 2 columnas */
.posts-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 24px;
}

.post-card:hover {
  transform: translateY(-4px);
  border-color: var(--border-hover);
}

.post-card.featured-card {
  grid-column: 1 / -1;
  display: grid;
  grid-template-columns: 1.05fr 1.15fr;
}

.post-cover {
  position: relative;
  min-height: 175px;
  padding: 18px 20px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  border-bottom: 1px solid var(--border);
  overflow: hidden;
}

.post-card.featured-card .post-cover {
  min-height: 290px;
  border-bottom: none;
  border-right: 1px solid var(--border);
}

.post-cover-pattern {
  position: absolute;
  inset: 0;
  background-image:
    radial-gradient(rgba(255, 255, 255, 0.08) 1px, transparent 1px);
  background-size: 18px 18px;
  opacity: 0.55;
  transition: transform 0.45s ease;
}
.post-card:hover .post-cover-pattern { transform: scale(1.06); }

.cover-top {
  position: relative;
  z-index: 2;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.cover-badge {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  padding: 4px 10px;
  border-radius: 999px;
  background: rgba(0, 0, 0, 0.45);
  border: 1px solid rgba(255, 255, 255, 0.14);
  color: #f8fafc;
}

.cover-art-title {
  position: relative;
  z-index: 2;
  font-family: var(--font-mono);
  font-size: 0.85rem;
  color: rgba(248, 250, 252, 0.92);
  background: rgba(0, 0, 0, 0.42);
  backdrop-filter: blur(8px);
  border: 1px solid rgba(255, 255, 255, 0.12);
  border-radius: 12px;
  padding: 12px 14px;
  line-height: 1.5;
}

.post-card-body {
  position: relative;
  z-index: 2;
  padding: 24px 26px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.post-meta-top {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  font-family: var(--font-mono);
  font-size: 0.75rem;
  color: var(--text-muted);
  margin-bottom: 10px;
}

.post-card h2 {
  margin: 0 0 10px;
  font-size: 1.32rem;
  font-weight: 800;
  line-height: 1.28;
  letter-spacing: -0.025em;
}
.post-card.featured-card h2 {
  font-size: 1.72rem;
}
.post-card h2 a { color: var(--text-title); }
.post-card:hover h2 a { color: var(--accent); }

.post-excerpt {
  margin: 0 0 18px;
  color: var(--text-body);
  font-size: 0.94rem;
  line-height: 1.65;
}

.tags-row { display: flex; flex-wrap: wrap; gap: 6px; margin-bottom: 18px; }
.tag {
  font-family: var(--font-mono);
  font-size: 0.71rem;
  font-weight: 500;
  padding: 3px 10px;
  border-radius: 999px;
  background: var(--accent-soft);
  color: var(--accent);
  border: 1px solid rgba(56, 189, 248, 0.22);
}

.post-card-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 10px;
  padding-top: 14px;
  border-top: 1px solid var(--border);
  font-size: 0.84rem;
}

.author-inline { display: inline-flex; align-items: center; gap: 8px; color: var(--text-muted); }
.author-mini-avatar {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #ffffff;
  font-weight: 800;
  font-size: 0.65rem;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}
.author-inline strong { color: var(--text-title); font-weight: 600; }

.read-more {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-weight: 700;
  font-size: 0.84rem;
  color: var(--accent);
}
.read-more .arrow { transition: transform 0.2s ease; }
.post-card:hover .read-more .arrow { transform: translateX(4px); }

/* Sidebar */
.sidebar { display: grid; gap: 22px; position: sticky; top: 88px; }
.sidebar-card { padding: 22px; }
.sidebar-card > * { position: relative; z-index: 2; }
.sidebar-title {
  display: flex;
  align-items: center;
  gap: 8px;
  margin: 0 0 14px;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border);
  font-family: var(--font-mono);
  font-size: 0.72rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--text-muted);
}
.sidebar-title svg { color: var(--accent); }

.author-box { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; }
.avatar {
  width: 54px;
  height: 54px;
  border-radius: 50%;
  background: linear-gradient(135deg, var(--accent), var(--accent-2));
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 800;
  font-size: 1.05rem;
  flex-shrink: 0;
  box-shadow: 0 0 0 4px var(--accent-soft);
}
.author-name { font-weight: 700; color: var(--text-title); font-size: 1rem; }
.author-role { font-family: var(--font-mono); font-size: 0.75rem; color: var(--accent); }
.bio-text { margin: 0 0 14px; font-size: 0.89rem; line-height: 1.62; color: var(--text-body); }

.author-badges { display: flex; flex-wrap: wrap; gap: 6px; }
.author-badge {
  font-family: var(--font-mono);
  font-size: 0.7rem;
  padding: 3px 8px;
  border-radius: 6px;
  background: var(--bg-subtle);
  border: 1px solid var(--border);
  color: var(--text-body);
}

.recent-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 12px; }
.recent-list li { border-left: 2px solid var(--border); padding-left: 12px; transition: all 0.2s ease; }
.recent-list li:hover { border-left-color: var(--accent); padding-left: 16px; }
.recent-list li a { display: block; color: var(--text-title); font-size: 0.89rem; font-weight: 600; line-height: 1.38; }
.recent-list li:hover a { color: var(--accent); }
.recent-list li span { display: block; font-family: var(--font-mono); font-size: 0.72rem; color: var(--text-muted); margin-top: 3px; }

.toc-list { list-style: none; margin: 0; padding: 0; display: grid; gap: 8px; }
.toc-list a {
  display: block;
  font-size: 0.84rem;
  color: var(--text-body);
  padding: 3px 0 3px 12px;
  border-left: 2px solid var(--border);
}
.toc-list a:hover { color: var(--accent); border-left-color: var(--accent); }

/* Vista de artículo individual */
.back-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-family: var(--font-mono);
  font-size: 0.82rem;
  color: var(--text-muted);
  margin-bottom: 24px;
  padding: 6px 12px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--surface);
}
.back-link:hover { color: var(--accent); border-color: var(--border-hover); transform: translateX(-2px); }

.article-header { margin-bottom: 34px; padding-bottom: 26px; border-bottom: 1px solid var(--border); }
.article-header h1 {
  margin: 0 0 14px;
  font-size: clamp(2rem, 4vw, 2.85rem);
  font-weight: 800;
  line-height: 1.13;
  color: var(--text-title);
  letter-spacing: -0.04em;
}
.article-lead { margin: 0 0 20px; font-family: var(--font-serif); font-size: 1.15rem; line-height: 1.65; color: var(--text-body); }
.article-byline { display: flex; flex-wrap: wrap; align-items: center; gap: 10px 14px; font-family: var(--font-mono); font-size: 0.8rem; color: var(--text-muted); }
.article-byline strong { font-family: var(--font-sans); font-size: 0.9rem; color: var(--text-title); }

.article-content { font-family: var(--font-serif); font-size: 1.1rem; line-height: 1.82; color: var(--text-body); }
.article-content h2 { scroll-margin-top: 90px; font-family: var(--font-sans); margin: 40px 0 14px; font-size: 1.55rem; font-weight: 800; color: var(--text-title); }
.article-content h3 { scroll-margin-top: 90px; font-family: var(--font-sans); margin: 28px 0 10px; font-size: 1.25rem; font-weight: 700; color: var(--text-title); }
.article-content p { margin: 0 0 20px; }

.code-window { margin: 26px 0; border-radius: 14px; border: 1px solid var(--border); background: var(--code-bg); overflow: hidden; }
.code-window-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  background: rgba(255, 255, 255, 0.04);
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  font-family: var(--font-mono);
  font-size: 0.73rem;
  color: #94a3b8;
}
.window-dots { display: inline-flex; gap: 6px; }
.window-dots i { width: 8px; height: 8px; border-radius: 50%; display: inline-block; }
.dot-r { background: #f87171; }
.dot-y { background: #fbbf24; }
.dot-g { background: #34d399; }
.copy-code-btn {
  font-family: var(--font-mono);
  font-size: 0.71rem;
  padding: 4px 10px;
  border-radius: 6px;
  border: 1px solid rgba(255, 255, 255, 0.14);
  background: rgba(0, 0, 0, 0.35);
  color: #cbd5e1;
  cursor: pointer;
}
.copy-code-btn:hover { border-color: #38bdf8; color: #38bdf8; }
.code-window pre { margin: 0; padding: 18px 20px; overflow-x: auto; font-size: 0.86rem; line-height: 1.68; color: #e2e8f0; }

.article-content blockquote {
  margin: 26px 0;
  padding: 14px 20px;
  border-left: 3px solid var(--accent);
  background: var(--surface);
  border-radius: 0 12px 12px 0;
  color: var(--text-title);
  font-style: italic;
}
.callout {
  font-family: var(--font-sans);
  font-size: 0.95rem;
  padding: 16px 20px;
  border-radius: 12px;
  border: 1px solid var(--border-hover);
  background: var(--accent-soft);
  color: var(--text-title);
  margin: 24px 0;
}

.article-footer-box { margin-top: 48px; padding-top: 28px; border-top: 1px solid var(--border); display: grid; gap: 28px; }
.share-box { display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 16px; padding: 20px 24px; }
.share-box > * { position: relative; z-index: 2; }
.share-actions { display: flex; flex-wrap: wrap; gap: 10px; }
.share-btn {
  padding: 8px 15px;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text-title);
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
}
.share-btn:hover { border-color: var(--accent); color: var(--accent); }

.related-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(230px, 1fr)); gap: 16px; }
.related-card { padding: 18px 20px; }
.related-card > * { position: relative; z-index: 2; }
.related-card a { font-weight: 700; color: var(--text-title); display: block; margin-bottom: 6px; }
.related-card:hover a { color: var(--accent); }
.related-card span { font-family: var(--font-mono); font-size: 0.74rem; color: var(--text-muted); }

#backToTop {
  position: fixed;
  bottom: 24px;
  right: 24px;
  z-index: 45;
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: 1px solid var(--border-hover);
  background: var(--surface);
  color: var(--accent);
  cursor: pointer;
  opacity: 0;
  pointer-events: none;
  transform: translateY(10px);
  transition: all 0.22s ease;
}
#backToTop.visible { opacity: 1; pointer-events: auto; transform: translateY(0); }

.alert { padding: 16px 20px; border-radius: 12px; border: 1px solid rgba(248, 113, 113, 0.4); background: rgba(248, 113, 113, 0.08); color: #ef4444; }

/* Footer Público */
.site-footer { position: relative; background: var(--bg-subtle); padding: 48px 28px 34px; border-top: 1px solid var(--border); }
.footer-grid {
  max-width: 1200px;
  margin: 0 auto 30px;
  display: grid;
  grid-template-columns: minmax(0, 1.3fr) minmax(0, 1fr);
  gap: 32px;
  align-items: center;
}
.newsletter-box { display: flex; gap: 10px; flex-wrap: wrap; }
.newsletter-input {
  flex: 1 1 200px;
  padding: 10px 14px;
  border-radius: 999px;
  border: 1px solid var(--border);
  background: var(--bg);
  color: var(--text-title);
  font-size: 0.87rem;
  outline: none;
}
.newsletter-input:focus { border-color: var(--accent); }
.footer-inner {
  max-width: 1200px;
  margin: 0 auto;
  padding-top: 22px;
  border-top: 1px solid var(--border);
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 14px;
  font-size: 0.84rem;
  color: var(--text-muted);
}
.footer-mono { font-family: var(--font-mono); font-size: 0.76rem; color: var(--accent); }

@media (max-width: 980px) {
  .layout-grid { grid-template-columns: 1fr; }
  .sidebar { position: static; }
  .post-card.featured-card { grid-template-columns: 1fr; }
  .post-card.featured-card .post-cover { min-height: 190px; border-right: none; border-bottom: 1px solid var(--border); }
  .posts-grid { grid-template-columns: 1fr; }
  .footer-grid { grid-template-columns: 1fr; }
  .topbar-inner { padding: 12px 18px; }
  .page-wrap { padding: 32px 18px 64px; }
}
"""

INTERACTIVE_JS = """
<script>
  (function () {
    const savedTheme = localStorage.getItem("inkstack_blog_theme") || "dark";
    document.documentElement.setAttribute("data-theme", savedTheme);

    const themeBtn = document.getElementById("themeToggleBtn");
    if (themeBtn) {
      themeBtn.textContent = savedTheme === "light" ? "☾" : "☀";
      themeBtn.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-theme") === "light" ? "dark" : "light";
        document.documentElement.setAttribute("data-theme", next);
        localStorage.setItem("inkstack_blog_theme", next);
        themeBtn.textContent = next === "light" ? "☾" : "☀";
      });
    }

    const progress = document.getElementById("scrollProgress");
    const backBtn = document.getElementById("backToTop");
    function onScroll() {
      const top = window.scrollY || document.documentElement.scrollTop;
      const max = document.documentElement.scrollHeight - window.innerHeight;
      if (progress) progress.style.width = (max > 0 ? Math.min(100, (top / max) * 100) : 0) + "%";
      if (backBtn) backBtn.classList.toggle("visible", top > 360);
    }
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (entry.isIntersecting) {
            entry.target.classList.add("is-visible");
            observer.unobserve(entry.target);
          }
        });
      },
      { threshold: 0.06 }
    );
    document.querySelectorAll(".reveal").forEach((el) => observer.observe(el));

    document.querySelectorAll(".spotlight-card").forEach((card) => {
      card.addEventListener("mousemove", (e) => {
        const rect = card.getBoundingClientRect();
        card.style.setProperty("--mouse-x", (e.clientX - rect.left) + "px");
        card.style.setProperty("--mouse-y", (e.clientY - rect.top) + "px");
      });
    });

    const searchInput = document.getElementById("postSearchInput");
    const filterPills = document.querySelectorAll(".filter-pill");
    const postCards = document.querySelectorAll(".post-card[data-search]");
    let activeTag = "ALL";
    function applyFilters() {
      const q = (searchInput ? searchInput.value : "").trim().toLowerCase();
      postCards.forEach((card) => {
        const hay = card.getAttribute("data-search") || "";
        const tags = (card.getAttribute("data-tags") || "").split(",");
        card.style.display = (!q || hay.includes(q)) && (activeTag === "ALL" || tags.includes(activeTag)) ? "" : "none";
      });
    }
    if (searchInput) searchInput.addEventListener("input", applyFilters);
    filterPills.forEach((pill) => {
      pill.addEventListener("click", () => {
        filterPills.forEach((p) => p.classList.remove("active"));
        pill.classList.add("active");
        activeTag = pill.getAttribute("data-tag") || "ALL";
        applyFilters();
      });
    });
  })();

  function copyCodeBlock(btn) {
    const codeEl = btn.closest(".code-window").querySelector("code");
    if (!codeEl) return;
    navigator.clipboard.writeText(codeEl.innerText);
    const prev = btn.textContent;
    btn.textContent = "✓ Copiado";
    setTimeout(() => { btn.textContent = prev; }, 1800);
  }

  const nlForm = document.getElementById("newsletterForm");
  if (nlForm) {
    nlForm.addEventListener("submit", async (e) => {
      e.preventDefault();
      const emailEl = document.getElementById("newsletterEmail");
      const btn = document.getElementById("newsletterBtn");
      const msg = document.getElementById("newsletterMsg");
      btn.disabled = true;
      btn.textContent = "Enviando...";
      try {
        const resp = await fetch("/api/subscribe", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ email: emailEl.value.trim() }),
        });
        const data = await resp.json();
        msg.style.display = "block";
        msg.style.color = resp.ok ? "#34d399" : "#fbbf24";
        msg.textContent = data.message || "Procesado.";
        if (resp.ok) {
          btn.textContent = "✓ ¡Suscrito!";
          emailEl.value = "";
        } else {
          btn.textContent = "Suscribirme";
        }
      } catch {
        msg.style.display = "block";
        msg.style.color = "#f87171";
        msg.textContent = "No se pudo conectar con el servidor.";
        btn.textContent = "Suscribirme";
      } finally {
        btn.disabled = false;
      }
    });
  }
</script>
"""


def _format_spanish_date(iso_str: Optional[str]) -> str:
    if not iso_str:
        return "Reciente"
    try:
        clean = iso_str.replace("Z", "+00:00")
        dt = datetime.fromisoformat(clean)
        month = SPANISH_MONTHS.get(dt.month, "")
        return f"{dt.day} de {month}, {dt.year}"
    except ValueError:
        return iso_str[:10]


def _extract_tags(post: dict[str, Any]) -> list[str]:
    meta = post.get("metadata_values") or {}
    raw = meta.get("tags")
    if isinstance(raw, list):
        return [str(t).strip() for t in raw if str(t).strip()]
    if isinstance(raw, str):
        return [t.strip() for t in raw.split(",") if t.strip()]
    return []


def _estimate_reading_time(post: dict[str, Any]) -> int:
    meta = post.get("metadata_values") or {}
    explicit = meta.get("reading_time_min")
    if isinstance(explicit, (int, float)) and explicit >= 1:
        return int(explicit)

    words = 0
    for block in post.get("canvas_blocks") or []:
        payload = block.get("content_payload") or {}
        text = str(payload.get("text", "")) + " " + str(payload.get("code", ""))
        words += len(text.split())
    return max(1, round(words / 180)) if words > 0 else 4


def _slugify_heading(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "seccion"


def _render_tags_html(tags: list[str]) -> str:
    if not tags:
        return ""
    chips = "".join(f'<span class="tag">#{html.escape(tag)}</span>' for tag in tags)
    return f'<div class="tags-row">{chips}</div>'


def _render_cover_html(post: dict[str, Any], is_featured: bool = False) -> str:
    slug = str(post.get("slug", "article"))
    idx = sum(ord(c) for c in slug) % len(COVER_THEMES)
    grad, accent_hex, glow = COVER_THEMES[idx]
    tags = _extract_tags(post)
    topic = html.escape(tags[0] if tags else "Engineering")
    badge_txt = "★ Destacado" if is_featured else topic
    safe_slug = html.escape(slug)
    read_min = _estimate_reading_time(post)
    bg_style = f"background: radial-gradient(circle at 20% 20%, {glow}, transparent 58%), {grad};"
    return f"""
    <div class="post-cover" style="{bg_style}">
      <div class="post-cover-pattern" aria-hidden="true"></div>
      <div class="cover-top">
        <span class="window-dots" aria-hidden="true"><i class="dot-r"></i><i class="dot-y"></i><i class="dot-g"></i></span>
        <span class="cover-badge" style="color:{accent_hex};">{badge_txt}</span>
      </div>
      <div class="cover-art-title">
        <div style="color:{accent_hex}; font-size:0.72rem; margin-bottom:4px;">// {safe_slug}</div>
        <div>$ read --topic="{topic}" --est={read_min}m</div>
      </div>
    </div>
    """


def _render_sidebar(
    posts: list[dict[str, Any]],
    toc_items: Optional[list[tuple[str, str]]] = None,
    profile: Optional[dict[str, Any]] = None,
) -> str:
    prof = profile or {}
    author_name = html.escape(str(prof.get("author_name", "Salazar Gumeta")))
    author_role = html.escape(str(prof.get("author_role", "Senior Backend Architect")))
    initials = html.escape(str(prof.get("avatar_initials", "SG")))
    bio = html.escape(
        str(
            prof.get(
                "bio",
                "Diseño plataformas distribuidas, APIs de alto rendimiento en Python y arquitecturas desacopladas listas para producción.",
            )
        )
    )
    badges = prof.get("badges") or ["Python 3.12", "FastAPI", "Hexagonal", "Distributed Systems"]
    badges_html = "".join(f'<span class="author-badge">{html.escape(str(b))}</span>' for b in badges)

    recent_items = []
    all_tags: list[str] = []
    for p in posts[:5]:
        slug = html.escape(p["slug"])
        title = html.escape(p["title"])
        date_txt = _format_spanish_date(p.get("published_at") or p.get("updated_at"))
        recent_items.append(f'<li><a href="/posts/{slug}">{title}</a><span>{date_txt}</span></li>')
    for p in posts:
        for tag in _extract_tags(p):
            if tag not in all_tags:
                all_tags.append(tag)

    recent_html = (
        f'<ul class="recent-list">{"".join(recent_items)}</ul>'
        if recent_items
        else '<p class="bio-text">Aún no hay publicaciones recientes.</p>'
    )

    toc_card = ""
    if toc_items:
        links = "".join(f'<li><a href="#{html.escape(a)}">{html.escape(l)}</a></li>' for a, l in toc_items)
        toc_card = f"""
        <div class="spotlight-card sidebar-card reveal" style="--delay: 60ms;">
          <h3 class="sidebar-title"><span>En este artículo</span></h3>
          <ul class="toc-list">{links}</ul>
        </div>
        """

    tags_card = ""
    if all_tags:
        tags_card = f"""
        <div class="spotlight-card sidebar-card reveal" style="--delay: 200ms;">
          <h3 class="sidebar-title"><span>Temas populares</span></h3>
          {_render_tags_html(all_tags[:10])}
        </div>
        """

    return f"""
    <aside class="sidebar">
      {toc_card}
      <div class="spotlight-card sidebar-card reveal" id="sobre-mi" style="--delay: 100ms;">
        <h3 class="sidebar-title"><span>Sobre el autor</span></h3>
        <div class="author-box">
          <div class="avatar" aria-hidden="true">{initials}</div>
          <div>
            <div class="author-name">{author_name}</div>
            <div class="author-role">{author_role}</div>
          </div>
        </div>
        <p class="bio-text">{bio}</p>
        <div class="author-badges">{badges_html}</div>
      </div>

      <div class="spotlight-card sidebar-card reveal" style="--delay: 150ms;">
        <h3 class="sidebar-title"><span>Últimas publicaciones</span></h3>
        {recent_html}
      </div>

      {tags_card}
    </aside>
    """


def _layout(
    title: str,
    body: str,
    active_nav: str = "home",
    hero_html: str = "",
    banner_html: str = "",
    extra_head: str = "",
    profile: Optional[dict[str, Any]] = None,
) -> str:
    prof = profile or {}
    blog_name = html.escape(str(prof.get("blog_name", "InkStack Engineering")))
    home_cls = "active" if active_nav == "home" else ""
    posts_cls = "active" if active_nav == "posts" else ""
    return f"""<!doctype html>
<html lang="es" data-theme="dark">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>{html.escape(title)} · {blog_name}</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;700&family=Lora:ital,wght@0,400;0,600;1,400&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
  <style>{BASE_CSS}</style>
  {extra_head}
</head>
<body>
  <div id="scrollProgress" aria-hidden="true"></div>
  {banner_html}
  <header class="topbar">
    <div class="topbar-inner">
      <a class="brand" href="/">
        <span class="brand-mark">&lt;/&gt;</span>
        <span>{blog_name}</span>
      </a>
      <div class="nav-right">
        <nav class="nav-links" aria-label="Navegación principal">
          <a class="{home_cls}" href="/">Inicio</a>
          <a class="{posts_cls}" href="/#articulos">Artículos</a>
          <a href="/#sobre-mi">Sobre mí</a>
        </nav>
        <button id="themeToggleBtn" class="theme-btn" type="button" title="Cambiar tema claro/oscuro" aria-label="Cambiar tema">☀</button>
      </div>
    </div>
  </header>

  {hero_html}

  <main class="page-wrap">
    {body}
  </main>

  <button id="backToTop" type="button" aria-label="Volver arriba" onclick="window.scrollTo({{top:0, behavior:'smooth'}})">&uarr;</button>

  <footer class="site-footer">
    <div class="footer-grid">
      <div>
        <div class="brand" style="margin-bottom:8px;">
          <span class="brand-mark">&lt;/&gt;</span>
          <span>{blog_name}</span>
        </div>
        <p style="margin:0; max-width:460px; font-size:0.9rem;">
          Notas técnicas sobre diseño de software, microservicios resilientes y rendimiento en producción.
        </p>
      </div>
      <form id="newsletterForm" class="newsletter-box">
        <input id="newsletterEmail" class="newsletter-input" type="email" required placeholder="tu@correo.dev" aria-label="Correo para newsletter" />
        <button id="newsletterBtn" class="btn-primary" type="submit" style="padding:10px 20px;">Suscribirme</button>
        <span id="newsletterMsg" style="flex-basis:100%; font-size:0.8rem; color:var(--accent); display:none;"></span>
      </form>
    </div>
    <div class="footer-inner">
      <span>&copy; 2026 {blog_name}. Todos los derechos reservados.</span>
      <span class="footer-mono">crafted with Python &middot; FastAPI &middot; Headless CMS</span>
    </div>
  </footer>
  {INTERACTIVE_JS}
</body>
</html>"""


def render_home_page(
    posts: list[dict[str, Any]],
    error: Optional[str] = None,
    profile: Optional[dict[str, Any]] = None,
) -> str:
    prof = profile or {}
    hero_title = html.escape(str(prof.get("hero_title", "Ingeniería de software, arquitectura limpia y sistemas reales.")))
    hero_subtitle = html.escape(
        str(
            prof.get(
                "hero_subtitle",
                "Ensayos técnicos, patrones de diseño en Python y decisiones de arquitectura explicadas desde el código hasta producción.",
            )
        )
    )
    author_initials = html.escape(str(prof.get("avatar_initials", "SG")))

    hero_html = f"""
    <section class="hero-band">
      <div class="aurora-orb orb-1" aria-hidden="true"></div>
      <div class="aurora-orb orb-2" aria-hidden="true"></div>
      <div class="hero-grid-bg" aria-hidden="true"></div>
      <div class="hero-inner">
        <div class="hero-pill anim-1">
          <span class="hero-dot" aria-hidden="true"></span>
          <span>~/engineering-notes &middot; {len(posts)} artículos publicados</span>
        </div>
        <h1 class="anim-2">{hero_title}</h1>
        <p class="anim-3">{hero_subtitle}</p>
        <div class="hero-actions anim-4">
          <a class="btn-primary" href="/#articulos">Explorar artículos &darr;</a>
          <a class="btn-ghost" href="/#sobre-mi">Sobre el autor</a>
        </div>
      </div>
    </section>
    """

    all_tags: list[str] = []
    for p in posts:
        for t in _extract_tags(p):
            if t not in all_tags:
                all_tags.append(t)

    tag_buttons = ['<button type="button" class="filter-pill active" data-tag="ALL">Todos</button>']
    for t in all_tags[:6]:
        safe_t = html.escape(t)
        tag_buttons.append(f'<button type="button" class="filter-pill" data-tag="{safe_t.lower()}">#{safe_t}</button>')

    toolbar_html = f"""
    <div class="toolbar-bar reveal">
      <div class="search-box">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input id="postSearchInput" class="search-input" type="search" placeholder="Buscar artículos..." />
      </div>
      <div class="filter-pills">{"".join(tag_buttons)}</div>
    </div>
    """

    if error:
        posts_section = f'<div class="alert">{html.escape(error)}</div>'
    elif not posts:
        posts_section = (
            '<div class="spotlight-card post-card featured-card reveal"><div class="post-card-body">'
            '<h2>Próximamente nuevos artículos</h2>'
            '<p class="post-excerpt">Todavía no hay publicaciones disponibles en este blog.</p>'
            '</div></div>'
        )
    else:
        cards: list[str] = []
        for idx, post in enumerate(posts):
            meta = post.get("metadata_values") or {}
            author = html.escape(str(meta.get("author", prof.get("author_name", "Salazar Gumeta"))))
            summary = html.escape(str(meta.get("summary", "Lee el artículo completo para conocer los detalles técnicos.")))
            slug = html.escape(post["slug"])
            title = html.escape(post["title"])
            pub_date = _format_spanish_date(post.get("published_at") or post.get("updated_at"))
            read_min = _estimate_reading_time(post)
            tags_list = _extract_tags(post)
            tags_html = _render_tags_html(tags_list)
            is_featured = idx == 0
            cover_html = _render_cover_html(post, is_featured=is_featured)
            featured_cls = "featured-card" if is_featured else ""
            delay_ms = min(idx * 75, 300)
            search_blob = html.escape(f"{post['title']} {summary} {' '.join(tags_list)}".lower())
            tags_attr = html.escape(",".join(t.lower() for t in tags_list))

            cards.append(
                f"""
                <article class="spotlight-card post-card {featured_cls} reveal" style="--delay: {delay_ms}ms;" data-search="{search_blob}" data-tags="{tags_attr}">
                  <a href="/posts/{slug}" aria-label="{title}">{cover_html}</a>
                  <div class="post-card-body">
                    <div>
                      <div class="post-meta-top">
                        <span>{pub_date}</span>
                        <span>&middot;</span>
                        <span>{read_min} min de lectura</span>
                      </div>
                      <h2><a href="/posts/{slug}">{title}</a></h2>
                      <p class="post-excerpt">{summary}</p>
                      {tags_html}
                    </div>
                    <div class="post-card-footer">
                      <span class="author-inline">
                        <span class="author-mini-avatar" aria-hidden="true">{author_initials}</span>
                        <span><strong>{author}</strong></span>
                      </span>
                      <a class="read-more" href="/posts/{slug}">Leer <span class="arrow">&rarr;</span></a>
                    </div>
                  </div>
                </article>
                """
            )
        posts_section = f'<div class="posts-grid">{"".join(cards)}</div>'

    body = f"""
    <div id="articulos">
      {toolbar_html}
      <div class="layout-grid">
        {posts_section}
        {_render_sidebar(posts, profile=prof)}
      </div>
    </div>
    """
    return _layout("Inicio", body, active_nav="home", hero_html=hero_html, profile=prof)


def _render_blocks_and_toc(blocks: list[dict[str, Any]]) -> tuple[str, list[tuple[str, str]]]:
    sorted_blocks = sorted(blocks, key=lambda b: b.get("order_index", 0))
    parts: list[str] = []
    toc: list[tuple[str, str]] = []

    for idx, block in enumerate(sorted_blocks):
        btype = block.get("block_type", "paragraph")
        payload = block.get("content_payload") or {}
        raw_text = str(payload.get("text", ""))
        text = html.escape(raw_text)

        if btype in ("h2", "heading"):
            anchor = f"{_slugify_heading(raw_text)}-{idx}"
            toc.append((anchor, raw_text))
            parts.append(f'<h2 id="{html.escape(anchor)}">{text}</h2>')
        elif btype == "h3":
            anchor = f"{_slugify_heading(raw_text)}-{idx}"
            toc.append((anchor, raw_text))
            parts.append(f'<h3 id="{html.escape(anchor)}">{text}</h3>')
        elif btype == "code":
            code = html.escape(str(payload.get("code", raw_text)))
            lang = html.escape(str(payload.get("language", "python")))
            parts.append(
                f"""
                <div class="code-window">
                  <div class="code-window-bar">
                    <span class="window-dots"><i class="dot-r"></i><i class="dot-y"></i><i class="dot-g"></i></span>
                    <span>{lang}</span>
                    <button type="button" class="copy-code-btn" onclick="copyCodeBlock(this)">Copiar</button>
                  </div>
                  <pre><code>{code}</code></pre>
                </div>
                """
            )
        elif btype == "quote":
            parts.append(f"<blockquote>{text}</blockquote>")
        elif btype == "callout":
            parts.append(f'<div class="callout">{text}</div>')
        elif btype == "divider":
            parts.append("<hr />")
        else:
            parts.append(f"<p>{text}</p>")

    html_out = "\n".join(parts) if parts else "<p>Este artículo aún no tiene contenido.</p>"
    return html_out, toc


def render_post_page(
    post: dict[str, Any],
    compiled_html: Optional[str],
    metrics: Optional[dict[str, Any]],
    all_posts: Optional[list[dict[str, Any]]] = None,
    is_preview: bool = False,
    profile: Optional[dict[str, Any]] = None,
) -> str:
    del compiled_html, metrics
    prof = profile or {}
    author_initials = html.escape(str(prof.get("avatar_initials", "SG")))

    meta = post.get("metadata_values") or {}
    author = html.escape(str(meta.get("author", prof.get("author_name", "Salazar Gumeta"))))
    summary = html.escape(str(meta.get("summary", "")))
    pub_date = _format_spanish_date(post.get("published_at") or post.get("updated_at"))
    read_min = _estimate_reading_time(post)
    tags_html = _render_tags_html(_extract_tags(post))
    doc_id = html.escape(post["document_id"])
    slug = html.escape(post["slug"])
    title = html.escape(post["title"])
    doc_status = html.escape(str(post.get("status", "BORRADOR")))

    banner_html = ""
    extra_head = ""
    if is_preview:
        banner_html = (
            '<div class="preview-banner" role="status">'
            'MODO PREVISUALIZACIÓN - Este artículo no es público aún'
            f'<span>Estado: {doc_status}</span>'
            '</div>'
        )
    else:
        extra_head = (
            f'<script defer src="{settings.metrics_url}/v1/beacon.js" '
            f'data-site="dev-blog" data-slug="{slug}" data-document-id="{doc_id}"></script>'
        )

    article_html, toc_items = _render_blocks_and_toc(post.get("canvas_blocks") or [])
    posts_pool = all_posts or []
    related = [p for p in posts_pool if p.get("slug") != post.get("slug")][:2]
    related_section = ""
    if related:
        rel_cards = "".join(
            f"""
            <div class="spotlight-card related-card">
              <a href="/posts/{html.escape(r['slug'])}">{html.escape(r['title'])}</a>
              <span>{_format_spanish_date(r.get('published_at') or r.get('updated_at'))} &middot; {_estimate_reading_time(r)} min</span>
            </div>
            """
            for r in related
        )
        related_section = f'<section><h3 style="margin:0 0 14px; color:var(--text-title);">Artículos relacionados</h3><div class="related-grid">{rel_cards}</div></section>'

    body = f"""
    <div class="layout-grid">
      <div class="anim-1">
        <a class="back-link" href="/">&larr; Volver al blog</a>
        <article>
          <header class="article-header">
            {tags_html}
            <h1>{title}</h1>
            {f'<p class="article-lead">{summary}</p>' if summary else ''}
            <div class="article-byline">
              <span class="author-inline">
                <span class="author-mini-avatar" aria-hidden="true">{author_initials}</span>
                <span>Por <strong>{author}</strong></span>
              </span>
              <span>&middot;</span>
              <span>{pub_date}</span>
              <span>&middot;</span>
              <span>{read_min} min de lectura</span>
            </div>
          </header>

          <div class="article-content">{article_html}</div>

          <div class="article-footer-box">
            <div class="spotlight-card share-box">
              <div>
                <strong style="color: var(--text-title);">¿Te resultó útil este artículo?</strong>
                <div style="font-size: 0.85rem; color: var(--text-muted);">Compártelo con tu equipo</div>
              </div>
              <div class="share-actions">
                <button class="share-btn" type="button" onclick="navigator.clipboard.writeText(window.location.href); this.textContent='✓ ¡Copiado!';">Copiar enlace</button>
                <a class="share-btn" href="https://twitter.com/intent/tweet?text={title}" target="_blank" rel="noopener">Compartir en X</a>
              </div>
            </div>
            {related_section}
          </div>
        </article>
      </div>

      {_render_sidebar(posts_pool, toc_items=toc_items, profile=prof)}
    </div>
    """
    page_title = f"[Preview] {post['title']}" if is_preview else post["title"]
    return _layout(page_title, body, active_nav="posts", banner_html=banner_html, extra_head=extra_head, profile=prof)
