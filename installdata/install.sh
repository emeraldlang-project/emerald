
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

mkdir -p "$HOME/.local"

# Rimuove la vecchia installazione
rm -rf "$INSTALL_DIR"

mkdir -p "$INSTALL_DIR"

# Copia tutto tranne gli installer
for item in "$SOURCE_DIR"/* "$SOURCE_DIR"/.[!.]*; do
    [ -e "$item" ] || continue

    name="$(basename "$item")"

    case "$name" in
        install.sh|install.bat)
            continue
            ;;
    esac

    cp -a "$item" "$INSTALL_DIR/"
done

echo -e "${GREEN}File copiati!${NC}"

echo "[2/4] Configurazione eseguibile..."

# PyInstaller genera la cartella emerald contenente il vero programma
if [ ! -f "$INSTALL_DIR/emerald/emerald" ]; then
    echo -e "${RED}Errore: eseguibile Emerald non trovato!${NC}"
    exit 1
fi

chmod +x "$INSTALL_DIR/emerald/emerald"

# Crea un launcher richiamabile dal terminale
mkdir -p "$HOME/.local/bin"

cat > "$HOME/.local/bin/emerald" <<'EOF'
#!/usr/bin/env bash
exec "$HOME/.local/emerald/emerald/emerald" "$@"
EOF

chmod +x "$HOME/.local/bin/emerald"

echo -e "${GREEN}Launcher creato!${NC}"

echo "[3/4] Configurazione PATH..."

PATH_LINE='export PATH="$HOME/.local/bin:$PATH"'

add_to_path() {
    local FILE="$1"
    touch "$FILE"

    if ! grep -Fxq "$PATH_LINE" "$FILE"; then
        echo "" >> "$FILE"
        echo "# Emerald PATH" >> "$FILE"
        echo "$PATH_LINE" >> "$FILE"
    fi
}

echo ""
echo "Quale shell utilizzi?"
echo "1) Bash"
echo "2) Zsh"
echo "3) Entrambe"
echo ""

read -rp "Scelta [1-3]: " SHELL_CHOICE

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
echo -e "${GREEN}Emerald installato correttamente!${NC}"
echo ""
echo "Percorso: $INSTALL_DIR"
echo ""
echo "Riapri il terminale oppure esegui:"
echo "export PATH=\"$HOME/.local/bin:\$PATH\""
echo ""
echo "Per avviare Emerald:"
echo "emerald"
echo ""
