"""Avaliação independente de atribuições para fórmulas em 3-CNF."""


def avaliar(n, clausulas, atribuicao):
    """Retorna se a atribuição booleana completa satisfaz a fórmula."""
    if not isinstance(atribuicao, dict) or len(atribuicao) != n:
        return False
    if any(
        type(variavel) is not int or not 1 <= variavel <= n or type(valor) is not bool
        for variavel, valor in atribuicao.items()
    ):
        return False

    literais_verdadeiros = {
        variavel if valor else -variavel for variavel, valor in atribuicao.items()
    }
    return all(
        any(literal in literais_verdadeiros for literal in clausula)
        for clausula in clausulas
    )
