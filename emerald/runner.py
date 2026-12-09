"""Il runner di Emerald"""

import ast
import operator

from decimal import Decimal
from types import MappingProxyType

class Environment:
    """Gestisce variabili, costanti e funzioni."""

    def __init__(self, parent=None):
        self.variables = {}
        self.constants = set()
        self.functions = {}
        self.parent = parent

    def define(self, name, value, constant=False):
        """Crea una variabile."""

        if name in self.variables:
            raise RuntimeError(
                f"La variabile '{name}' esiste già."
            )

        self.variables[name] = value

        if constant:
            self.constants.add(name)

    def get(self, name):
        """Recupera il valore di una variabile."""

        if name in self.variables:
            return self.variables[name]

        if self.parent:
            return self.parent.get(name)

        raise RuntimeError(
            f"Variabile non dichiarata: {name}"
        )

    def assign(self, name, value):
        """Modifica una variabile esistente."""

        if name in self.constants:
            raise RuntimeError(
                f"'{name}' è una costante e non può essere modificata."
            )

        if name in self.variables:
            self.variables[name] = value
            return

        if self.parent:
            self.parent.assign(name, value)
            return

        raise RuntimeError(
            f"Variabile non dichiarata: {name}"
        )


BINARY_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

COMPARISON_OPERATORS = {
    ast.Eq: operator.eq,
    ast.NotEq: operator.ne,
    ast.Gt: operator.gt,
    ast.Lt: operator.lt,
    ast.GtE: operator.ge,
    ast.LtE: operator.le,
}

def evaluate_atom(value, environment, float_mode=False):
    """Converte un singolo valore Emerald nel suo valore Python."""

    if value.startswith('"') and value.endswith('"'):
        return value[1:-1]

    if value.startswith("'") and value.endswith("'"):
        return value[1:-1]

    if value == "true":
        return True

    if value == "false":
        return False

    if value == "null":
        return None

    try:
        return environment.get(value)
    except RuntimeError:
        pass

    try:
        if float_mode:
            return float(value)

        return Decimal(value)
    except Exception:
        raise RuntimeError(
            f"Valore non riconosciuto: {value}"
        )

def evaluate_expression(expression, environment, float_mode=False):
    """Valuta un'espressione matematica o logica."""

    if not expression:
        return None

    source = " ".join(expression)

    try:
        tree = ast.parse(source, mode="eval")
    except SyntaxError:
        if len(expression) == 1:
            return evaluate_atom(
                expression[0],
                environment,
                float_mode
            )

        raise RuntimeError(
            f"Espressione non valida: {source}"
        )

    def evaluate(node):

        if isinstance(node, ast.Constant):

            if isinstance(node.value, bool):
                return node.value

            if isinstance(node.value, (int, float)):
                if float_mode:
                    return float(node.value)

                return Decimal(str(node.value))

            return node.value

        if isinstance(node, ast.Name):

            if node.id == "true":
                return True

            if node.id == "false":
                return False

            if node.id == "null":
                return None

            return environment.get(node.id)

        if isinstance(node, ast.BinOp):

            operation = BINARY_OPERATORS.get(type(node.op))

            if operation is None:
                raise RuntimeError(
                    "Operatore non supportato."
                )

            left = evaluate(node.left)
            right = evaluate(node.right)

            if float_mode:
                if isinstance(left, Decimal):
                    left = float(left)

                if isinstance(right, Decimal):
                    right = float(right)

            return operation(left, right)

        if isinstance(node, ast.UnaryOp):

            value = evaluate(node.operand)

            if isinstance(node.op, ast.USub):
                return -value

            if isinstance(node.op, ast.UAdd):
                return +value

            if isinstance(node.op, ast.Not):
                return not value

        if isinstance(node, ast.BoolOp):

            if isinstance(node.op, ast.And):
                for item in node.values:
                    if not evaluate(item):
                        return False

                return True

            if isinstance(node.op, ast.Or):
                for item in node.values:
                    if evaluate(item):
                        return True

                return False

        if isinstance(node, ast.Compare):

            left = evaluate(node.left)

            for operation, comparator in zip(
                node.ops,
                node.comparators
            ):

                right = evaluate(comparator)

                function = COMPARISON_OPERATORS.get(
                    type(operation)
                )

                if function is None:
                    raise RuntimeError(
                        "Confronto non supportato."
                    )

                if not function(left, right):
                    return False

                left = right

            return True

        raise RuntimeError(
            "Tipo di espressione non supportato."
        )

    return evaluate(tree.body)

class ReturnSignal(Exception):
    """Segnala che una funzione deve terminare con return."""

    def __init__(self, value):
        self.value = value


def call_function(name, arguments, environment):
    """Esegue una funzione Emerald."""

    if name not in environment.functions:
        raise RuntimeError(
            f"Funzione non dichiarata: {name}"
        )

    function = environment.functions[name]
    parameters = function["parameters"]

    if len(arguments) != len(parameters):
        raise RuntimeError(
            f"La funzione '{name}' richiede "
            f"{len(parameters)} argomenti."
        )

    local_environment = Environment(environment)

    for parameter, argument in zip(parameters, arguments):
        local_environment.define(parameter, argument)

    try:
        execute_block(
            function["body"],
            local_environment
        )

    except ReturnSignal as result:
        return result.value

    return None

def execute_declaration(instruction, environment):
    """Esegue una dichiarazione di variabile."""

    name = instruction["name"]
    variable_type = instruction["variable_type"]
    values = instruction["value"]

    float_mode = False

    # Il simbolo * iniziale attiva la modalità float.
    if values and values[0] == "*":
        float_mode = True
        values = values[1:]

    if variable_type == "str":

        value = evaluate_expression(
            values,
            environment
        )

        if not isinstance(value, str):
            raise RuntimeError(
                f"La variabile '{name}' deve contenere una stringa."
            )

    elif variable_type == "num":

        value = evaluate_expression(
            values,
            environment,
            float_mode
        )

        if isinstance(value, bool) or not isinstance(
            value, (int, float, Decimal)
        ):
            raise RuntimeError(
                f"La variabile '{name}' deve contenere un numero."
            )

    elif variable_type == "list":

        value = []

        for item in values:

            if item == ",":
                continue

            value.append(
                evaluate_atom(item, environment)
            )

        # Le liste costanti diventano tuple.
        if instruction["constant"]:
            value = tuple(value)

    elif variable_type == "dict":

        value = {}
        index = 0

        while index < len(values):

            # Recuperiamo la chiave.
            key = values[index]

            if not (
                key.startswith('"') and key.endswith('"')
                or key.startswith("'") and key.endswith("'")
            ):
                raise RuntimeError(
                    "Le chiavi dei dizionari devono essere stringhe."
                )

            key = key[1:-1]
            index += 1

            # Verifichiamo i due punti.
            if index >= len(values) or values[index] != ":":
                raise RuntimeError(
                    f"Atteso ':' dopo la chiave '{key}'."
                )

            index += 1

            if index >= len(values):
                raise RuntimeError(
                    f"Manca il valore della chiave '{key}'."
                )

            # Recuperiamo il valore.
            raw_value = values[index]

            item = evaluate_atom(
                raw_value,
                environment
            )

            value[key] = item
            index += 1

            # Saltiamo l'eventuale virgola.
            if index < len(values) and values[index] == ",":
                index += 1

        # I dizionari costanti diventano immutabili.
        if instruction["constant"]:
            value = MappingProxyType(value)

    else:
        raise RuntimeError(
            f"Tipo sconosciuto: {variable_type}"
        )

    # Salviamo la variabile nell'ambiente.
    environment.define(
        name,
        value,
        instruction["constant"]
    )

def execute_instruction(instruction, environment):

    instruction_type = instruction["type"]

    if instruction_type == "declaration":

        execute_declaration(
            instruction,
            environment
        )

        return

    if instruction_type == "print":

        values = instruction["arguments"]
        output = []

        # Se sono presenti operatori, valutiamo l'espressione.
        operators = {
            "+", "-", "*", "/", "%", "**",
            "==", "!=", ">", "<", ">=", "<="
        }

        if any(value in operators for value in values):

            result = evaluate_expression(
                values,
                environment
            )

            output.append(str(result))

        else:

            for value in values:

                result = evaluate_atom(
                    value,
                    environment
                )

                output.append(str(result))

        print(" ".join(output))
        return

    if instruction_type == "assignment":

        value = evaluate_expression(
            instruction["value"],
            environment
        )

        environment.assign(
            instruction["name"],
            value
        )

        return
    
    if instruction_type == "function":

        environment.functions[instruction["name"]] = {
            "parameters": instruction["parameters"],
            "body": instruction["body"]
        }

        return

    if instruction_type == "expression":

        values = instruction["value"]

        if not values:
            return

        name = values[0]

        arguments = []

        for value in values[1:]:

            arguments.append(
                evaluate_atom(value, environment)
            )

        call_function(
            name,
            arguments,
            environment
        )

        return

    if instruction_type == "if":

        for branch in instruction["branches"]:

            condition = evaluate_expression(
                branch["condition"],
                environment
            )

            if condition:

                execute_block(
                    branch["body"],
                    environment
                )

                return

        if instruction["else"] is not None:

            execute_block(
                instruction["else"],
                environment
            )

        return

    if instruction_type == "return":

        value = evaluate_expression(
            instruction["value"],
            environment
        )

        raise ReturnSignal(value)

    raise RuntimeError(
        f"Istruzione sconosciuta: {instruction_type}"
    )

def execute_block(instructions, environment):
    """Esegue una serie di istruzioni."""

    for instruction in instructions:

        execute_instruction(
            instruction,
            environment
        )

def run(instructions, environment=None):
    """Esegue un programma Emerald."""

    if environment is None:
        environment = Environment()

    execute_block(
        instructions,
        environment
    )

    return environment
