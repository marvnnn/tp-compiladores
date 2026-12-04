import os
import sys
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from carregador import ErroCarga, carregar  # noqa: E402

EXEMPLOS = os.path.join(RAIZ, "exemplos")


def ler_exemplo(nome):
    with open(os.path.join(EXEMPLOS, nome), encoding="utf-8") as f:
        return f.read()


def ops(instrucoes):
    return [str(i) for i in instrucoes]


class TestExemplosDoPDF(unittest.TestCase):
    def test_todos_carregam(self):
        for nome in sorted(os.listdir(EXEMPLOS)):
            if nome.endswith(".txt"):
                with self.subTest(nome=nome):
                    carregar(ler_exemplo(nome))

    def test_if_com_rotulos(self):
        prog, rot = carregar(ler_exemplo("02_if.txt"))
        self.assertEqual(len(prog), 11)
        self.assertEqual(rot, {"ELSE_BLOCK": 9, "END_IF": 11})
        self.assertEqual(str(prog[5]), "JZ 9")   # JZ ELSE_BLOCK
        self.assertEqual(str(prog[8]), "JMP 11")  # JMP END_IF -> fim do programa

    def test_call_com_endereco_numerico(self):
        prog, rot = carregar(ler_exemplo("03_call_numerico.txt"))
        # CALL 12 -> MAIN_START (PUSH 3), CALL 52 -> ADD_INICIO (LOAD a)
        self.assertEqual(rot, {"MAIN_START": 2, "ADD_INICIO": 10})
        self.assertEqual(str(prog[0]), "CALL 2")
        self.assertEqual(str(prog[6]), "CALL 10")
        self.assertEqual(str(prog[2]), "PUSH 3")
        self.assertEqual(str(prog[10]), "LOAD a")

    def test_while(self):
        prog, rot = carregar(ler_exemplo("04_while.txt"))
        self.assertEqual(rot, {"LOOP_START": 2, "LOOP_END": 13})
        self.assertEqual(str(prog[-1]), "JMP 2")

    def test_call_com_rotulo(self):
        prog, rot = carregar(ler_exemplo("05_funcao_retorno.txt"))
        self.assertEqual(str(prog[4]), "CALL 8")
        self.assertEqual(str(prog[7]), f"JMP {len(prog)}")


class TestFormato(unittest.TestCase):
    def test_comentarios_espacos_e_crlf(self):
        prog, _ = carregar("  push   10  # comentario\r\n\r\n# so comentario\r\n\tPRINT\r\n")
        self.assertEqual(ops(prog), ["PUSH 10", "PRINT"])

    def test_bom_utf8(self):
        prog, _ = carregar("\ufeffPUSH 1\nPRINT")
        self.assertEqual(ops(prog), ["PUSH 1", "PRINT"])

    def test_formas_de_rotulo(self):
        prog, rot = carregar("A:\nPUSH 1\nB :\nLABEL C\nPUSH 2\nD: PUSH 3\n")
        self.assertEqual(rot, {"A": 0, "B": 1, "C": 1, "D": 2})
        self.assertEqual(ops(prog), ["PUSH 1", "PUSH 2", "PUSH 3"])

    def test_salto_para_frente_e_para_tras(self):
        prog, _ = carregar("JMP FIM\nINI:\nHALT\nFIM:\nJMP INI\n")
        self.assertEqual(ops(prog), ["JMP 2", "HALT", "JMP 1"])

    def test_push_negativo(self):
        prog, _ = carregar("PUSH -7\nPUSH +3")
        self.assertEqual([i.arg for i in prog], [-7, 3])

    def test_programa_vazio(self):
        self.assertEqual(carregar(""), ([], {}))
        self.assertEqual(carregar("\n  \n# nada\n"), ([], {}))

    def test_endereco_numerico_em_linha_vazia_vai_para_proxima(self):
        # linha 3 (endereço 8) é vazia -> vai para PUSH 2 (índice 1)
        prog, _ = carregar("JMP 8\nPUSH 1\n\nPUSH 2\n")
        self.assertEqual(prog[0].arg, 2)

    def test_endereco_logo_apos_o_fim(self):
        prog, _ = carregar("JMP 8\nHALT\n")
        self.assertEqual(prog[0].arg, 2)

    def test_numero_da_linha_guardado(self):
        prog, _ = carregar("\n\nPUSH 1\n")
        self.assertEqual(prog[0].linha, 3)


class TestErros(unittest.TestCase):
    def assertErro(self, texto, linha):
        with self.assertRaises(ErroCarga) as ctx:
            carregar(texto)
        self.assertEqual(ctx.exception.linha, linha)

    def test_opcode_desconhecido(self):
        self.assertErro("PUSH 1\nFOO\n", 2)

    def test_argumento_faltando_ou_sobrando(self):
        self.assertErro("PUSH\n", 1)
        self.assertErro("PUSH 1 2\n", 1)
        self.assertErro("ADD 3\n", 1)
        self.assertErro("STORE\n", 1)

    def test_push_nao_inteiro(self):
        self.assertErro("PUSH abc\n", 1)
        self.assertErro("PUSH 1.5\n", 1)

    def test_variavel_invalida(self):
        self.assertErro("STORE 1x\n", 1)

    def test_rotulo_inexistente(self):
        self.assertErro("PUSH 1\nJMP NADA\n", 2)

    def test_rotulo_duplicado(self):
        self.assertErro("A:\nA:\n", 2)
        self.assertErro("A:\nLABEL A\n", 2)

    def test_endereco_invalido(self):
        self.assertErro("JMP 3\n", 1)     # não é múltiplo de 4
        self.assertErro("JMP -4\n", 1)    # negativo
        self.assertErro("JMP 400\n", 1)   # fora do programa


if __name__ == "__main__":
    unittest.main()
