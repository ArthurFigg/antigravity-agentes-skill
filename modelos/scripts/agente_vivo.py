"""Avisa quando um agente agendado parou de rodar (dead man's switch).

Lê `agentes-ativos.txt` (linhas `nome branch horas`) e olha a data do último commit
de cada branch. Passou do limite, ou a branch não existe: abre uma issue no GitHub
(o GitHub avisa o dono por e-mail). Voltou a rodar: fecha a issue.
"""

import argparse
import subprocess
import sys
import time
from dataclasses import dataclass


@dataclass
class Agente:
    nome: str
    branch: str
    limite_horas: float


def ler_lista(texto: str) -> list[Agente]:
    agentes = []
    for numero, linha in enumerate(texto.splitlines(), 1):
        linha = linha.split("#", 1)[0].strip()
        if not linha:
            continue
        partes = linha.split()
        if len(partes) != 3:
            raise ValueError(f"linha {numero}: esperado 'nome branch horas'")
        agentes.append(Agente(partes[0], partes[1], float(partes[2])))
    return agentes


def idade_em_horas(momento_commit: int | None, agora: float) -> float | None:
    if momento_commit is None:
        return None
    return (agora - momento_commit) / 3600


def esta_atrasado(idade: float | None, limite_horas: float) -> bool:
    return idade is None or idade > limite_horas


def momento_do_ultimo_commit(branch: str) -> int | None:
    saida = subprocess.run(
        ["git", "log", "-1", "--format=%ct", f"origin/{branch}"],
        check=False,
        capture_output=True,
        text=True,
    )
    if saida.returncode != 0 or not saida.stdout.strip():
        return None
    return int(saida.stdout.strip())


def _gh(*args: str) -> str:
    saida = subprocess.run(["gh", *args], check=False, capture_output=True, text=True)
    if saida.returncode != 0:
        raise RuntimeError(f"gh {' '.join(args)}: {saida.stderr.strip()}")
    return saida.stdout.strip()


def numero_da_issue_aberta(nome: str) -> str:
    return _gh(
        "issue",
        "list",
        "--state",
        "open",
        "--search",
        f"[agente-vivo] {nome} in:title",
        "--json",
        "number",
        "--jq",
        ".[0].number",
    )


def verificar(agente: Agente, agora: float, avisar: bool) -> bool:
    """Devolve True se o agente está em dia."""
    idade = idade_em_horas(momento_do_ultimo_commit(agente.branch), agora)
    atrasado = esta_atrasado(idade, agente.limite_horas)
    situacao = "sem branch" if idade is None else f"último commit há {idade:.1f} h"
    print(
        f"{agente.nome}: {situacao} (limite {agente.limite_horas} h) ->",
        "ATRASADO" if atrasado else "ok",
    )
    if not avisar:
        return not atrasado
    aberta = numero_da_issue_aberta(agente.nome)
    if atrasado and not aberta:
        _gh(
            "issue",
            "create",
            "--title",
            f"[agente-vivo] {agente.nome} parou de rodar",
            "--body",
            f"A branch `{agente.branch}` está {situacao}, acima do limite de "
            f"{agente.limite_horas} h. Veja a Automation `{agente.nome}` no painel "
            "do Antigravity (pausada? cota? erro na rotina?).",
        )
    if not atrasado and aberta:
        _gh("issue", "close", aberta, "--comment", f"Voltou a rodar ({situacao}).")
    return not atrasado


def main() -> int:
    analisador = argparse.ArgumentParser()
    analisador.add_argument("--lista", default="agentes-ativos.txt")
    analisador.add_argument("--agente", help="ignora a lista e testa só este")
    analisador.add_argument("--branch")
    analisador.add_argument("--horas", type=float)
    analisador.add_argument("--sem-aviso", action="store_true")
    argumentos = analisador.parse_args()
    if argumentos.agente:
        if not argumentos.branch or argumentos.horas is None:
            analisador.error("--agente exige --branch e --horas")
        agentes = [Agente(argumentos.agente, argumentos.branch, argumentos.horas)]
    else:
        with open(argumentos.lista, encoding="utf-8") as arquivo:
            agentes = ler_lista(arquivo.read())
    agora = time.time()
    resultados = [verificar(a, agora, not argumentos.sem_aviso) for a in agentes]
    print(
        f"{len(agentes)} agente(s) conferido(s), {resultados.count(False)} atrasado(s)"
    )
    return 0 if all(resultados) else 1


if __name__ == "__main__":
    sys.exit(main())
