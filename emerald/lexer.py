"""Il lexer di Emerald"""

from emerald.tokenizer import tokenize, TOKEN_TYPES


# Parole riservate del linguaggio Emerald
KEYWORDS = {
    "str",
    "num",
    "list",
    "dict",
    "make",
    "if",
    "else",
    "return",
    "import",
    "and",
    "or",
    "not",
    "true",
    "false",
    "null"
}


# Funzione per classificare i token
def classify_tokens(tokens):

    # Lista contenente i token classificati
    classified = []

    # Analisi di ogni token
    for token_type, value, line, position in tokens:

        # Controllo delle parole riservate
        if token_type == TOKEN_TYPES["IDENTIFIER"]:

            if value in KEYWORDS:
                token_type = TOKEN_TYPES["KEYWORD"]

        # Conserva posizione e numero di riga
        classified.append((
            token_type,
            value,
            line,
            position
        ))

    return classified


# Funzione principale del lexer
def analyze(code):

    # Generazione dei token
    tokens = tokenize(code)

    # Classificazione dei token
    classified = classify_tokens(tokens)

    return classified
