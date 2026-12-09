"""Il tokenizer di Emerald"""

import re


# Tipi di token riconosciuti dal linguaggio
TOKEN_TYPES = {
    "KEYWORD": "KEYWORD",
    "IDENTIFIER": "IDENTIFIER",
    "STRING": "STRING",
    "NUMBER": "NUMBER",
    "OPERATOR": "OPERATOR",
    "SYMBOL": "SYMBOL",
    "NEWLINE": "NEWLINE",
    "INDENT": "INDENT",
    "DEDENT": "DEDENT",
    "EOF": "EOF"
}


# Operatori riconosciuti dal linguaggio
OPERATORS = (
    "**", "==", "!=", ">=", "<=", "+=", "-=",
    "*=", "/=", "+", "-", "*", "/", "%",
    "=", ">", "<"
)


# Simboli riconosciuti dal linguaggio
SYMBOLS = "(),:[]{}"


# Funzione per rimuovere i commenti dal codice
def remove_comments(code):

    # Risultato senza commenti
    result = []

    # Stato del commento multilinea
    inside_comment = False

    # Analisi di ogni riga
    for line in code.splitlines():

        cleaned = ""
        position = 0
        quote = None

        # Analisi dei caratteri della riga
        while position < len(line):

            char = line[position]

            # Gestione delle stringhe
            if quote:

                cleaned += char

                if char == "\\" and position + 1 < len(line):
                    position += 1
                    cleaned += line[position]

                elif char == quote:
                    quote = None

                position += 1
                continue

            # Gestione dei commenti multilinea
            if inside_comment:

                if line[position:position + 2] == "*/":
                    inside_comment = False
                    position += 2
                else:
                    position += 1

                continue

            # Inizio di una stringa
            if char in ('"', "'"):
                quote = char
                cleaned += char
                position += 1
                continue

            # Commento singola riga
            if line[position:position + 2] == "//":
                break

            # Inizio di un commento multilinea
            if line[position:position + 2] == "/*":
                inside_comment = True
                position += 2
                continue

            cleaned += char
            position += 1

        result.append(cleaned)

    # Controlla che i commenti siano terminati
    if inside_comment:
        raise SyntaxError("Commento multilinea non terminato")

    return result


# Funzione per generare i token di una singola riga
def tokenize_line(line, line_number):

    # Lista dei token della riga
    tokens = []

    # Posizione corrente
    position = 0

    # Analisi dei caratteri
    while position < len(line):

        char = line[position]

        # Ignora gli spazi
        if char.isspace():
            position += 1
            continue

        # Riconoscimento delle stringhe
        if char in ('"', "'"):

            quote = char
            start = position
            position += 1
            value = ""

            while position < len(line) and line[position] != quote:

                # Gestione dei caratteri di escape
                if line[position] == "\\" and position + 1 < len(line):
                    position += 1

                    escapes = {
                        "n": "\n",
                        "t": "\t",
                        "r": "\r",
                        "\\": "\\",
                        '"': '"',
                        "'": "'"
                    }

                    value += escapes.get(line[position], line[position])

                else:
                    value += line[position]

                position += 1

            # Controllo della chiusura della stringa
            if position >= len(line):
                raise SyntaxError(
                    f"Stringa non terminata alla riga {line_number}"
                )

            position += 1

            tokens.append((
                TOKEN_TYPES["STRING"],
                value,
                line_number,
                start
            ))

            continue

        # Riconoscimento di due numeri interi o decimali
        if char.isdigit() or (
            char == "." and position + 1 < len(line)
            and line[position + 1].isdigit()
        ):

            start = position

            # Riconoscimento del numero
            match = re.match(r"\d+(\.\d+)?|\.\d+", line[position:])

            value = match.group()
            position += len(value)

            tokens.append((
                TOKEN_TYPES["NUMBER"],
                value,
                line_number,
                start
            ))

            continue

        # Riconoscimento degli identificatori
        if char.isalpha() or char == "_":

            start = position

            while position < len(line):
                if line[position].isalnum() or line[position] == "_":
                    position += 1
                else:
                    break

            value = line[start:position]

            tokens.append((
                TOKEN_TYPES["IDENTIFIER"],
                value,
                line_number,
                start
            ))

            continue

        # Riconoscimento degli operatori
        operator_found = False

        for operator_value in OPERATORS:

            if line.startswith(operator_value, position):

                tokens.append((
                    TOKEN_TYPES["OPERATOR"],
                    operator_value,
                    line_number,
                    position
                ))

                position += len(operator_value)
                operator_found = True
                break

        if operator_found:
            continue

        # Riconoscimento dei simboli
        if char in SYMBOLS:

            tokens.append((
                TOKEN_TYPES["SYMBOL"],
                char,
                line_number,
                position
            ))

            position += 1
            continue

        # Carattere non riconosciuto
        raise SyntaxError(
            f"Carattere non riconosciuto '{char}' "
            f"alla riga {line_number}, colonna {position + 1}"
        )

    return tokens


# Funzione principale per suddividere il codice in token
def tokenize(code):

    # Rimuove i commenti
    lines = remove_comments(code)

    # Lista contenente tutti i token
    tokens = []

    # Livelli di indentazione
    indentation = [0]

    # Analisi di ogni riga
    for line_number, line in enumerate(lines, start=1):

        # Ignora le righe vuote
        if not line.strip():
            continue

        # Controlla l'indentazione
        spaces = len(line) - len(line.lstrip(" "))

        # Non permette tabulazioni
        if line.startswith("\t"):
            raise SyntaxError(
                f"Usa gli spazi per indentare alla riga {line_number}"
            )

        # Riconoscimento di un nuovo blocco
        if spaces > indentation[-1]:

            indentation.append(spaces)

            tokens.append((
                TOKEN_TYPES["INDENT"],
                spaces,
                line_number,
                0
            ))

        # Chiusura di uno o più blocchi
        elif spaces < indentation[-1]:

            while spaces < indentation[-1]:

                indentation.pop()

                tokens.append((
                    TOKEN_TYPES["DEDENT"],
                    None,
                    line_number,
                    0
                ))

            # Controlla che l'indentazione sia coerente
            if spaces != indentation[-1]:
                raise SyntaxError(
                    f"Indentazione non valida alla riga {line_number}"
                )

        # Generazione dei token della riga
        tokens.extend(
            tokenize_line(line[spaces:], line_number)
        )

        # Fine della riga
        tokens.append((
            TOKEN_TYPES["NEWLINE"],
            None,
            line_number,
            len(line)
        ))

    # Chiude tutti i blocchi rimasti aperti
    while len(indentation) > 1:

        indentation.pop()

        tokens.append((
            TOKEN_TYPES["DEDENT"],
            None,
            len(lines),
            0
        ))

    # Segnale di fine del codice
    tokens.append((
        TOKEN_TYPES["EOF"],
        None,
        len(lines) + 1,
        0
    ))

    return tokens
