
import emerald.parser as emerald_parser
from emerald.runner import run

"""La shell interattiva di Emerald"""

# La shell interattiva di Emerald, che permette all'utente
# di inserire comandi e visualizzare i risultati.
def main():
    print("Benvenuto in Emerald 1.0! Digita 'exit' per uscire.")
    print()

    while True:
        try:
            code = input("emerald> ")

            if code.strip() == "exit":
                print("Arrivederci!")
                break

            # Analizza il codice Emerald.
            instructions = emerald_parser.main(code)

            # Esegue le istruzioni.
            run(instructions)

        except KeyboardInterrupt:
            print("\nArrivederci!")
            break

        except EOFError:
            print("\nArrivederci!")
            break


if __name__ == "__main__":
    main()
