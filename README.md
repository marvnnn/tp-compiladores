# Interpretador Bytecode

Trabalho prático da disciplina de **Compiladores** (PUC Minas, Ciência da Computação).

Interpretador de uma *tiny language* em bytecode, executada por uma máquina virtual de pilha.
O programa é lido da **entrada padrão** (texto UTF-8) e o resultado da execução é escrito na **saída padrão**.

```
PUSH 3
PUSH 5
ADD
STORE x
LOAD x
PRINT        →  8
```

## Integrantes

| Nome | GitHub |
|------|--------|
| Mateus Martins Parreiras | [@marvnnn](https://github.com/marvnnn) |
| *(a definir)* | — |
| *(a definir)* | — |

## Status

| Parte | Descrição | Situação |
|-------|-----------|----------|
| 1 | Leitura e pré-processamento do programa (`carregador.py`) | ✅ concluída |
| 2 | Máquina virtual (execução das instruções) | ⏳ a fazer |
| 3 | Casos extremos, testes e otimização (extra) | ⏳ a fazer |

O planejamento detalhado está em [`PLANO.md`](PLANO.md).

## Requisitos

- Python 3.10 ou superior (sem bibliotecas externas)

## Como usar

Ver como o programa é lido (lista de instruções e rótulos já resolvidos):

```bash
python3 carregador.py < exemplos/02_if.txt
```

Rodar os testes:

```bash
python3 -m unittest discover -s testes
```

## Instruções da linguagem

| Grupo | Instruções |
|-------|------------|
| Pilha e aritmética | `PUSH <val>`, `POP`, `ADD`, `SUB`, `MUL`, `DIV`, `MOD`, `NEG` |
| Variáveis | `STORE <var>`, `LOAD <var>` |
| Fluxo de controle | `JMP <addr>`, `JZ <addr>`, `JNZ <addr>`, `HALT` |
| Comparação | `EQ`, `NEQ`, `LT`, `GT`, `LE`, `GE` |
| Funções e E/S | `CALL <addr>`, `RET`, `PRINT`, `READ` |

Também são aceitos:

- **Rótulos**: `NOME:`, `NOME :` ou `LABEL NOME` (também `NOME: PUSH 3`, rótulo e instrução na mesma linha);
- **Comentários**: tudo depois de `#` é ignorado;
- **Linhas vazias**, que são ignoradas;
- comandos em maiúsculas ou minúsculas (`push 10` = `PUSH 10`).

### Destinos de salto

O argumento de `JMP`, `JZ`, `JNZ` e `CALL` pode ser um **rótulo** ou um **endereço numérico**.

Endereços numéricos seguem a regra

```
endereço = (número da linha − 1) × 4
```

contando todas as linhas do arquivo (inclusive vazias, comentários e rótulos). É a regra que reproduz o
exemplo do enunciado, em que `CALL 12` vai para `MAIN_START` (linha 4) e `CALL 52` para `ADD_INICIO` (linha 14).
Um endereço que cai em uma linha sem instrução segue para a próxima instrução abaixo dela.
O tamanho de cada instrução está na constante `TAMANHO_INSTRUCAO` em `carregador.py`.

### Erros de leitura

O carregador interrompe a leitura e informa a linha do problema quando encontra:
instrução desconhecida, argumento faltando ou sobrando, valor de `PUSH` que não é inteiro,
nome de variável inválido, rótulo inexistente ou duplicado, e endereço inválido
(negativo, não múltiplo de 4 ou fora do programa).

## Estrutura

```
.
├── carregador.py          # Parte 1: leitura do bytecode e resolução de rótulos/endereços
├── exemplos/              # programas do enunciado (.txt) e saídas esperadas (.esperado)
├── testes/
│   └── test_carregador.py # testes da Parte 1
├── PLANO.md               # divisão do trabalho em 3 partes
└── README.md
```
