# TOEFL Training Platform 🎓

> Personal project — learning English with AI. Just a fun side project to practice English.

> ⚠️ **Disclaimer:** This is NOT a guaranteed TOEFL prep course. It's just a daily learning tool. Use it for practice, but don't expect this alone to boost your TOEFL score. Real TOEFL tests require professional guidance, official materials, and understanding of the actual test format.

## 🔗 Links
- **Owner:** [ardiannurcahya](https://github.com/ardiannurcahya)
- **Skill:** OpenClaw skill — install via `openclaw skill install`

---

## ✨ Features

### 🤖 AI English Tutor (WhatsApp/Telegram)
- Daily structured TOEFL lessons
- Speaking & writing evaluation using ETS rubrics
- TTS voice for pronunciation practice & listening
- Voice message support for speaking practice

### 🌐 Web Simulation (Flask + SQLite + Redis)
- **Reading:** Academic passages + 5 question types + timer
- **Listening:** Transcript + TTS audio + comprehension questions
- **Speaking:** TOEFL prompts + voice recording + 60s timer
- **Writing:** TOEFL prompts + 30min timer + auto-save
- **Session Resume:** Auto-save every 10s. Resume after close/crash
- **Results History:** Track all past scores

## 🎚️ Strictness Level

You can adjust how strict the tutor is:
- `Set strictness 10` — Very strict, zero sugarcoating
- `Set strictness 5` — Balanced
- `Set strictness 1` — Gentle
- Default: **9 (Very Strict)**

## 🏗️ Tech Stack

| Layer | Tech |
|-------|------|
| Backend | Python Flask |
| Frontend | HTML + CSS + Vanilla JS |
| Database | SQLite |
| Cache | Redis |
| AI | DeepSeek API |
| TTS | Xiaomi MiMo |
| STT | faster-whisper |

## 📁 Structure

```
toefl-skill/
├── SKILL.md          # OpenClaw skill documentation
├── skill.json         # Skill manifest
├── install.sh         # One-command setup script
├── uninstall.sh       # Cleanup script
├── agent/             # English Tutor agent configs
└── web/               # Flask web app
    ├── app.py
    ├── database.py    # SQLite layer
    ├── cache.py       # Redis caching
    ├── templates/     # HTML templates (Jinja2)
    └── static/        # CSS + JS
```

## 🚀 Installation

```bash
git clone git@github.com:ardiannurcahya/openclaw-toefl-skill.git
cd openclaw-toefl-skill
sudo ./install.sh
```

Required env vars (set in `web/.env`):
- `DEEPSEEK_API_KEY` — for question generation & evaluation
- `TOEFL_ACCESS_TOKEN` — for web app login
- `MIMO_API_KEY` — (optional) for TTS audio

## 💬 Commands

| Command | Action |
|---------|--------|
| `Mulai latihan hari ini` | Start daily session |
| `Latih speaking` / `writing` / `reading` / `listening` | Focus practice |
| `Simulasi TOEFL` | Full simulation |
| `Set strictness <1-10>` | Adjust strictness level |
| `Review kelemahan saya` | Review weaknesses |
