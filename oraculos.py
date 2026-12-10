"""Solucionadores exatos usados apenas no experimento."""

from itertools import product
from time import monotonic


def verificar_prazo(prazo):
    if monotonic() >= prazo:
        raise TimeoutError


def resolver_sat(n, clausulas, prazo):
    """Retorna um dicionário de variáveis para booleanos ou None se UNSAT."""
    for valores in product((False, True), repeat=n):
        verificar_prazo(prazo)
        for clausula in clausulas:
            verificar_prazo(prazo)
            if not any(valores[abs(literal) - 1] == (literal > 0) for literal in clausula):
                break
        else:
            return dict(enumerate(valores, start=1))
    return None


def tem_cores_suficientes(candidatos, vizinhos, minimo, prazo):
    """Uma clique usa no máximo um vértice de cada classe de cor."""
    restantes = candidatos.copy()
    for _ in range(minimo):
        if not restantes:
            return False
        mesma_cor = restantes.copy()
        while mesma_cor:
            verificar_prazo(prazo)
            vertice = min(mesma_cor)
            restantes.remove(vertice)
            mesma_cor.remove(vertice)
            mesma_cor.difference_update(vizinhos[vertice])
    return True


def resolver_clique(instancia, prazo):
    """Retorna um certificado de Clique ou None se a busca provar a ausência."""
    verificar_prazo(prazo)
    nv, arestas, k = instancia
    if k == 0:
        return []
    if k > nv:
        return None

    vizinhos = [set() for _ in range(nv)]
    for u, v in arestas:
        verificar_prazo(prazo)
        vizinhos[u].add(v)
        vizinhos[v].add(u)

    pilha = [([], set(range(nv)))]
    while pilha:
        verificar_prazo(prazo)
        clique, candidatos = pilha.pop()
        faltam = k - len(clique)
        if faltam == 0:
            return clique
        if len(candidatos) < faltam or not tem_cores_suficientes(
            candidatos, vizinhos, faltam, prazo
        ):
            continue

        vertice = max(candidatos)
        candidatos.remove(vertice)
        pilha.append((clique, candidatos))
        pilha.append((clique + [vertice], candidatos & vizinhos[vertice]))
    return None
