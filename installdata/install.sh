
#!/usr/bin/env bash

# Emerald Installer

set -e

SOURCE_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
INSTALL_DIR="$HOME/.local/emerald"

GREEN='\033[0;32m'
RED='\033[0;31m'
NC='\033[0m'

echo ""
echo "================================"
echo "       EMERALD INSTALLER"
echo "================================"
echo ""

echo "[1/4] Preparazione installazione..."

mkdir -p "$INSTALL_DIR"

# Copia tutto tranne install.sh
find "$SOURCE_DIR" -mindepth 1 -maxdepth 1 \
    ! -name "install.sh" \
    -exec cp -a -t "$INSTALL_DIR" -- {} +

echo -e "${GREEN}File copiati!${NC}"

# Controlla che esista il launcher
if [ ! -f "$INSTALL_DIR/emerald" ]; then
    echo -e "${RED}Errore: file emerald non trovato!${NC}"
    exit 1
fi

echo "[2/4] Permessi..."

chmod +x "$INSTALL_DIR/emerald"

echo -e "${GREEN}File emerald reso eseguibile!${NC}"

echo ""
echo "[3/4] Configurazione PATH"
echo ""
echo "Quale shell utilizzi?"
echo "1) Bash"
echo "2) Zsh"
echo "3) Entrambe"
echo ""

read -rp "Scelta [1-3]: " SHELL_CHOICE

PATH_LINE='export PATH="$HOME/.local/emerald:$PATH"'

add_to_path() {
    local FILE="$1"

    touch "$FILE"

    if ! grep -Fxq "$PATH_LINE" "$FILE"; then
        echo "" >> "$FILE"
        echo "# Emerald PATH" >> "$FILE"
        echo "$PATH_LINE" >> "$FILE"
    fi
}

case "$SHELL_CHOICE" in
    1)
        add_to_path "$HOME/.bashrc"
        ;;
    2)
        add_to_path "$HOME/.zshrc"
        ;;
    3)
        add_to_path "$HOME/.bashrc"
        add_to_path "$HOME/.zshrc"
        ;;
    *)
        echo -e "${RED}Scelta non valida!${NC}"
        exit 1
        ;;
esac

echo ""
echo "[4/4] Installazione completata!"
echo ""
echo -e "${GREEN}Emerald è stato installato!${NC}"
echo ""
echo "Percorso: $INSTALL_DIR"
echo ""
echo "Per iniziare, riapri il terminale oppure esegui:"
echo ""
echo "source ~/.bashrc"
echo "oppure"
echo "source ~/.zshrc"
echo ""
echo "Poi digita:"
echo ""
echo "emerald"
echo ""
