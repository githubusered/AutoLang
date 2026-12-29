import re
import sys

# --- 1. LEXER (Բառային վերլուծություն) ---
TOKEN_SPEC = [
    ('COMMENT', r'//.*'),
    ('STRING',  r'"[^"]*"'),
    ('CHAR',    r"'[^']'"),
    ('ARROW',   r'->'),
    ('LBRACE',  r'\{'),
    ('RBRACE',  r'\}'),
    ('LPAREN',  r'\('), ('RPAREN',  r'\)'),
    ('COMMA',   r','),
    ('ID',      r'[A-Za-z_][A-Za-z0-9_]*'),
    ('SKIP',    r'[ \t\r\n]+'),
    ('MISMATCH', r'.'),
]
TOKEN_REGEX = '|'.join(f'(?P<{name}>{pattern})' for name, pattern in TOKEN_SPEC)
KEYWORDS = {'Recognizer', 'Modifier', 'start', 'accept', 'transition', 'run'}

def tokenize(code):
    tokens = []
    for mo in re.finditer(TOKEN_REGEX, code):
        kind = mo.lastgroup
        value = mo.group()
        if kind in ('SKIP', 'COMMENT'):
            continue
        elif kind == 'ID' and value in KEYWORDS:
            kind = value.upper()
        elif kind == 'STRING':
            value = value[1:-1]
        elif kind == 'CHAR':
            value = value[1:-1]
        elif kind == 'MISMATCH':
            raise SyntaxError(f"Անհայտ նշան: {value!r}")
        tokens.append((kind, value))
    return tokens


# --- 2. AST & PARSER (Շարահյուսական վերլուծություն) ---
class Automaton:
    def __init__(self, name, kind):
        self.name = name
        self.kind = kind  # 'RECOGNIZER' կամ 'MODIFIER'
        self.start = None
        self.accept = set()
        self.transitions = {}  # (state, char) -> next_state կամ (next_state, out_char)

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def peek(self):
        return self.tokens[self.pos] if self.pos < len(self.tokens) else (None, None)

    def consume(self, expected_kind=None):
        tok = self.peek()
        if expected_kind and tok[0] != expected_kind:
            raise SyntaxError(f"Սպասվում էր {expected_kind}, բայց ստացվեց {tok}")
        self.pos += 1
        return tok

    def parse(self):
        automatons = {}
        commands = []
        while self.pos < len(self.tokens):
            kind, _ = self.peek()
            if kind in ('RECOGNIZER', 'MODIFIER'):
                auto = self.parse_automaton()
                automatons[auto.name] = auto
            elif kind == 'RUN':
                commands.append(self.parse_run())
            else:
                raise SyntaxError(f"Անսպասելի թոքեն: {self.peek()}")
        return automatons, commands

    def parse_automaton(self):
        kind, _ = self.consume()
        _, name = self.consume('ID')
        self.consume('LBRACE')
        auto = Automaton(name, kind)

        while self.peek()[0] != 'RBRACE':
            tok_kind, _ = self.consume()
            if tok_kind == 'START':
                _, auto.start = self.consume('ID')
            elif tok_kind == 'ACCEPT':
                if kind == 'MODIFIER':
                    raise SyntaxError("Modifier ավտոմատը չի կարող ունենալ 'accept'")
                while True:
                    _, state = self.consume('ID')
                    auto.accept.add(state)
                    if self.peek()[0] == 'COMMA':
                        self.consume('COMMA')
                    else:
                        break
            elif tok_kind == 'TRANSITION':
                _, s_from = self.consume('ID')
                self.consume('COMMA')
                _, ch_in = self.consume('CHAR')
                self.consume('ARROW')
                _, s_to = self.consume('ID')
                if kind == 'MODIFIER':
                    self.consume('COMMA')
                    _, ch_out = self.consume('CHAR')
                    auto.transitions[(s_from, ch_in)] = (s_to, ch_out)
                else:
                    auto.transitions[(s_from, ch_in)] = s_to
            else:
                raise SyntaxError(f"Անհայտ հրաման ավտոմատի ներսում: {tok_kind}")

        self.consume('RBRACE')
        if not auto.start:
            raise ValueError(f"'{name}' ավտոմատը չունի start վիճակ")
        return auto

    def parse_expr(self):
        tok_kind, tok_val = self.consume()
        if tok_kind == 'STRING':
            return ('STRING', tok_val)
        elif tok_kind == 'ID':
            self.consume('LPAREN')
            arg = self.parse_expr()
            self.consume('RPAREN')
            return ('CALL', tok_val, arg)
        else:
            raise SyntaxError(f"Սպասվում էր տող կամ ավտոմատի կանչ, ստացվեց {tok_kind}")

    def parse_run(self):
        self.consume('RUN')
        return self.parse_expr()


# --- 3. INTERPRETER (Ինտերպրետացիա) ---
def eval_expr(expr, automatons):
    if expr[0] == 'STRING':
        return expr[1]
    elif expr[0] == 'CALL':
        name, arg_expr = expr[1], expr[2]
        if name not in automatons:
            raise NameError(f"Անհայտ ավտոմատ: '{name}'")
        auto = automatons[name]
        input_str = eval_expr(arg_expr, automatons)

        state = auto.start
        if auto.kind == 'RECOGNIZER':
            for ch in input_str:
                if (state, ch) not in auto.transitions:
                    return False
                state = auto.transitions[(state, ch)]
            return state in auto.accept
        else:  # MODIFIER
            output = []
            for ch in input_str:
                if (state, ch) not in auto.transitions:
                    output.append(ch)
                else:
                    state, out_ch = auto.transitions[(state, ch)]
                    output.append(out_ch)
            return ''.join(output)

def main():
    if len(sys.argv) < 2:
        print("Օգտագործում: python main.py <ֆայլ.sl>")
        return
    with open(sys.argv[1], 'r', encoding='utf-8') as f:
        code = f.read()

    tokens = tokenize(code)
    automatons, commands = Parser(tokens).parse()

    for cmd in commands:
        result = eval_expr(cmd, automatons)
        print(f"Արդյունք: {result}")

if __name__ == "__main__":
    main()
