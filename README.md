# StateLab — Վերջավոր ավտոմատների նկարագրության լեզու

**StateLab**-ը պարզ և հասկանալի DSL (Domain-Specific Language) է դետերմինացված վերջավոր ավտոմատների (DFA) և ձևափոխող ավտոմատների (Transducers/Modifiers) նկարագրության ու գործարկման համար։

## Խնդրի սահմանում
Նախագիծը ներառում է լեզվի բառային վերլուծիչը (Lexer), շարահյուսական վերլուծիչը (Parser), սխալների ստուգումը և ինտերպրետատորը (Interpreter)։ Այն թույլ է տալիս նույն ֆայլում սահմանել մի քանի ավտոմատ՝
* **`Recognizer`** — ճանաչում է տրված տողը և վերադարձնում `True` կամ `False`։
* **`Modifier`** — ձևափոխում է մուտքային ժապավենը (տողը) ըստ անցման կանոնների։

## Քերականություն (EBNF)
```ebnf
program     ::= (automaton | run_stmt)*
automaton   ::= ("Recognizer" | "Modifier") ID "{" body "}"
body        ::= (start_stmt | accept_stmt | trans_stmt)*
start_stmt  ::= "start" ID
accept_stmt ::= "accept" ID ("," ID)*
trans_stmt  ::= "transition" ID "," CHAR "->" ID ("," CHAR)?
run_stmt    ::= "run" expr
expr        ::= STRING | ID "(" expr ")"
