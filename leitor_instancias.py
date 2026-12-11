"""Leitura de fórmulas 3-CNF armazenadas em DIMACS."""


def carregar_instancia(arquivo):
    """Retorna (n, clausulas), com os literais representados por inteiros com sinal."""
    n = None
    clausulas = []
    clausula = []

    with open(arquivo, encoding="utf-8") as entrada:
        for numero_linha, linha in enumerate(entrada, start=1):
            linha = linha.strip()
            if not linha or linha.startswith("c"):
                continue

            campos = linha.split()
            if n is None:
                if len(campos) != 4 or campos[:2] != ["p", "cnf"]:
                    raise ValueError("Esperado o cabeçalho 'p cnf n m'.")
                n, total_clausulas = map(int, campos[2:])
                if n < 0 or total_clausulas < 0:
                    raise ValueError("O cabeçalho deve conter quantidades não negativas.")
                continue

            for literal in map(int, campos):
                if literal == 0:
                    if len(clausula) != 3 or len({abs(x) for x in clausula}) != 3:
                        raise ValueError(
                            f"Linha {numero_linha}: a cláusula deve ter três "
                            "literais sobre variáveis distintas."
                        )
                    clausulas.append(clausula)
                    clausula = []
                else:
                    if abs(literal) > n:
                        raise ValueError(f"Linha {numero_linha}: variável fora de 1 a {n}.")
                    clausula.append(literal)

    if n is None:
        raise ValueError("Cabeçalho DIMACS ausente.")
    if clausula:
        raise ValueError("A última cláusula deve terminar em 0.")
    if len(clausulas) != total_clausulas:
        raise ValueError("A contagem de cláusulas difere do cabeçalho.")

    return n, clausulas
