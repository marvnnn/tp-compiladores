# TP Compiladores – Interpretador Bytecode (plano em 3 partes)

Entrega: 09/12/2026 · Valor: 15 pts (5 código + 10 entrevista) + 2 pts extra (otimização)
Linguagem sugerida: Python (C, C++ ou Java também valem).
Entrada: programa bytecode em texto UTF-8 pela **entrada padrão**. Saída: resultado da execução na **saída padrão**.

---

## Parte 1 – Leitura e pré-processamento (loader / parser)

Objetivo: transformar o texto da stdin numa lista de instruções e numa tabela de rótulos.

- [ ] Ler toda a stdin como UTF-8.
- [ ] Para cada linha: remover comentários (`# ...`), espaços extras e o `\r` do Windows.
- [ ] Linhas vazias: ignorar na execução (mas ver "endereços" abaixo).
- [ ] Reconhecer rótulos: `NOME:` e também `NOME :` (com espaço, como nos exemplos). Também aceitar `LABEL NOME`.
- [ ] Separar opcode e argumento (`PUSH 10`, `STORE x`, `JZ ELSE_BLOCK`, `CALL 12`). Aceitar opcode em minúsculas.
- [ ] Montar a tabela `rótulo -> endereço`.
- [ ] Resolver os argumentos de salto (`JMP`, `JZ`, `JNZ`, `CALL`): podem ser **rótulo** ou **número**.
- [ ] **Endereços numéricos**: no exemplo da função `add`, `CALL 12` vai para `MAIN_START` (linha 4) e `CALL 52`
      para `ADD_INICIO` (linha 14). Isso bate com **endereço = (nº da linha − 1) × 4**, contando linhas vazias e rótulos.
      Implementar essa conversão e confirmar com os exemplos do Canvas.
- [ ] Erros claros: opcode desconhecido, argumento faltando, rótulo inexistente, rótulo duplicado.

Entregável: função `carregar(texto) -> (instrucoes, rotulos)` testada com os 5 exemplos do PDF.

## Parte 2 – Máquina virtual (execução)

Objetivo: executar as instruções com pilha, memória e apontador de instrução (PC).

- [ ] Estado: `pilha` (lista de inteiros), `memoria` (dict variável → valor), `pc`.
- [ ] Laço: busca instrução em `pc`, avança `pc`, executa; para em `HALT` ou ao passar do fim do programa.
- [ ] Pilha/aritmética: `PUSH`, `POP`, `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `NEG`
      (ordem dos operandos: `PUSH 5, PUSH 3, SUB` = 2 → topo é o operando da direita).
- [ ] Comparação: `EQ`, `NEQ`, `LT`, `GT`, `LE`, `GE` → empilha 1 ou 0.
- [ ] Variáveis: `STORE x` desempilha e grava; `LOAD x` empilha o valor.
- [ ] Fluxo: `JMP`, `JZ` e `JNZ` (desempilham a condição), `HALT` (pilha fica como está).
- [ ] Funções: `CALL` empilha o endereço de retorno e salta; `RET` desempilha o endereço e volta.
      Mesma pilha de dados (no exemplo `add`, o `POP` antes do `RET` tira o resultado do `PRINT`).
- [ ] E/S: `PRINT` imprime o topo **sem desempilhar** (tabela: `PUSH 42, PRINT` → `[42]`);
      `READ` lê um inteiro da stdin e empilha.
- [ ] Ignorar `LABEL` e instruções vazias.

Atenção – a stdin é usada tanto pelo programa quanto pelo `READ`: definir como separar (ex.: programa até uma
linha marcadora, ou ler o programa de arquivo opcional). Confirmar com o professor/exemplos do Canvas.

Entregável: `python3 interpretador.py < exemplo.txt` produz as saídas do PDF (20, 1, 7, 5..1, 10).

## Parte 3 – Casos extremos, testes e otimização (extra)

Objetivo: preparar para os testes não divulgados da entrevista e ganhar os 2 pts extras.

Casos extremos (decidir comportamento e mensagem de erro, sem travar):
- [ ] Pilha vazia em `POP`, `ADD`, `STORE`, `PRINT`, `JZ`, `RET`...
- [ ] Divisão e `MOD` por zero.
- [ ] Divisão/resto com negativos: Python usa piso (`-7 // 2 = -4`); C/Java truncam (`-3`). Escolher e saber explicar.
- [ ] `LOAD` de variável não definida.
- [ ] Salto para endereço/rótulo inválido; `RET` com pilha vazia (fim do programa?).
- [ ] Laço infinito (limite de passos opcional), recursão profunda, estouro da pilha (limite de tamanho).
- [ ] `READ` com entrada inválida ou fim da entrada.
- [ ] Programa vazio, só comentários, sem `HALT`.

Testes:
- [ ] Pasta `testes/` com os 5 exemplos do PDF + os exemplos do Canvas + casos extremos, cada um com a saída esperada.
- [ ] Script que roda todos e compara as saídas.

Extra – otimização (peephole), mostrar 5 exemplos antes/depois:
- [ ] Constant folding: `PUSH 3, PUSH 5, ADD` → `PUSH 8`.
- [ ] Remover `PUSH x, POP`.
- [ ] `PUSH 5, NEG` → `PUSH -5`; `NEG, NEG` → nada.
- [ ] `JMP` para a instrução seguinte → remover.
- [ ] Código inalcançável após `JMP`/`HALT` até o próximo rótulo → remover.
- [ ] Ao remover instruções, **recalcular os endereços numéricos** dos saltos.

Entregável: suíte de testes passando + `otimizador` com 5 exemplos documentados.

---

## Lembretes
- Trabalho individual; a entrevista vale 10 pts — entender cada linha do código.
- Submeter no Canvas até 09/12/2026.
