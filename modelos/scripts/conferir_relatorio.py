"""Confere o relatório de uma rodada contra o formato que a rotina pede.

Uso: conferir_relatorio.py <rotina.md> <relatorio.txt> [--branch agente/x]
Pega os campos do último bloco de código da rotina (linhas `CAMPO: <...>`) e exige
cada um preenchido no relatório. Com --branch, também compara o campo REMOTO com
o hash que o GitHub tem de verdade.
"""

import argparse
import re
import subprocess
import sys

LINHA_CAMPO = re.compile(r"^([A-Z][A-Z_]+):(.*)$")


def campos_da_rotina(texto: str) -> list[str]:
    blocos = re.findall(r"```\n(.*?)```", texto, flags=re.DOTALL)
    for bloco in reversed(blocos):
        campos = [m.group(1) for l in bloco.splitlines() if (m := LINHA_CAMPO.match(l))]
        if campos:
            return campos
    raise ValueError("a rotina não tem bloco com campos de relatório")


def valores_do_relatorio(texto: str) -> dict[str, str]:
    valores = {}
    for linha in texto.splitlines():
        achado = LINHA_CAMPO.match(linha.strip())
        if achado:
            valores[achado.group(1)] = achado.group(2).strip()
    return valores


def campos_com_problema(campos: list[str], valores: dict[str, str]) -> list[str]:
    problemas = []
    for campo in campos:
        valor = valores.get(campo)
        if valor is None:
            problemas.append(f"{campo}: faltando")
        elif not valor or valor.startswith("<"):
            problemas.append(f"{campo}: vazio ou sem preencher")
    return problemas


def hash_no_github(branch: str) -> str | None:
    saida = subprocess.run(
        ["git", "ls-remote", "origin", branch],
        check=False,
        capture_output=True,
        text=True,
    )
    partes = saida.stdout.split()
    return partes[0] if partes else None


def main() -> int:
    analisador = argparse.ArgumentParser()
    analisador.add_argument("rotina")
    analisador.add_argument("relatorio")
    analisador.add_argument("--branch")
    argumentos = analisador.parse_args()
    with open(argumentos.rotina, encoding="utf-8") as arquivo:
        campos = campos_da_rotina(arquivo.read())
    with open(argumentos.relatorio, encoding="utf-8") as arquivo:
        valores = valores_do_relatorio(arquivo.read())
    problemas = campos_com_problema(campos, valores)
    if argumentos.branch and "REMOTO" in valores:
        real = hash_no_github(argumentos.branch)
        if real != valores["REMOTO"]:
            problemas.append(
                f"REMOTO: relatório diz {valores['REMOTO']}, GitHub tem {real}"
            )
    for problema in problemas:
        print("PROBLEMA", problema)
    print("relatório OK" if not problemas else f"{len(problemas)} problema(s)")
    return 1 if problemas else 0


if __name__ == "__main__":
    sys.exit(main())
