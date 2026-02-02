#!/usr/bin/env bash

echo "======================================"
echo "   Scout - Domain Reconnaissance Tool"
echo "======================================"
echo ""

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${YELLOW}[~] Checking Python installation...${NC}"

if command -v python3 &>/dev/null; then
    PYTHON_CMD="python3"
    PIP_CMD="pip3"
elif command -v python &>/dev/null; then
    PYTHON_VERSION=$(python -c 'import sys; print(sys.version_info[0])')
    if [ "$PYTHON_VERSION" -lt 3 ]; then
        echo -e "${RED}[!] Python 3.6+ is required. Found Python 2.${NC}"
        exit 1
    fi
    PYTHON_CMD="python"
    PIP_CMD="pip"
else
    echo -e "${RED}[!] Python is not installed. Please install Python 3.6+${NC}"
    exit 1
fi

echo -e "${GREEN}[+] Found $PYTHON_CMD${NC}"

echo -e "${YELLOW}[~] Checking pip installation...${NC}"

if ! command -v $PIP_CMD &>/dev/null; then
    echo -e "${RED}[!] pip is not installed. Please install pip first.${NC}"
    echo "    Try: sudo apt install python3-pip (Debian/Ubuntu)"
    echo "    Or:  brew install python (macOS)"
    exit 1
fi

echo -e "${GREEN}[+] Found $PIP_CMD${NC}"

echo ""
echo -e "${YELLOW}[~] Installing Python dependencies...${NC}"

$PIP_CMD install -r requirements.txt

if [ $? -ne 0 ]; then
    echo -e "${RED}[!] Failed to install dependencies${NC}"
    echo "    Try running: sudo $PIP_CMD install -r requirements.txt"
    exit 1
fi

echo -e "${GREEN}[+] Dependencies installed successfully${NC}"

echo ""
echo -e "${YELLOW}[~] Setting permissions...${NC}"
chmod +x scout.py

if [ $? -eq 0 ]; then
    echo -e "${GREEN}[+] Made scout.py executable${NC}"
fi

echo ""
echo -e "${YELLOW}[~] Creating system-wide command...${NC}"

CURRENT_DIR=$(pwd)
SCOUT_PATH="$CURRENT_DIR/scout.py"

if [ -w /usr/local/bin ]; then
    cp scout.py /usr/local/bin/scout
    chmod +x /usr/local/bin/scout
    echo -e "${GREEN}[+] Installed 'scout' command system-wide${NC}"
else
    echo -e "${YELLOW}[!] Need sudo to install system-wide command${NC}"
    sudo cp scout.py /usr/local/bin/scout 2>/dev/null
    sudo chmod +x /usr/local/bin/scout 2>/dev/null
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}[+] Installed 'scout' command system-wide${NC}"
    else
        echo -e "${YELLOW}[!] Could not install system-wide. Run with: python3 scout.py${NC}"
    fi
fi

echo ""
echo -e "${YELLOW}[~] Verifying installation...${NC}"

if command -v scout &>/dev/null; then
    echo -e "${GREEN}[+] Scout installed successfully!${NC}"
    echo ""
    echo "======================================"
    echo "   Installation Complete!"
    echo "======================================"
    echo ""
    echo "Usage:"
    echo "  scout -f domains.txt -l"
    echo "  cat domains.txt | scout -l"
    echo "  scout -d example.com -v"
    echo ""
    echo "Run 'scout --help' for more options"
else
    echo -e "${GREEN}[+] Installation complete!${NC}"
    echo ""
    echo "Run with: python3 scout.py --help"
fi

echo ""
