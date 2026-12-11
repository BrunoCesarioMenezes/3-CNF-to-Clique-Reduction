from itertools import combinations
from pathlib import Path
from time import monotonic
from unittest import TestCase
from unittest.mock import Mock, patch

from main import validar_instancia
from oraculos import resolver_clique, resolver_sat
from verificadores import verificador_clique


INSTANCIAS = Path(__file__).resolve().parents[1] / "instancias"


class TestOraculos(TestCase):
    def test_clique_exata_em_todos_os_grafos_de_quatro_vertices(self):
        pares = list(combinations(range(4), 2))
        for tamanho in range(len(pares) + 1):
            for arestas in combinations(pares, tamanho):
                for k in range(6):
                    with self.subTest(arestas=arestas, k=k):
                        instancia = (4, arestas, k)
                        esperado = any(
                            set(combinations(candidata, 2)).issubset(arestas)
                            for candidata in combinations(range(4), k)
                        )
                        solucao = resolver_clique(instancia, monotonic() + 1)
                        self.assertEqual(solucao is not None, esperado)
                        if esperado:
                            self.assertTrue(verificador_clique(instancia, solucao))

    def test_formula_vazia_retorna_certificado_vazio(self):
        self.assertEqual(resolver_sat(0, [], monotonic() + 1), {})


class TestExperimento(TestCase):
    def test_volta_recebe_certificado_do_oraculo(self):
        reduzir = Mock(return_value=(3, [(1, 0), (2, 1)], 2))
        ida = Mock(return_value=[0, 1])
        atribuicao = {1: True}
        volta = Mock(return_value=atribuicao)
        avaliar_atribuicao = Mock(return_value=True)

        linha = validar_instancia(INSTANCIAS / "caso_01.cnf", 1, reduzir, ida, volta, avaliar_atribuicao)

        self.assertEqual(linha["resultado"], "OK")
        n, clausulas, instancia, certificado = volta.call_args.args
        self.assertIs(instancia, reduzir.return_value)
        self.assertEqual(set(certificado), {1, 2})
        avaliar_atribuicao.assert_called_once_with(n, clausulas, atribuicao)

    def test_timeout_do_sat_nao_impede_as_verificacoes_de_clique(self):
        with patch("main.resolver_sat", side_effect=TimeoutError):
            linha = validar_instancia(
                INSTANCIAS / "caso_01.cnf", 1, Mock(return_value=(1, [], 1)),
                Mock(), Mock(), Mock(return_value=True),
            )

        self.assertEqual(linha["resultado"], "INCONCLUSIVO")
        self.assertEqual(linha["concordancia"], "INCONCLUSIVO")
        self.assertEqual(linha["ida"], "N/A")
        self.assertEqual(linha["certificado_clique"], "OK")
        self.assertEqual(linha["volta"], "OK")

    def test_certificado_invalido_do_oraculo_nao_chega_a_volta(self):
        volta = Mock()
        with patch("main.resolver_clique", return_value=[0, 0]):
            linha = validar_instancia(
                INSTANCIAS / "caso_01.cnf", 1, Mock(return_value=(2, [(0, 1)], 2)),
                Mock(return_value=[0, 1]), volta, Mock(),
            )

        self.assertEqual(linha["resultado"], "FALHA")
        self.assertEqual(linha["certificado_clique"], "FALHA")
        volta.assert_not_called()

    def test_divergencia_com_formula_insatisfativel_e_falha(self):
        linha = validar_instancia(
            INSTANCIAS / "caso_07.cnf", 1, Mock(return_value=(1, [], 1)),
            Mock(), Mock(), Mock(return_value=True),
        )

        self.assertEqual(linha["sat"], "UNSAT")
        self.assertEqual(linha["concordancia"], "FALHA")
        self.assertEqual(linha["resultado"], "FALHA")
