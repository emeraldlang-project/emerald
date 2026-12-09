"""Il parser di Emerald"""

from emerald.lexer import analyze

class Parser:
    """Trasforma i token di Emerald in istruzioni."""

    def __init__(self, tokens):
        self.tokens = tokens
        self.position = 0
        self._indent_stack = [0]

    def current(self):
        """Restituisce il token attualmente selezionato."""
        if self.position >= len(self.tokens):
            return None

        return self.tokens[self.position]

    def advance(self):
        """Passa al token successivo."""
        token = self.current()
        self.position += 1
        return token

    def expect(self, value):
        """Verifica che il token corrente abbia il valore richiesto."""
        token = self.current()

        if token is None or token[1] != value:
            raise SyntaxError(
                f"Atteso '{value}'"
            )

        return self.advance()

    def parse(self):
        """Avvia l'analisi del programma."""

        # Dividiamo il flusso di token in singole righe.
        lines = []
        current_line = []
        indentation = 0

        for token in self.tokens:
            token_type, value, line, column = token

            if token_type == "INDENT":
                indentation += 1
                continue

            if token_type == "DEDENT":
                indentation -= 1
                continue

            if token_type == "NEWLINE":
                if current_line:
                    lines.append((indentation, current_line))
                    current_line = []

                continue

            if token_type == "EOF":
                break

            current_line.append(token)

        if current_line:
            lines.append((indentation, current_line))

        self.lines = lines
        self.position = 0

        return self.parse_block(0)

    def parse_block(self, indentation):
        """Analizza tutte le istruzioni di un blocco."""

        instructions = []

        while self.position < len(self.lines):

            current_indent, tokens = self.lines[self.position]

            # Un'indentazione minore indica la fine del blocco.
            if current_indent < indentation:
                break

            # Un'indentazione maggiore non prevista è un errore.
            if current_indent > indentation:
                raise SyntaxError(
                    "Indentazione non prevista"
                )

            self.position += 1

            if not tokens:
                continue

            instruction = self.parse_instruction(tokens)

            if instruction is not None:
                instructions.append(instruction)

        return instructions

    def parse_instruction(self, tokens):
        """Riconosce e analizza una singola istruzione."""

        # Estraiamo i valori mantenendo il tipo delle stringhe.
        values = []

        for token in tokens:
            token_type, value = token[0], token[1]

            if token_type == "STRING":
                # Ripristiniamo le virgolette per il Runner.
                values.append(repr(value))
            else:
                values.append(value)

        constant = False

        if values[0] == "*":
            constant = True
            values = values[1:]

        if values and values[0] in ("str", "num", "list", "dict"):

            if len(values) < 3:
                raise SyntaxError("Dichiarazione incompleta")

            variable_type = values[0]
            variable_name = values[1]

            return {
                "type": "declaration",
                "variable_type": variable_type,
                "name": variable_name,
                "constant": constant,
                "value": values[2:]
            }

        if values[0] == "print":
            return {
                "type": "print",
                "arguments": values[1:]
            }

        if values[0] == "make":

            if not values[-1] == ":":
                raise SyntaxError(
                    "Una funzione deve terminare con ':'"
                )

            function_name = values[1].rstrip(",")

            parameters = [
                value.rstrip(",")
                for value in values[2:-1]
            ]

            body = self.parse_child_block()

            return {
                "type": "function",
                "name": function_name,
                "parameters": parameters,
                "body": body
            }


        if values[0] == "if":

            # Memorizziamo l'indentazione dell'if principale.
            parent_indent = self.lines[self.position - 1][0]

            condition = values[1:-1]

            branches = [{
                "condition": condition,
                "body": self.parse_child_block()
            }]

            else_body = None

            # Cerchiamo eventuali else if ed else.
            while self.position < len(self.lines):

                next_indent, next_tokens = self.lines[self.position]

                # else deve trovarsi allo stesso livello dell'if.
                if next_indent != parent_indent:
                    break

                next_values = [token[1] for token in next_tokens]

                if not next_values or next_values[0] != "else":
                    break

                self.position += 1

                if len(next_values) > 1 and next_values[1] == "if":

                    branches.append({
                        "condition": next_values[2:-1],
                        "body": self.parse_child_block()
                    })

                else:
                    else_body = self.parse_child_block()
                    break

            return {
                "type": "if",
                "branches": branches,
                "else": else_body
            }


    def parse_child_block(self):
        """Analizza il blocco indentato successivo."""

        if self.position >= len(self.lines):
            raise SyntaxError("Blocco vuoto")

        child_indent, _ = self.lines[self.position]
        parent_indent = self.lines[self.position - 1][0]

        if child_indent <= parent_indent:
            raise SyntaxError(
                "Il blocco deve essere indentato"
            )

        return self.parse_block(child_indent)



def main(code):
    """Analizza il codice Emerald e restituisce le istruzioni."""

    tokens = analyze(code)

    parser = Parser(tokens)

    return parser.parse()
