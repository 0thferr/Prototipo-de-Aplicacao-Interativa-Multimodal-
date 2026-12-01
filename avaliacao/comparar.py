"""Mede as duas versões de prompt nos mesmos cupons, com chamadas reais e respostas registradas."""
import argparse
import json
import statistics
import sys
import unicodedata
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.conferencia import ErroCupom, ErroExtracao, analisar, preparar
from src.config import PASTA_DADOS, PASTA_LOGS

CASOS = Path(__file__).with_name("casos.json")
GRUPOS = ("emitente", "data", "valor_total", "itens", "revisao")


def normalizar(texto):
    if texto is None:
        return None
    return " ".join("".join(c for c in unicodedata.normalize("NFKD", texto.lower())
                            if not unicodedata.combining(c)).split())


def itens(nota):
    return [(normalizar(item["descricao"]), item["valor"]) for item in nota["itens"]]


def avaliar(caso, versao):
    arquivo = caso["arquivo"]
    try:
        r = analisar(PASTA_DADOS / "exemplos" / arquivo, versao, espera_max=None)
    except (ErroCupom, ErroExtracao) as erro:
        return {"arquivo": arquivo, "prompt": versao, "erro": str(erro), "completo": False}
    obs, ref = r.nota.model_dump(), caso["esperado"]
    checks = {
        "emitente": normalizar(obs["emitente"]) == normalizar(ref["emitente"]),
        "data": obs["data"] == ref["data"],
        "valor_total": obs["valor_total"] == ref["valor_total"],
        "itens": itens(obs) == itens(ref),
        "revisao": bool(r.revisao) == caso["revisar"],
    }
    return {"arquivo": arquivo, "prompt": versao, **checks, "completo": all(checks.values()),
            "provedor": r.provedor, "modelo": r.modelo, "entrada": r.entrada, "saida": r.saida,
            "segundos": r.segundos, "custo_usd": r.custo_usd, "nota": obs, "motivos": r.revisao}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--trabalhadores", type=int, default=1, choices=range(1, 5))
    cli.add_argument("--retomar", action="store_true", help="preserva as saídas anteriores e roda os pares pendentes")
    args = cli.parse_args()
    casos = json.loads(CASOS.read_text(encoding="utf-8"))
    PASTA_LOGS.mkdir(exist_ok=True)
    saida = PASTA_LOGS / "comparacao.jsonl"
    anteriores = (json.loads(linha) for linha in saida.read_text(encoding="utf-8").splitlines()
                  if linha.strip()) if args.retomar and saida.exists() else ()
    feitos = {(r["arquivo"], r["prompt"]) for r in anteriores}
    modo = "a" if args.retomar else "w"
    with ThreadPoolExecutor(max_workers=args.trabalhadores) as pool, saida.open(modo, encoding="utf-8") as f:
        pendentes = [pool.submit(avaliar, c, v) for c in casos for v in ("cupom_v1", "cupom_v2")
                     if (c["arquivo"], v) not in feitos]
        for tarefa in as_completed(pendentes):
            r = tarefa.result()
            print(r["arquivo"], r["prompt"], "acertou" if r["completo"] else "divergiu", r.get("erro", ""), flush=True)
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.flush()
    linhas = [json.loads(s) for s in saida.read_text(encoding="utf-8").splitlines()]
    for versao in ("cupom_v1", "cupom_v2"):
        grupo = [r for r in linhas if r["prompt"] == versao]
        validas = [r for r in grupo if "erro" not in r]
        print(versao, {campo: sum(r.get(campo, False) for r in grupo) for campo in (*GRUPOS, "completo")})
        if validas:
            print(f"  {len(validas)}/{len(grupo)} saídas, média {statistics.mean(r['segundos'] for r in validas):.2f} s, "
                  f"US$ {statistics.mean(r['custo_usd'] for r in validas):.6f} por resposta final")
    try:
        preparar(PASTA_DADOS / "exemplos" / "erro_imagem_vazia.png")
    except ErroCupom as erro:
        print("Entrada vazia rejeitada localmente:", erro)
    else:
        raise AssertionError("A imagem vazia deveria ter sido rejeitada")


if __name__ == "__main__":
    main()
