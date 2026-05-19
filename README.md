# TOEFL Training Platform 🎓

> Personal project — learning English with AI. Dibuat iseng-iseng aja buat belajar TOEFL.

## 🔗 Repo Links
- **Owner:** [ardiannurcahya](https://github.com/ardiannurcahya)
- **Skill:** OpenClaw skill — install via `openclaw skill install`

---

## 🎚️ Strictness Level

Bisa atur tingkat ketegasan tutor:
- `Set strictness 10` — sangat tegas, zero sugarcoating
- `Set strictness 5` — seimbang
- `Set strictness 1` — santai
- Default: **9 (Sangat Tegas)**

## ✨ Features

### 🤖 AI English Tutor
- Daily structured TOEFL lessons (WhatsApp/Telegram)
- Speaking & writing evaluation with ETS rubrics
- TTS voice pronunciation & listening practice
- Strict, honest feedback — no sugarcoating

### 🌐 Web Simulation (Flask + SQLite + Redis)
- **Reading:** Academic passages + 5 question types + timer
- **Listening:** Transcript + TTS audio + comprehension questions
- **Speaking:** TOEFL prompts + voice recording + 60s timer
- **Writing:** TOEFL prompts + 30min timer + auto-save
- **Session Resume:** Auto-save every 10s. Resume after close/crash
- **Results History:** Track all past scores
- **Modal Guard:** Prevents accidental navigation during active tests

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
├── agent/             # English Tutor agent (SOUL, README, configs)
└── web/               # Flask web app
    ├── app.py
    ├── database.py    # SQLite layer
    ├── cache.py       # Redis caching
    ├── templates/     # HTML templates (Jinja2)
    └── static/        # CSS + JS
```

## 🚀 Installation (OpenClaw)

```bash
openclaw skill install git@github.com:ardiannurcahya/openclaw-toefl-skill.git
```

Required env vars:
- `DEEPSEEK_API_KEY`
- `MIMO_API_KEY` (optional, for TTS)
- `TOEFL_ACCESS_TOKEN`

## 📬 Commands for English Tutor

| Command | Action |
|---------|--------|
| `Mulai latihan hari ini` | Start daily session |
| `Latih speaking` / `writing` / `reading` / `listening` | Focus practice |
| `Simulasi TOEFL` | Full simulation |
| `Review kelemahan saya` | Review weaknesses |

## 🔐 License

Private — Ardian Nurcahya
