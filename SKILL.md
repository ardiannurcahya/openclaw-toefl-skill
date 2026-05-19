# TOEFL Training Platform (OpenClaw Skill)

> Personal project — learning English with AI. Dibuat iseng buat belajar TOEFL.

> ⚠️ No license — this is a personal experimental project.

## Features

### 🎓 AI English Tutor (WhatsApp/Telegram)
- Daily structured lessons: Warm-up → Vocabulary → Grammar → Reading → Listening → Speaking → Writing → Evaluation
- Strict ETS-style evaluation with detailed feedback
- TTS voice for pronunciation, listening transcript, and speaking prompts
- Voice message support for speaking practice

### 🌐 TOEFL Simulation Web App
Full TOEFL iBT simulation at `http://<vps-ip>:8765/`
- **Reading**: Academic passages with 5 question types (main idea, detail, inference, vocabulary, negative fact)
- **Listening**: Lecture/conversation transcripts with TTS audio playback + comprehension questions
- **Speaking**: TOEFL prompts with 60s timer + voice recording + ETS rubric evaluation
- **Writing**: TOEFL prompts with 30min timer + auto-save + detailed essay evaluation
- **Session Resume**: Auto-saves progress every 10s. Resume from where you left off even after closing the browser
- **Results History**: Track all past test scores and improvements
- **Custom Modal Guard**: Prevents accidental navigation during active tests

### Tech Stack
- **Backend**: Python Flask + SQLite + Redis
- **AI**: DeepSeek API (question generation & evaluation)
- **TTS**: Xiaomi MiMo `mimo-v2.5-tts`
- **STT**: faster-whisper (local)
- **Storage**: SQLite (persistent) + Redis (cache)

## Installation

```bash
# Clone the skill
git clone https://github.com/ncardian/openclaw-toefl-skill
cd openclaw-toefl-skill

# Install via OpenClaw
openclaw skill install .

# Or use the install script directly
chmod +x install.sh
./install.sh
```

## Configuration

Required environment variables in OpenClaw config (`~/.openclaw/openclaw.json`):

```json5
{
  "skills": {
    "entries": {
      "toefl-skill": {
        "enabled": true,
        "env": {
          "TOEFL_ACCESS_TOKEN": "your-secure-token-here",
          "DEEPSEEK_API_KEY": "sk-your-deepseek-key",
          "MIMO_API_KEY": "your-mimo-api-key"
        }
      }
    }
  }
}
```

## Usage

1. **Chat with English Tutor**: Send messages to the English agent on WhatsApp/Telegram
2. **Take Practice Tests**: Open `http://<vps-ip>:8765/` and login with your token
3. **Review Results**: Check test history in the web app or discuss with the tutor

## Commands for English Tutor

| Command | Action |
|---------|--------|
| `Mulai latihan hari ini` | Start daily session |
| `Latih speaking` | Focus on speaking |
| `Latih writing` | Focus on writing |
| `Latih reading` | Focus on reading |
| `Latih listening` | Focus on listening |
| `Simulasi TOEFL` | Full simulation |
| `Review kelemahan saya` | Review weaknesses |

## License

Private - Ardian Nurcahya
