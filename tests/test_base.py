from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase

from gerar_testes import SEMENTE_PADRAO, TAMANHOS, gerar_conjunto
from leitor_instancias import carregar_instancia
from verificadores import verificador_clique

RAIZ = Path(__file__).resolve().parents[1]


class TestLeitor(TestCase):
    def carregar_texto(self, texto):
        with TemporaryDirectory() as diretorio:
            arquivo = Path(diretorio) / "formula.cnf"
            arquivo.write_text(texto, encoding="utf-8")
            return carregar_instancia(arquivo)

    def test_preserva_sinais_e_aceita_clausulas_separadas_por_zero(self):
        texto = "c exemplo\np cnf 5 3\n1 -2\nc comentário\n3 0 -1 4 5 0\n-2 3 -5 0\n"
        self.assertEqual(
            self.carregar_texto(texto),
            (5, [[1, -2, 3], [-1, 4, 5], [-2, 3, -5]]),
        )

    def test_aceita_formula_vazia(self):
        self.assertEqual(self.carregar_texto("p cnf 0 0\n"), (0, []))

    def test_rejeita_entradas_invalidas(self):
        entradas = {
            "cabeçalho ausente": "1 2 3 0\n",
            "variável fora do intervalo": "p cnf 3 1\n1 2 -4 0\n",
            "variável repetida": "p cnf 3 1\n1 -1 2 0\n",
            "cláusula curta": "p cnf 3 1\n1 2 0\n",
            "cláusula longa": "p cnf 4 1\n1 2 3 4 0\n",
            "cláusula sem terminador": "p cnf 3 1\n1 2 3\n",
            "contagem incorreta": "p cnf 3 2\n1 2 3 0\n",
        }
        for descricao, texto in entradas.items():
            with self.subTest(descricao=descricao):
                with self.assertRaises(ValueError):
                    self.carregar_texto(texto)


class TestVerificador(TestCase):
    def setUp(self):
        self.instancia = (4, [(1, 0), (0, 2), (2, 1)], 2)

    def test_aceita_clique_de_tamanho_k(self):
        self.assertTrue(verificador_clique(self.instancia, [1, 0]))

    def test_aceita_clique_maior_que_k(self):
        self.assertTrue(verificador_clique(self.instancia, [2, 1, 0]))

    def test_aceita_clique_vazia_quando_k_e_zero(self):
        self.assertTrue(verificador_clique((0, [], 0), []))

    def test_rejeita_certificados_invalidos(self):
        certificados = {
            "insuficiente": [0],
            "repetido": [0, 0],
            "vértice negativo": [-1, 1],
            "vértice fora do grafo": [0, 4],
            "booleano em vez de inteiro": [True, 0],
            "sem aresta": [0, 3],
        }
        for descricao, certificado in certificados.items():
            with self.subTest(descricao=descricao):
                self.assertFalse(verificador_clique(self.instancia, certificado))


class TestConjunto(TestCase):
    def test_arquivos_validos_e_reproduziveis(self):
        arquivos = sorted((RAIZ / "instancias").glob("*.cnf"))
        self.assertGreaterEqual(len(arquivos), 10)
        self.assertEqual(len(arquivos), len(TAMANHOS))

        with TemporaryDirectory() as diretorio:
            destino = Path(diretorio)
            gerar_conjunto(destino, SEMENTE_PADRAO)

            for arquivo, (n_esperado, m_esperado) in zip(arquivos, TAMANHOS):
                with self.subTest(arquivo=arquivo.name):
                    self.assertEqual(arquivo.read_bytes(), (destino / arquivo.name).read_bytes())
                    n, clausulas = carregar_instancia(arquivo)
                    self.assertEqual((n, len(clausulas)), (n_esperado, m_esperado))
