"""Verifica a preparação e as regras com o gabarito, sem consultar o modelo."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.conferencia import ErroCupom, preparar
from src.config import PASTA_DADOS
from src.esquemas import NotaFiscal
from src.validacao import conferir


def main():
    pasta = PASTA_DADOS / "exemplos"
    casos = json.loads(Path(__file__).with_name("casos.json").read_text(encoding="utf-8"))
    for c in casos:
        vista = preparar(pasta / c["arquivo"])
        assert max(vista.size) <= 1024, c["arquivo"]
        motivos = conferir(NotaFiscal.model_validate(c["esperado"]))
        assert bool(motivos) == c["revisar"], (c["arquivo"], motivos)
    try:
        preparar(pasta / "erro_imagem_vazia.png")
    except ErroCupom:
        print(f"{len(casos)}/{len(casos)} casos locais e rejeição de imagem vazia verificados.")
    else:
        raise AssertionError("A imagem vazia deveria ter sido rejeitada")


if __name__ == "__main__":
    main()
