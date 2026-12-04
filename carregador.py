"""Parte 1 do TP: leitura e pré-processamento do bytecode.

Transforma o texto do programa em uma lista de instruções prontas para a VM:
- remove comentários (# ...) e linhas vazias;
- reconhece rótulos ("NOME:", "NOME :" e "LABEL NOME");
- valida opcodes e argumentos;
- resolve os destinos de JMP/JZ/JNZ/CALL (rótulo ou endereço numérico)
  para o índice da instrução na lista.

Endereços numéricos: no exemplo do PDF, "CALL 12" vai para MAIN_START (linha 4)
e "CALL 52" para ADD_INICIO (linha 14). Isso corresponde a
    endereço = (número da linha - 1) * TAMANHO_INSTRUCAO,   com TAMANHO_INSTRUCAO = 4,
contando todas as linhas do arquivo (vazias, comentários e rótulos inclusive).
Um endereço que cai numa linha sem instrução (vazia ou rótulo) vai para a
próxima instrução abaixo dela.

Uso para depuração:  python3 carregador.py < programa.txt
"""

import sys
from dataclasses import dataclass
from typing import Optional, Union

TAMANHO_INSTRUCAO = 4

# Opcodes sem argumento
SEM_ARGUMENTO = {
    "POP", "ADD", "SUB", "MUL", "DIV", "MOD", "NEG",
    "EQ", "NEQ", "LT", "GT", "LE", "GE",
    "HALT", "RET", "PRINT", "READ",
}
# Opcodes com argumento
COM_INTEIRO = {"PUSH"}
COM_VARIAVEL = {"STORE", "LOAD"}
COM_DESTINO = {"JMP", "JZ", "JNZ", "CALL"}

OPCODES = SEM_ARGUMENTO | COM_INTEIRO | COM_VARIAVEL | COM_DESTINO


class ErroCarga(Exception):
    """Erro encontrado ao ler o programa (antes de executar)."""

    def __init__(self, linha: int, mensagem: str):
        super().__init__(f"linha {linha}: {mensagem}")
        self.linha = linha


@dataclass
class Instrucao:
    op: str
    # PUSH: int; STORE/LOAD: nome da variável; saltos: índice da instrução destino
    arg: Optional[Union[int, str]]
    linha: int  # linha do arquivo (1-based), para mensagens de erro

    def __str__(self) -> str:
        return self.op if self.arg is None else f"{self.op} {self.arg}"


def _remover_comentario(texto: str) -> str:
    pos = texto.find("#")
    return texto if pos < 0 else texto[:pos]


def _eh_nome(texto: str) -> bool:
    """Nome válido para variável/rótulo: letras, dígitos e _, sem começar com dígito."""
    return bool(texto) and (texto[0].isalpha() or texto[0] == "_") and all(
        c.isalnum() or c == "_" for c in texto
    )


def _separar_rotulo(texto: str, linha: int):
    """Se a linha começa com 'NOME:' / 'NOME :', devolve (NOME, resto). Senão (None, texto)."""
    pos = texto.find(":")
    if pos < 0:
        return None, texto
    nome = texto[:pos].strip()
    if not _eh_nome(nome):
        raise ErroCarga(linha, f"rótulo inválido: {texto[:pos + 1].strip()!r}")
    return nome, texto[pos + 1:].strip()


def _ler_inteiro(texto: str, linha: int) -> int:
    try:
        return int(texto)
    except ValueError:
        raise ErroCarga(linha, f"valor inteiro inválido: {texto!r}") from None


def carregar(texto: str):
    """Lê o programa e devolve (instrucoes, rotulos).

    instrucoes: list[Instrucao] com os destinos de salto já resolvidos para índices.
    rotulos: dict nome -> índice da instrução para onde o rótulo aponta
             (len(instrucoes) se o rótulo estiver no fim do programa).
    """
    if texto.startswith("﻿"):  # BOM do UTF-8
        texto = texto[1:]

    instrucoes: list[Instrucao] = []
    rotulos: dict[str, int] = {}
    # indice_da_linha[i] = índice da primeira instrução na linha i (0-based) ou depois dela
    indice_da_linha: list[int] = []
    # saltos a resolver depois que todos os rótulos forem conhecidos: (instrução, texto do destino)
    pendentes: list[tuple[Instrucao, str]] = []

    for i, bruta in enumerate(texto.splitlines()):
        num = i + 1
        indice_da_linha.append(len(instrucoes))
        conteudo = _remover_comentario(bruta).strip()

        # Rótulos: "NOME:" / "NOME :" (podem vir seguidos de uma instrução na mesma linha)
        nome, conteudo = _separar_rotulo(conteudo, num)
        if nome is not None:
            if nome in rotulos:
                raise ErroCarga(num, f"rótulo duplicado: {nome}")
            rotulos[nome] = len(instrucoes)

        if not conteudo:
            continue  # linha vazia / só comentário / só rótulo

        partes = conteudo.split()
        op = partes[0].upper()
        args = partes[1:]

        # Rótulo na forma "LABEL NOME"
        if op == "LABEL":
            if len(args) != 1 or not _eh_nome(args[0]):
                raise ErroCarga(num, "LABEL espera um nome")
            if args[0] in rotulos:
                raise ErroCarga(num, f"rótulo duplicado: {args[0]}")
            rotulos[args[0]] = len(instrucoes)
            continue

        if op not in OPCODES:
            raise ErroCarga(num, f"instrução desconhecida: {partes[0]}")

        if op in SEM_ARGUMENTO:
            if args:
                raise ErroCarga(num, f"{op} não recebe argumento")
            instrucoes.append(Instrucao(op, None, num))
            continue

        if len(args) != 1:
            raise ErroCarga(num, f"{op} espera exatamente 1 argumento")
        arg = args[0]

        if op in COM_INTEIRO:
            instrucoes.append(Instrucao(op, _ler_inteiro(arg, num), num))
        elif op in COM_VARIAVEL:
            if not _eh_nome(arg):
                raise ErroCarga(num, f"nome de variável inválido: {arg!r}")
            instrucoes.append(Instrucao(op, arg, num))
        else:  # COM_DESTINO
            ins = Instrucao(op, None, num)
            instrucoes.append(ins)
            pendentes.append((ins, arg))

    total = len(instrucoes)
    for ins, destino in pendentes:
        ins.arg = _resolver_destino(destino, ins.linha, rotulos, indice_da_linha, total)

    return instrucoes, rotulos


def _resolver_destino(destino, linha, rotulos, indice_da_linha, total) -> int:
    """Converte o argumento de um salto (rótulo ou endereço) em índice de instrução."""
    if destino in rotulos:
        return rotulos[destino]
    if _eh_nome(destino):
        raise ErroCarga(linha, f"rótulo não definido: {destino}")

    endereco = _ler_inteiro(destino, linha)
    if endereco < 0 or endereco % TAMANHO_INSTRUCAO != 0:
        raise ErroCarga(linha, f"endereço inválido: {endereco} "
                               f"(deve ser múltiplo de {TAMANHO_INSTRUCAO} e >= 0)")
    linha_destino = endereco // TAMANHO_INSTRUCAO  # 0-based
    if linha_destino < len(indice_da_linha):
        return indice_da_linha[linha_destino]
    if linha_destino == len(indice_da_linha):
        return total  # logo após a última linha: fim do programa
    raise ErroCarga(linha, f"endereço fora do programa: {endereco}")


def ler_entrada_padrao() -> str:
    return sys.stdin.buffer.read().decode("utf-8")


if __name__ == "__main__":
    try:
        prog, tabela = carregar(ler_entrada_padrao())
    except ErroCarga as e:
        print(f"Erro de carga: {e}", file=sys.stderr)
        sys.exit(1)
    for idx, ins in enumerate(prog):
        print(f"{idx:4}  (linha {ins.linha:3})  {ins}")
    print("rótulos:", tabela)
