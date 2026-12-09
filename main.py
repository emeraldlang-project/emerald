"""Il punto di ingresso principale di Emerald"""

import sys
from pathlib import Path

from emerald.parser import main as parse
from emerald.runner import run

# Informazioni sulla versione di Emerald
VERSION = "1.0.0"


# Funzione per mostrare le informazioni della CLI
def show_help():

    print(f"""
Emerald {VERSION}

Utilizzo:
    emerald                         Avvia la REPL
    emerald <file.em>               Esegue un file
    emerald -c "<comando>"          Esegue un comando

Opzioni:
    -h, --help                      Mostra questo messaggio
    -v, --version                   Mostra la versione
    -c                              Esegue un comando
""")


# Funzione per avviare la REPL
def start_repl():
    import repl
    repl.main()

# Funzione per eseguire un file Emerald

def execute_file(filename):

    # Controlla che il file esista
    file = Path(filename)

    if not file.is_file():
        print(f"[CLI001] File non trovato: {filename}")
        return 1

    # Legge il codice sorgente
    try:
        code = file.read_text(encoding="utf-8")

    except OSError as error:
        print(f"[CLI002] Impossibile leggere il file: {error}")
        return 1

    # Analizza il codice
    instructions = parse(code)

    # Esegue le istruzioni
    run(instructions)

    return 0



# Funzione principale della CLI
def main():

    # Recupera gli argomenti della CLI
    args = sys.argv[1:]

    # Nessun argomento: avvia la REPL
    if not args:
        start_repl()
        return 0

    # Mostra l'aiuto
    if args[0] in ("-h", "--help"):
        show_help()
        return 0

    # Mostra la versione
    if args[0] in ("-v", "--version"):
        print(f"Emerald {VERSION}")
        return 0

    # Esegue un comando direttamente
    if args[0] == "-c":

        if len(args) < 2:
            print("[CLI003] Specifica un comando da eseguire.")
            return 1

        parse(" ".join(args[1:]))
        return 0

    # Esegue un file
    if len(args) == 1:
        return execute_file(args[0])

    # Argomenti non riconosciuti
    show_help()
    return 1


# Avvio della CLI
if __name__ == "__main__":
    sys.exit(main())
