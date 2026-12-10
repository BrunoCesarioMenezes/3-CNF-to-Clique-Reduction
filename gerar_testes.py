"""Gera o conjunto de fórmulas 3-CNF para o experimento do TP1."""

import argparse
from itertools import combinations, product
from pathlib import Path
from random import Random

SEMENTE_PADRAO = 20261210

# Os primeiros seis casos têm menos cláusulas. Os demais são mais densos.
TAMANHOS = [
    (4, 4),
    (4, 6),
    (5, 5),
    (5, 7),
    (6, 6),
    (6, 7),
    (4, 20),
    (4, 24),
    (4, 28),
    (5, 28),
    (5, 32),
    (5, 36),
]


def gerar_formula(aleatorio, n, m):
    clausulas_possiveis = [
        tuple(variavel * sinal for variavel, sinal in zip(variaveis, sinais))
        for variaveis in combinations(range(1, n + 1), 3)
        for sinais in product((-1, 1), repeat=3)
    ]
    return aleatorio.sample(clausulas_possiveis, m)


def gerar_conjunto(diretorio, semente):
    aleatorio = Random(semente)
    diretorio.mkdir(parents=True, exist_ok=True)

    for numero, (n, m) in enumerate(TAMANHOS, start=1):
        clausulas = gerar_formula(aleatorio, n, m)
        arquivo = diretorio / f"caso_{numero:02d}.cnf"
        with arquivo.open("w", encoding="utf-8", newline="\n") as saida:
            saida.write(f"c Caso {numero:02d}, semente {semente}\n")
            saida.write(f"p cnf {n} {m}\n")
            for clausula in clausulas:
                literais = " ".join(map(str, clausula))
                saida.write(f"{literais} 0\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--saida", type=Path, default=Path("instancias"))
    parser.add_argument("--semente", type=int, default=SEMENTE_PADRAO)
    argumentos = parser.parse_args()
    gerar_conjunto(argumentos.saida, argumentos.semente)
