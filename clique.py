"""Verificação de certificados do problema Clique."""

from itertools import combinations


def verificar(instancia, solucao):
    """Verifica se a lista de vértices forma uma clique de tamanho pelo menos k.

    Para s vértices no certificado e e arestas no grafo, validar a faixa
    dos vértices e a ausência de repetições custa O(s) em média. Normalizar
    as arestas custa O(e) em média, ordenar os vértices custa O(s log s)
    e verificar a adjacência exige no máximo s·(s−1)/2 consultas às arestas.
    Com consultas em tempo médio constante, o custo total é O(1 + e + s²).

    Mesmo no pior caso de colisões, cada operação em um conjunto pode
    percorrer no máximo todas as suas entradas. Isso dá um limite de
    O(1 + s² + e² + s²·e) operações sobre inteiros, polinomial no tamanho
    do grafo e do certificado. O custo em bits permanece polinomial,
    pois os inteiros comparados têm comprimento limitado pela entrada.
    """
    nv, arestas, k = instancia
    if not isinstance(solucao, list) or len(solucao) < k:
        return False

    vertices = set()
    for vertice in solucao:
        if type(vertice) is not int or not 0 <= vertice < nv or vertice in vertices:
            return False
        vertices.add(vertice)

    arestas_normalizadas = {(min(u, v), max(u, v)) for u, v in arestas}
    return all(par in arestas_normalizadas for par in combinations(sorted(vertices), 2))
