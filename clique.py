"""Verificação de certificados do problema Clique."""

from itertools import combinations


def verificar(instancia, solucao):
    """Verifica se a lista de vértices forma uma clique de tamanho pelo menos k."""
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
