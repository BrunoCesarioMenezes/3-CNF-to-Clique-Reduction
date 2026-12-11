"""Redução de 3-SAT para Clique e traduções entre certificados."""

def numero_vertice(indice_clausula, posicao_literal):
    return 3 * indice_clausula + posicao_literal


def reduzir(instancia):
    """Recebe (n, clausulas) e retorna (nv, arestas, k).

    Para m cláusulas, os dois laços externos percorrem m·(m−1)/2 pares.
    Cada par tem 3·3 combinações de literais, com uma comparação e no
    máximo uma aresta por combinação. Com operações de custo constante,
    o tempo é Θ(1 + m²) e a saída ocupa O(1 + m²) posições.

    Se L é o tamanho da entrada DIMACS em bits, então m ≤ L. Os índices
    e literais têm até O(L) bits, e cada operação inteira da construção
    custa no máximo O(L). Logo, O(L·(1 + m²)) ⊆ O(L³), um limite
    polinomial mesmo quando se considera o custo em bits.
    """
    _, clausulas = instancia
    m = len(clausulas)
    arestas = []
    for i, primeira in enumerate(clausulas):
        for j in range(i + 1, m):
            for posicao_u, literal_u in enumerate(primeira):
                for posicao_v, literal_v in enumerate(clausulas[j]):
                    if literal_u != -literal_v:
                        u = numero_vertice(i, posicao_u)
                        v = numero_vertice(j, posicao_v)
                        arestas.append((u, v))
    return 3 * m, arestas, m


def conferir_dimensoes(instancia, total_clausulas):
    nv, _, k = instancia
    if nv != 3 * total_clausulas or k != total_clausulas:
        raise ValueError("A instância deve ter três vértices por cláusula e k igual ao número de cláusulas.")


def ida(n, clausulas, instancia, atribuicao):
    """Traduz uma atribuição satisfatória em uma clique da instância reduzida.

    Uma atribuição satisfatória torna verdadeiro pelo menos um literal de
    cada cláusula. A função escolhe o primeiro e usa o mesmo número de
    vértice da redução, obtendo um vértice por cláusula. Dois literais
    escolhidos não podem ser complementares, pois são verdadeiros sob a
    mesma atribuição. Como vêm de cláusulas distintas, a redução liga
    cada par de vértices escolhidos. A clique resultante tem m vértices,
    exatamente o limiar k da instância. Se m = 0, a clique vazia atende k = 0.

    A função confere as dimensões da instância e se a atribuição cobre
    as n variáveis. O tempo médio é O(1 + n + m), com m vértices na saída.
    """
    conferir_dimensoes(instancia, len(clausulas))
    if not isinstance(atribuicao, dict) or len(atribuicao) != n or any(
        type(variavel) is not int or not 1 <= variavel <= n or type(valor) is not bool
        for variavel, valor in atribuicao.items()
    ):
        raise ValueError("A atribuição deve associar um booleano a cada variável de 1 a n.")

    solucao = []
    for indice, clausula in enumerate(clausulas):
        for posicao, literal in enumerate(clausula):
            if atribuicao[abs(literal)] == (literal > 0):
                solucao.append(numero_vertice(indice, posicao))
                break
        else:
            raise ValueError(f"A atribuição não satisfaz a cláusula {indice + 1}.")
    return solucao


def volta(n, clausulas, instancia, solucao):
    """Traduz qualquer clique válida da instância reduzida em uma atribuição.

    Uma clique válida tem pelo menos k = m vértices. Como a redução não
    inclui arestas entre vértices da mesma cláusula, a clique contém
    exatamente um vértice de cada cláusula. Aplicar divmod(vertice, 3)
    recupera o índice da cláusula e a posição do literal selecionado.

    A adjacência dos vértices impede que os literais selecionados incluam
    uma variável e sua negação. Assim, tornar todos esses literais
    verdadeiros só repete valores consistentes para uma mesma variável.
    As demais variáveis ficam com False. Cada cláusula tem um literal
    selecionado verdadeiro, logo a atribuição satisfaz a fórmula. Se m = 0,
    a atribuição inicial já satisfaz a fórmula vazia.

    A função confere as dimensões da instância e pressupõe que o chamador
    já verificou a clique. O tempo médio é O(1 + n + m), com n valores
    booleanos na saída.
    """
    conferir_dimensoes(instancia, len(clausulas))

    atribuicao = dict.fromkeys(range(1, n + 1), False)
    for vertice in solucao:
        indice, posicao = divmod(vertice, 3)
        literal = clausulas[indice][posicao]
        atribuicao[abs(literal)] = literal > 0
    return atribuicao
