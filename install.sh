#!/bin/bash
# TOEFL Training Platform - Installer
# Plug and play: just run this script and everything is set up.

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

SKILL_DIR="$(cd "$(dirname "$0")" && pwd)"
WEB_DIR="$SKILL_DIR/web"

echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  TOEFL Training Platform Installer${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""

# ── Check root ──
if [ "$EUID" -ne 0 ]; then
  echo -e "${RED}Please run as root.${NC}"
  exit 1
fi

# ── Install system deps ──
echo -e "${YELLOW}[1/5] Installing system dependencies...${NC}"
apt-get update -qq
apt-get install -y -qq redis-server ffmpeg python3-pip 2>&1 | tail -1
systemctl enable redis-server --quiet 2>/dev/null || true
systemctl start redis-server 2>/dev/null || true
echo -e "${GREEN}  ✓ Redis, ffmpeg installed${NC}"

# ── Install Python deps ──
echo -e "${YELLOW}[2/5] Installing Python dependencies...${NC}"
pip3 install flask requests redis -q 2>&1 | tail -1
echo -e "${GREEN}  ✓ Python packages installed${NC}"

# ── Create config file ──
echo -e "${YELLOW}[3/5] Configuring environment...${NC}"
if [ ! -f "$WEB_DIR/.env" ]; then
  ENV_FILE="$WEB_DIR/.env"
  echo "# TOEFL Web App Configuration" > "$ENV_FILE"
  echo "# Set your keys below" >> "$ENV_FILE"
  echo "" >> "$ENV_FILE"
  echo "# Required: DeepSeek API key" >> "$ENV_FILE"
  echo "DEEPSEEK_API_KEY=" >> "$ENV_FILE"
  echo "" >> "$ENV_FILE"
  echo "# Required: Access token for the web app" >> "$ENV_FILE"
  echo "TOEFL_ACCESS_TOKEN=" >> "$ENV_FILE"
  echo "" >> "$ENV_FILE"
  echo "# Optional: MiMo TTS API" >> "$ENV_FILE"
  echo "MIMO_API_KEY=" >> "$ENV_FILE"
  echo "MIMO_BASE_URL=https://token-plan-sgp.xiaomimimo.com/v1" >> "$ENV_FILE"
  chmod 600 "$ENV_FILE"
  echo -e "${YELLOW}  ⚠ Edit $ENV_FILE and add your API keys${NC}"
else
  echo -e "${GREEN}  ✓ .env already exists${NC}"
fi

# ── Set up systemd service ──
echo -e "${YELLOW}[4/5] Setting up systemd service...${NC}"
cat > /etc/systemd/system/toefl-simulasi.service << SERVICEEOF
[Unit]
Description=TOEFL Simulation Web App
After=network.target redis-server.service

[Service]
Type=simple
User=root
WorkingDirectory=$WEB_DIR
EnvironmentFile=$WEB_DIR/.env
ExecStart=/usr/bin/python3 app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
SERVICEEOF

systemctl daemon-reload
systemctl enable toefl-simulasi.service --quiet
systemctl restart toefl-simulasi.service
echo -e "${GREEN}  ✓ systemd service installed & started${NC}"

# ── Initialize database ──
echo -e "${YELLOW}[5/5] Initializing database...${NC}"
cd "$WEB_DIR"
python3 -c "from database import init_db; init_db(); print('  ✓ SQLite database created')" 2>/dev/null || echo "  ⚠ database.py not found, skipping"
cd "$SKILL_DIR"

# ── Done ──
echo ""
echo -e "${GREEN}========================================${NC}"
echo -e "${GREEN}  Installation Complete! 🎉${NC}"
echo -e "${GREEN}========================================${NC}"
echo ""
echo -e "   Web App: ${YELLOW}http://$(curl -s ifconfig.me 2>/dev/null || hostname -I | awk '{print $1}'):8765/${NC}"
echo ""
echo -e "   ${YELLOW}IMPORTANT:${NC}"
echo -e "   Edit ${YELLOW}$WEB_DIR/.env${NC} with your API keys:"
echo -e "     - DEEPSEEK_API_KEY (required)"
echo -e "     - TOEFL_ACCESS_TOKEN (required)"
echo -e "     - MIMO_API_KEY (optional, for TTS)"
echo ""
echo -e "   Then restart: ${YELLOW}systemctl restart toefl-simulasi.service${NC}"
echo ""
