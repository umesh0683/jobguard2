# JobGuard — AI-Powered Fake Job Scam Detector

> Protecting Indian university students from fake job and internship scams using Google Gemini AI.

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Environment Variables](#environment-variables)
  - [Running the App](#running-the-app)
- [Demo Users](#demo-users)
- [REST API](#rest-api)
- [Modules](#modules)
- [Security](#security)
- [Configuration](#configuration)
- [License](#license)

---

## Overview

**JobGuard** is a full-stack Flask web application that helps Indian university students identify and avoid fake job scams. Every analysis decision is made entirely by **Google Gemini AI** — Python only formats prompts, calls the API, and parses the JSON response. Zero hardcoded scoring rules exist anywhere in the codebase.

Students can paste job posting text, submit a URL, or upload a PDF/image, and receive a complete threat analysis including:

- A **0–100 scam risk score** with confidence rating
- **Module-level breakdown** (email, URL, content, payment, behaviour, threat intelligence)
- **Psychological manipulation profiling** with a Chart.js radar chart
- **Scam Genome** — a DNA-style fingerprint classifying the scam family and mutation score
- **Scammer behavioural profile** with geographic and operational estimates
- **30-day Gemini-powered threat forecast** aligned to the Indian academic calendar
- **Scam network graph** (D3.js force-directed) linking entities across session scans
- **AI chat assistant** for real-time student guidance

---

## Features

| Feature | Description |
|---|---|
| 🧠 Gemini AI Analysis | All scoring and evaluation is done by Google Gemini — no hardcoded rules |
| 📄 Multi-Input Support | Paste text, submit a URL, or upload PDF / image (OCR with Tesseract + PyMuPDF) |
| 🧬 Scam Genome | Classifies scams into 5 families (ALPHA–OMEGA) with mutation scoring |
| 🕸️ Network Graph | D3.js force-directed graph showing links between scam entities across scans |
| 📅 Threat Forecast | Gemini-generated 30-day risk calendar tied to Indian placement seasons |
| 🧪 Psychological Analysis | Chart.js radar chart of 6 manipulation principles (Cialdini model) |
| 🛡️ Scammer Profile | Behavioural, operational, and geographic profiling of the threat actor |
| 🔒 Auth & Rate Limiting | Login with account lockout, CSRF protection, Flask-Limiter, security headers |
| ⚙️ Admin Dashboard | Admins get forecast widgets, network graph, genome map, and alert generation |
| 📡 REST API | Authenticated REST endpoints for external integrations (X-API-Key) |
| 💬 AI Chat Assistant | Context-aware chatbot aware of the current scan result |

---

## Architecture

Scan results are stored **server-side** in a filesystem-backed Flask-Session (not in the 4 KB cookie), keyed by session ID. No scan data is persisted to the database.
Browser │ ├── Flask Routes (routes/) │     ├── main.py     — Home, About, Dashboard │     ├── scanner.py  — Scan input, Analysis, Results │     ├── admin.py    — Admin: Network, Forecast, Genome, Profiles, Alerts │     ├── auth.py     — Login / Logout │     └── api.py      — REST API (v1) │ ├── Modules (modules/) │     ├── gemini_engine.py     — ALL AI intelligence (central brain) │     ├── feature_extractor.py — Raw fact extraction (zero scoring) │     ├── ocr_engine.py        — PDF / Image / URL text extraction │     ├── forecast_engine.py   — 30-day scam forecast │     ├── scam_genome.py       — Genome D3.js visualisation prep │     ├── scammer_profiler.py  — Profile formatting + consolidation │     ├── network_graph.py     — NetworkX + D3.js graph builder │     └── psych_analyzer.py    — Chart.js radar chart prep │ ├── Models (models/) │     └── user.py  — ONLY database model (SQLite via Flask-SQLAlchemy) │ └── Utils (utils/) ├── helpers.py    — Sanitisation, validation, formatting └── decorators.py — @admin_required, @api_key_required
---

## Tech Stack

| Layer | Technology |
|---|---|
| Web Framework | Flask 3.0 |
| AI Engine | Google Gemini (`gemini-1.5-flash` default) |
| Database | SQLite via Flask-SQLAlchemy 3.1 (users only) |
| Sessions | Flask-Session (filesystem backend) |
| Auth | Flask-Login + Flask-WTF (CSRF) |
| Real-time | Flask-SocketIO (threading mode — eventlet removed for Python 3.12+) |
| OCR | PyMuPDF (PDF), Pytesseract + OpenCV (images), BeautifulSoup (URLs) |
| NLP | spaCy (`en_core_web_sm`) for company name extraction |
| Graph | NetworkX (metrics) + D3.js (visualisation) |
| Charts | Chart.js (radar), D3.js (genome tree, network graph, forecast calendar) |
| Rate Limiting | Flask-Limiter |
| Security | bleach (sanitisation), security headers via `after_request` |
| Frontend | Bootstrap 5 + custom CSS |

---

## Project Structure
jobguard/ ├── app.py                  # Application factory + entry point ├── config.py               # All configuration (env-driven) ├── requirements.txt        # Python dependencies ├── .env.example            # Environment variable template │ ├── models/ │   ├── init.py         # SQLAlchemy db instance │   └── user.py             # User model (only DB model) │ ├── routes/ │   ├── init.py │   ├── main.py             # /, /about, /dashboard │   ├── scanner.py          # /scan/, /scan/analyze, /scan/results, /scan/chat │   ├── auth.py             # /auth/login, /auth/logout │   ├── admin.py            # /admin/dashboard, /network, /forecast, /genome, etc. │   └── api.py              # /api/v1/health, /analyze, /forecast, /quick-verdict │ ├── modules/ │   ├── init.py │   ├── gemini_engine.py    # Central Gemini AI wrapper │   ├── feature_extractor.py │   ├── ocr_engine.py │   ├── forecast_engine.py │   ├── scam_genome.py │   ├── scammer_profiler.py │   ├── network_graph.py │   └── psych_analyzer.py │ ├── utils/ │   ├── init.py │   ├── helpers.py │   └── decorators.py │ ├── templates/              # Jinja2 HTML templates │   ├── base.html │   ├── index.html │   ├── scanner.html │   ├── results.html │   ├── login.html │   ├── dashboard_student.html │   ├── dashboard_admin.html │   ├── scam_network.html │   ├── forecast.html │   ├── genome_map.html │   ├── scammer_profile.html │   ├── alerts.html │   ├── about.html │   └── error.html │ ├── static/ │   ├── css/ │   │   ├── main.css │   │   └── dashboard.css │   └── js/ │       ├── scanner.js │       ├── dashboard.js │       ├── genome_viz.js │       └── network_graph.js │ └── flask_sessions/         # Server-side session files (auto-created)



---

## Getting Started

### Prerequisites

- Python 3.11 or 3.12
- A free **Google Gemini API key** — get one at [https://aistudio.google.com/](https://aistudio.google.com/)
- Tesseract OCR (for image input support)
  - **Windows:** [UB-Mannheim installer](https://github.com/UB-Mannheim/tesseract/wiki)
  - **Ubuntu:** `sudo apt install tesseract-ocr tesseract-ocr-hin tesseract-ocr-tel tesseract-ocr-tam`
  - **macOS:** `brew install tesseract tesseract-lang`

### Installation


