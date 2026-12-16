#!/usr/bin/env python3
"""copia_gaveta.py — cópia fora da rede, com conferência (kit copia-fora-da-rede, ARCKHÉ AI).

Faz a parte chata da "cópia na gaveta": copia uma pasta para um HD externo numa pasta
com a data (sem apagar as cópias antigas), grava a impressão digital (SHA-256) de cada
arquivo e confere, lendo de volta do HD, se tudo abre igual ao original. Depois é você
quem desconecta o HD e guarda longe do computador.

Uso:
  python3 copia_gaveta.py copiar  <pasta-de-origem> <pasta-no-hd>  [--nome fotos] [--simular]
  python3 copia_gaveta.py conferir <pasta-da-copia>
  python3 copia_gaveta.py situacao <pasta-no-hd> [--dias 30]

Só usa a biblioteca padrão do Python 3.8+ (Linux, macOS, Windows).
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import hashlib
import os
import shutil
import sys
from pathlib import Path

VERSAO = "1.0.0"
MANIFESTO = "MANIFESTO.sha256"
REGISTRO = "REGISTRO.csv"
BLOCO = 1024 * 1024


def impressao(arquivo: Path) -> str:
    """SHA-256 do arquivo, lido em blocos (serve para arquivo grande)."""
    h = hashlib.sha256()
    with open(arquivo, "rb") as f:
        for parte in iter(lambda: f.read(BLOCO), b""):
            h.update(parte)
    return h.hexdigest()


def listar(origem: Path) -> list[Path]:
    """Arquivos comuns dentro da origem, em ordem estável. Atalhos (links) ficam de fora."""
    achados = []
    for raiz, pastas, arquivos in os.walk(origem, followlinks=False):
        pastas.sort()
        for nome in sorted(arquivos):
            p = Path(raiz) / nome
            if p.is_file() and not p.is_symlink():
                achados.append(p)
    return achados


def nome_da_copia(destino: Path, nome: str, hoje: dt.date) -> Path:
    """<nome>-AAAA-MM-DD; se já existe cópia no mesmo dia, acrescenta -2, -3…"""
    base = destino / f"{nome}-{hoje.isoformat()}"
    alvo, n = base, 2
    while alvo.exists():
        alvo = destino / f"{base.name}-{n}"
        n += 1
    return alvo


def ler_manifesto(pasta: Path) -> dict[str, str]:
    linhas = (pasta / MANIFESTO).read_text(encoding="utf-8").splitlines()
    tabela = {}
    for linha in linhas:
        if not linha.strip():
            continue
        h, rel = linha.split("  ", 1)
        tabela[rel] = h
    return tabela


def conferir(pasta: Path) -> dict:
    """Relê cada arquivo da cópia e compara com o manifesto. Não muda nada."""
    if not (pasta / MANIFESTO).exists():
        raise SystemExit(f"Não achei {MANIFESTO} em {pasta}. Essa pasta foi feita pelo copia_gaveta?")
    esperado = ler_manifesto(pasta)
    ok, alterados, faltando = 0, [], []
    for rel, h in esperado.items():
        arq = pasta / rel
        if not arq.is_file():
            faltando.append(rel)
        elif impressao(arq) != h:
            alterados.append(rel)
        else:
            ok += 1
    return {"total": len(esperado), "ok": ok, "alterados": alterados, "faltando": faltando}


def registrar(destino: Path, linha: dict) -> None:
    reg = destino / REGISTRO
    novo = not reg.exists()
    with open(reg, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["data", "copia", "origem", "arquivos", "bytes", "conferidos", "resultado"])
        if novo:
            w.writeheader()
        w.writerow(linha)


def copiar(origem: Path, destino: Path, nome: str, simular: bool = False, hoje: dt.date | None = None) -> dict:
    origem, destino = origem.resolve(), destino.resolve()
    if not origem.is_dir():
        raise SystemExit(f"A pasta de origem não existe: {origem}")
    if not destino.is_dir():
        raise SystemExit(f"A pasta no HD não existe: {destino}. O HD está ligado?")
    if destino == origem or origem in destino.parents:
        raise SystemExit("O destino está dentro da origem. A cópia tem de ir para outro disco.")
    hoje = hoje or dt.date.today()
    arquivos = listar(origem)
    total = sum(p.stat().st_size for p in arquivos)
    alvo = nome_da_copia(destino, nome, hoje)
    livre = shutil.disk_usage(destino).free
    resumo = {"copia": str(alvo), "arquivos": len(arquivos), "bytes": total, "livre": livre}
    if simular:
        resumo["simulado"] = True
        return resumo
    if total > livre:
        raise SystemExit(f"Falta espaço no HD: precisa de {total} bytes e há {livre}.")
    alvo.mkdir(parents=True)
    linhas = []
    for p in arquivos:
        rel = p.relative_to(origem).as_posix()
        novo = alvo / rel
        novo.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(p, novo)
        linhas.append(f"{impressao(p)}  {rel}")
    (alvo / MANIFESTO).write_text("\n".join(linhas) + "\n", encoding="utf-8")
    res = conferir(alvo)
    bom = not res["alterados"] and not res["faltando"]
    registrar(destino, {"data": hoje.isoformat(), "copia": alvo.name, "origem": str(origem),
                        "arquivos": len(arquivos), "bytes": total, "conferidos": res["ok"],
                        "resultado": "ok" if bom else "FALHOU"})
    resumo.update(res, bom=bom)
    return resumo


def situacao(destino: Path, dias: int, hoje: dt.date | None = None) -> dict:
    hoje = hoje or dt.date.today()
    reg = destino / REGISTRO
    if not reg.exists():
        return {"copias": 0, "ultima": None, "dias": None, "atrasada": True}
    with open(reg, encoding="utf-8") as f:
        linhas = [l for l in csv.DictReader(f) if l["resultado"] == "ok"]
    if not linhas:
        return {"copias": 0, "ultima": None, "dias": None, "atrasada": True}
    ultima = max(dt.date.fromisoformat(l["data"]) for l in linhas)
    passados = (hoje - ultima).days
    return {"copias": len(linhas), "ultima": ultima.isoformat(), "dias": passados, "atrasada": passados > dias}


def humano(n: int) -> str:
    for un in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or un == "TB":
            return f"{n:.0f} {un}" if un == "B" else f"{n:.1f} {un}"
        n /= 1024
    return str(n)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Cópia fora da rede, com conferência.")
    ap.add_argument("--versao", action="version", version=VERSAO)
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("copiar", help="copia a pasta para o HD e confere")
    c.add_argument("origem", type=Path)
    c.add_argument("destino", type=Path)
    c.add_argument("--nome", default="copia")
    c.add_argument("--simular", action="store_true", help="só mostra o que faria")
    k = sub.add_parser("conferir", help="relê uma cópia e compara com o manifesto")
    k.add_argument("pasta", type=Path)
    s = sub.add_parser("situacao", help="quando foi a última cópia boa")
    s.add_argument("destino", type=Path)
    s.add_argument("--dias", type=int, default=30)
    a = ap.parse_args(argv)

    if a.cmd == "copiar":
        r = copiar(a.origem, a.destino, a.nome, a.simular)
        if r.get("simulado"):
            print(f"Simulação: {r['arquivos']} arquivos, {humano(r['bytes'])}, iriam para {r['copia']} "
                  f"(livre no HD: {humano(r['livre'])}).")
            return 0
        print(f"Copiado(s) {r['arquivos']} arquivo(s) ({humano(r['bytes'])}) para {r['copia']}.")
        if r["bom"]:
            print(f"Conferência: {r['ok']} de {r['total']} abrem igual ao original.")
            print("Pronto. Agora ejete o HD com segurança, desconecte o cabo e guarde longe do computador.")
            return 0
        print(f"ATENÇÃO: {len(r['alterados'])} diferentes e {len(r['faltando'])} faltando. Não confie nesta cópia.")
        return 1
    if a.cmd == "conferir":
        r = conferir(a.pasta)
        print(f"{r['ok']} de {r['total']} {'arquivo confere' if r['total'] == 1 else 'arquivos conferem'}.")
        for x in r["alterados"]:
            print(f"  diferente: {x}")
        for x in r["faltando"]:
            print(f"  faltando:  {x}")
        return 0 if r["ok"] == r["total"] else 1
    r = situacao(a.destino, a.dias)
    if not r["ultima"]:
        print("Nenhuma cópia boa registrada neste HD ainda.")
        return 1
    print(f"{r['copias']} {'cópia boa' if r['copias'] == 1 else 'cópias boas'}. Última em {r['ultima']} ({r['dias']} dias atrás).")
    if r["atrasada"]:
        print(f"Passou de {a.dias} dias: está na hora de ligar o HD e fazer outra.")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
