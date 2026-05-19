# TOEFL Training Platform (OpenClaw Skill)

> Personal project — learning English with AI. Just a fun side project for TOEFL practice.

## Features

### AI English Tutor (WhatsApp/Telegram)
- Daily structured lessons: Warm-up → Vocabulary → Grammar → Reading → Listening → Speaking → Writing → Evaluation
- Strict ETS-style evaluation with detailed feedback
- TTS voice for pronunciation, listening transcripts, and speaking prompts
- Voice message support for speaking practice

### TOEFL Simulation Web App
Full TOEFL iBT simulation at `http://<vps-ip>:8765/`
- **Reading**: Academic passages with 5 question types (main idea, detail, inference, vocabulary, negative fact)
- **Listening**: Lecture/conversation transcripts with TTS audio playback + comprehension questions
- **Speaking**: TOEFL prompts with 60s timer + voice recording + ETS rubric evaluation
- **Writing**: TOEFL prompts with 30min timer + auto-save + detailed essay evaluation
- **Session Resume**: Auto-saves progress every 10s. Resume from where you left off.
- **Results History**: Track all past test scores and improvements
- **Modal Guard**: Prevents accidental navigation during active tests

### Strictness Level
Adjustable strictness from 1 (gentle) to 10 (very strict). Default: 9.
Use `Set strictness <level>` command with the tutor.

## Tech Stack
- **Backend**: Python Flask + SQLite + Redis
- **AI**: DeepSeek API (question generation & evaluation)
- **TTS**: Xiaomi MiMo `mimo-v2.5-tts`
- **STT**: faster-whisper (local)
- **Storage**: SQLite (persistent) + Redis (cache)

## Installation

```bash
git clone git@github.com:ardiannurcahya/openclaw-toefl-skill.git
cd openclaw-toefl-skill
sudo ./install.sh
```

## Configuration

Edit `web/.env` after installation:
```
DEEPSEEK_API_KEY=sk-your-key
TOEFL_ACCESS_TOKEN=your-secure-token
MIMO_API_KEY=your-mimo-key  # optional
```

## Usage

1. **Chat with English Tutor**: Send messages to the English agent on WhatsApp/Telegram
2. **Take Practice Tests**: Open `http://<vps-ip>:8765/` and login with your token
3. **Review Results**: Check test history in the web app or discuss with the tutor
