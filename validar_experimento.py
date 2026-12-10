"""Compara 3-SAT com Clique e verifica as duas traduções de certificados."""

import argparse
import csv
from importlib import import_module
from math import isfinite
from pathlib import Path
import sys
from time import monotonic

from clique import verificar
from oraculos import resolver_clique, resolver_sat
from tres_cnf import carregar_instancia


COLUNAS = (
    "arquivo", "variaveis", "clausulas", "sat", "clique", "concordancia",
    "ida", "certificado_clique", "volta", "resultado",
)


def resolver_com_limite(solucionador, argumentos, limite, sim, nao):
    prazo = monotonic() + limite
    try:
        certificado = solucionador(*argumentos, prazo)
    except TimeoutError:
        return "INCONCLUSIVO", None
    if monotonic() >= prazo:
        return "INCONCLUSIVO", None
    return (nao if certificado is None else sim), certificado


def validar_instancia(arquivo, limite, reduzir, ida, volta, avaliar):
    n, clausulas = carregar_instancia(arquivo)
    sat, atribuicao = resolver_com_limite(resolver_sat, (n, clausulas), limite, "SAT", "UNSAT")
    instancia = reduzir((n, clausulas))
    clique, solucao = resolver_com_limite(resolver_clique, (instancia,), limite, "SIM", "NAO")

    inconclusivo = "INCONCLUSIVO" in (sat, clique)
    concordancia = None if inconclusivo else (sat == "SAT") == (clique == "SIM")
    ida_valida = None
    certificado_valido = None
    volta_valida = None

    if atribuicao is not None:
        ida_valida = verificar(instancia, ida(n, clausulas, instancia, atribuicao))
    if solucao is not None:
        certificado_valido = verificar(instancia, solucao)
        if certificado_valido:
            atribuicao_reconstruida = volta(n, clausulas, instancia, solucao)
            volta_valida = avaliar(n, clausulas, atribuicao_reconstruida) is True

    verificacoes = (concordancia, ida_valida, certificado_valido, volta_valida)
    if any(resultado is False for resultado in verificacoes):
        resultado = "FALHA"
    elif inconclusivo:
        resultado = "INCONCLUSIVO"
    else:
        resultado = "OK"

    return {
        "arquivo": arquivo.name,
        "variaveis": n,
        "clausulas": len(clausulas),
        "sat": sat,
        "clique": clique,
        "concordancia": "INCONCLUSIVO" if inconclusivo else registrar(concordancia),
        "ida": registrar(ida_valida),
        "certificado_clique": registrar(certificado_valido),
        "volta": registrar(volta_valida),
        "resultado": resultado,
    }


def registrar(verificacao):
    if verificacao is None:
        return "N/A"
    return "OK" if verificacao else "FALHA"


def carregar_funcoes(modulo, nomes):
    try:
        funcoes = import_module(modulo)
    except ModuleNotFoundError as erro:
        if erro.name == modulo or modulo.startswith(f"{erro.name}."):
            raise ValueError(f"Módulo '{modulo}' ausente.") from erro
        raise
    implementacoes = tuple(getattr(funcoes, nome, None) for nome in nomes)
    faltantes = [nome for nome, funcao in zip(nomes, implementacoes) if not callable(funcao)]
    if faltantes:
        raise ValueError(f"Funções ausentes em '{modulo}' ({', '.join(faltantes)}).")
    return implementacoes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instancias", type=Path, default=Path("instancias"))
    parser.add_argument("--limite", type=float, default=5, help="segundos por oráculo e fórmula")
    parser.add_argument("--reducao", default="reducao", help="módulo com reduzir, ida e volta")
    parser.add_argument("--avaliador", default="avaliador", help="módulo com avaliar")
    argumentos = parser.parse_args()

    if not isfinite(argumentos.limite) or argumentos.limite <= 0:
        parser.error("--limite deve ser um número positivo e finito")
    arquivos = sorted(argumentos.instancias.glob("*.cnf"))
    if not arquivos:
        parser.error(f"Nenhum arquivo .cnf encontrado em '{argumentos.instancias}'.")
    try:
        reduzir, ida, volta = carregar_funcoes(argumentos.reducao, ("reduzir", "ida", "volta"))
        (avaliar,) = carregar_funcoes(argumentos.avaliador, ("avaliar",))
    except ValueError as erro:
        parser.error(str(erro))

    saida = csv.DictWriter(sys.stdout, fieldnames=COLUNAS, lineterminator="\n")
    saida.writeheader()
    resultados_sat = set()
    houve_falha = False
    for arquivo in arquivos:
        resultado = validar_instancia(arquivo, argumentos.limite, reduzir, ida, volta, avaliar)
        saida.writerow(resultado)
        resultados_sat.add(resultado["sat"])
        houve_falha |= resultado["resultado"] != "OK"

    if len(arquivos) < 10 or not {"SAT", "UNSAT"}.issubset(resultados_sat):
        print("O conjunto precisa de pelo menos 10 fórmulas e de resultados SAT e UNSAT.",
              file=sys.stderr)
        houve_falha = True
    return int(houve_falha)


if __name__ == "__main__":
    raise SystemExit(main())
