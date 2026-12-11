from unittest import TestCase

from reducao import ida, reduzir, volta
from verificadores import verificador_clique, verificador_trescnf


class TestReducao(TestCase):
    def setUp(self):
        self.n = 4
        self.clausulas = [[1, -2, 3], [-1, 2, 4]]
        self.instancia = reduzir((self.n, self.clausulas))

    def test_arestas_entre_clausulas_sem_pares_complementares(self):
        self.assertEqual(
            self.instancia,
            (6, [(0, 4), (0, 5), (1, 3), (1, 5), (2, 3), (2, 4), (2, 5)], 2),
        )

    def test_ida_e_volta_com_certificados_distintos(self):
        atribuicao = {1: True, 2: True, 3: False, 4: False}
        solucao_ida = ida(self.n, self.clausulas, self.instancia, atribuicao)
        self.assertEqual(solucao_ida, [0, 4])
        self.assertTrue(verificador_clique(self.instancia, solucao_ida))

        outra_clique = [5, 1]
        self.assertTrue(verificador_clique(self.instancia, outra_clique))
        reconstruida = volta(self.n, self.clausulas, self.instancia, outra_clique)
        self.assertEqual(reconstruida, {1: False, 2: False, 3: False, 4: True})
        self.assertTrue(verificador_trescnf(self.n, self.clausulas, reconstruida))

    def test_formula_sem_clausulas(self):
        instancia = reduzir((2, []))
        self.assertEqual(instancia, (0, [], 0))
        self.assertEqual(ida(2, [], instancia, {1: False, 2: True}), [])
        atribuicao = volta(2, [], instancia, [])
        self.assertEqual(atribuicao, {1: False, 2: False})
        self.assertTrue(verificador_trescnf(2, [], atribuicao))

    def test_ida_rejeita_atribuicao_sem_variavel_declarada(self):
        atribuicao = {1: True, 2: True, 3: False, 4: False}
        with self.assertRaisesRegex(ValueError, "cada variável"):
            ida(5, self.clausulas, self.instancia, atribuicao)

    def test_ida_rejeita_instancia_com_numero_incorreto_de_vertices(self):
        atribuicao = {1: True, 2: True, 3: False, 4: False}
        instancia_incompativel = (7, self.instancia[1], 2)
        with self.assertRaisesRegex(ValueError, "três vértices por cláusula"):
            ida(self.n, self.clausulas, instancia_incompativel, atribuicao)

    def test_volta_rejeita_instancia_com_limiar_incorreto(self):
        instancia_incompativel = (6, self.instancia[1], 1)
        with self.assertRaisesRegex(ValueError, "k igual ao número de cláusulas"):
            volta(self.n, self.clausulas, instancia_incompativel, [0, 4])

    def test_avaliador_rejeita_atribuicoes_falsas_e_incompletas(self):
        self.assertFalse(verificador_trescnf(4, self.clausulas, {1: False, 2: True, 3: False, 4: True}))
        self.assertFalse(verificador_trescnf(4, self.clausulas, {1: True, 2: True}))
        self.assertFalse(verificador_trescnf(4, self.clausulas, {1: 1, 2: True, 3: False, 4: False}))
        self.assertFalse(verificador_trescnf(4, self.clausulas, {True: True, 2: True, 3: False, 4: False}))
