from unittest import TestCase

from avaliador import avaliar
from clique import verificar
from reducao import ida, reduzir, volta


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
        self.assertTrue(verificar(self.instancia, solucao_ida))

        outra_clique = [5, 1]
        self.assertTrue(verificar(self.instancia, outra_clique))
        reconstruida = volta(self.n, self.clausulas, self.instancia, outra_clique)
        self.assertEqual(reconstruida, {1: False, 2: False, 3: False, 4: True})
        self.assertTrue(avaliar(self.n, self.clausulas, reconstruida))

    def test_formula_sem_clausulas(self):
        instancia = reduzir((2, []))
        self.assertEqual(instancia, (0, [], 0))
        self.assertEqual(ida(2, [], instancia, {1: False, 2: True}), [])
        atribuicao = volta(2, [], instancia, [])
        self.assertEqual(atribuicao, {1: False, 2: False})
        self.assertTrue(avaliar(2, [], atribuicao))

    def test_avaliador_rejeita_atribuicoes_falsas_e_incompletas(self):
        self.assertFalse(avaliar(4, self.clausulas, {1: False, 2: True, 3: False, 4: True}))
        self.assertFalse(avaliar(4, self.clausulas, {1: True, 2: True}))
        self.assertFalse(avaliar(4, self.clausulas, {1: 1, 2: True, 3: False, 4: False}))
        self.assertFalse(avaliar(4, self.clausulas, {True: True, 2: True, 3: False, 4: False}))
