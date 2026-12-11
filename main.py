"""Compara 3-SAT com Clique e verifica as duas traduções de certificados."""

import csv
from pathlib import Path
import sys
from time import monotonic

from leitor_instancias import carregar_instancia
from oraculos import resolver_clique, resolver_sat
from verificadores import verificador_clique, verificador_trescnf
from reducao import reduzir, ida, volta

LIMITE_PADRAO = 100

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


def validar_instancia(arquivo, limite, reduzir, ida, volta, avaliar_atribuicao):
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
        solucao_ida = ida(n, clausulas, instancia, atribuicao)
        ida_valida = verificador_clique(instancia, solucao_ida)

    if solucao is not None:
        certificado_valido = verificador_clique(instancia, solucao)

        if certificado_valido:
            atribuicao_reconstruida = volta(n, clausulas, instancia, solucao)
            volta_valida = avaliar_atribuicao(n, clausulas, atribuicao_reconstruida) is True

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


def main():
    caminho_padrao_instancias = Path("instancias")

    arquivos = sorted(caminho_padrao_instancias.glob("*.cnf"))

    if not arquivos:
        print(f"Nenhum arquivo .cnf encontrado em '{caminho_padrao_instancias}'.", file=sys.stderr)
        return 1

    saida = csv.DictWriter(sys.stdout, fieldnames=COLUNAS, lineterminator="\n")
    saida.writeheader()
    resultados_sat = set()
    houve_falha = False

    for arquivo in arquivos:
        resultado = validar_instancia(arquivo, LIMITE_PADRAO, reduzir, ida, volta, verificador_trescnf)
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
