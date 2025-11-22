<program>        ::= { <flow> }
<flow>           ::= "flow" IDENT "{" { <flow_stmt> } "}"
<flow_stmt>      ::= <intent_decl> | <state_decl> | <var_decl> | <flow_export>
<intent_decl>    ::= "intent" IDENT ":" "[" <string_list> "]"
<var_decl>       ::= "var" IDENT "=" <expr>
<state_decl>     ::= "state" IDENT "{" { <on_block> } "}"
<on_block>       ::= "on" <on_target> "{" { <statement> } "}"
<on_target>      ::= "intent" IDENT
                 |  "input"           // any user input fallback
                 |  "timeout" NUMBER  // timeout handler
                 |  "default" 
<statement>      ::= <reply_stmt> | <ask_stmt> | <set_stmt> | <call_stmt> | <if_stmt> | <goto_stmt> | <emit_stmt> | <retry_stmt>
<reply_stmt>     ::= "reply" STRING
<ask_stmt>       ::= "ask" STRING "->" "expect" <slot_spec>
<slot_spec>      ::= "slot" IDENT ("required" | "optional" ["default=" <expr>])
<set_stmt>       ::= "set" IDENT "=" <expr>
<call_stmt>      ::= "call" IDENT "(" [ <expr> { "," <expr> } ] ")" ["->" IDENT]
<if_stmt>        ::= "if" <expr> "{" { <statement> } "}" [ "else" "{" { <statement> } "}" ]
<goto_stmt>      ::= "goto" IDENT
<emit_stmt>      ::= "emit" IDENT "(" [ <expr> { "," <expr> } ] ")"
<retry_stmt>     ::= "retry" IDENT "(" NUMBER "," NUMBER ")" // actionName, attempts, backoff_secs
<expr>           ::= <literal> | <varref> | <binary_expr> | <in_expr> | <cmp_expr>
<binary_expr>    ::= <expr> ("and"|"or") <expr>
<in_expr>        ::= <expr> "in" "[" <expr_list> "]"
<cmp_expr>       ::= <expr> ("=="|"!="|">"|"<"|">="|"<=") <expr>
<varref>         ::= "$" IDENT | IDENT
<literal>        ::= NUMBER | STRING | BOOLEAN
<string_list>    ::= STRING { "," STRING }
<expr_list>      ::= <expr> { "," <expr> }
IDENT            ::= /[a-zA-Z_][a-zA-Z0-9_]*/
STRING           ::= double-quoted string with escapes
NUMBER           ::= integer or float
BOOLEAN          ::= true | false
