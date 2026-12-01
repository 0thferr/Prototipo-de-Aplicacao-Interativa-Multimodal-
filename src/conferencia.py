"""Extrai um cupom isolado e aplica regras antes de encaminhá-lo para revisão."""
from dataclasses import dataclass
from pathlib import Path

import pymupdf
from PIL import Image, ImageOps, UnidentifiedImageError
from pydantic import ValidationError

from src.cliente import chamar_modelo
from src.esquemas import NotaFiscal
from src.midia import mensagem
from src.prompts import carregar
from src.uso import custo
from src.validacao import conferir

PROMPT_PADRAO = "cupom_v2"
FORMATOS = {".png", ".jpg", ".jpeg", ".webp", ".pdf"}
LIMITE_BYTES = 10 * 1024 * 1024
LIMITE_PIXELS = 24_000_000
LADO_MODELO = 1024


class ErroCupom(ValueError):
    """Erro de entrada que pode ser mostrado na interface."""


class ErroExtracao(RuntimeError):
    """Falha da extração com mensagem apropriada para o usuário."""


@dataclass
class Resultado:
    nota: NotaFiscal
    revisao: list[str]
    vista: Image.Image
    provedor: str
    modelo: str
    entrada: int
    saida: int
    segundos: float
    custo_usd: float


def preparar(caminho: str | Path) -> Image.Image:
    """Abre uma foto ou renderiza uma página de PDF e reduz para a resolução enviada."""
    arquivo = Path(caminho)
    ext = arquivo.suffix.lower()
    if ext not in FORMATOS:
        raise ErroCupom("Use uma imagem PNG, JPG, WEBP ou um PDF de uma página.")
    try:
        if arquivo.stat().st_size > LIMITE_BYTES:
            raise ErroCupom("O arquivo excede 10 MB.")
        if ext == ".pdf":
            with pymupdf.open(arquivo) as doc:
                if not doc.is_pdf or doc.needs_pass or len(doc) != 1:
                    raise ErroCupom("Use um PDF de uma página sem senha.")
                pagina = doc[0]
                escala = min(2.5, 1600 / max(pagina.rect.width, pagina.rect.height))
                px = pagina.get_pixmap(matrix=pymupdf.Matrix(escala, escala), colorspace=pymupdf.csRGB)
                vista = Image.frombytes("RGB", (px.width, px.height), px.samples)
        else:
            with Image.open(arquivo) as imagem:
                if imagem.width * imagem.height > LIMITE_PIXELS:
                    raise ErroCupom("A imagem excede 24 megapixels.")
                vista = ImageOps.exif_transpose(imagem).convert("RGB")
    except (OSError, UnidentifiedImageError, Image.DecompressionBombError, pymupdf.FileDataError) as erro:
        raise ErroCupom("Não consegui abrir o arquivo. Confirme o formato ou gere uma nova cópia.") from erro
    vista.thumbnail((LADO_MODELO, LADO_MODELO))
    baixo, alto = vista.convert("L").getextrema()
    if alto - baixo < 12:
        raise ErroCupom("Não há contraste suficiente para ler um cupom nesta imagem.")
    return vista


def analisar(caminho: str | Path, prompt: str = PROMPT_PADRAO, espera_max: float | None = 45) -> Resultado:
    """Extrai campos com o modelo da disciplina e devolve a conferência e a telemetria."""
    vista = preparar(caminho)
    sistema, pedido = carregar(prompt)
    try:
        r = chamar_modelo(
            mensagem(pedido, [vista], lado_max=LADO_MODELO),
            esquema=NotaFiscal, sistema=sistema, max_tokens=550, tentativas=3,
            timeout=90, max_correcoes=1, usar_cache=False, etiqueta=f"conferencia-{prompt}",
            espera_max=espera_max,
        )
    except (ValidationError, ValueError) as erro:
        raise ErroExtracao("O modelo devolveu campos inválidos. Tente uma foto mais nítida.") from erro
    except RuntimeError as erro:
        raise ErroExtracao("O serviço de leitura está indisponível. Verifique a configuração e tente novamente.") from erro
    return Resultado(
        r.conteudo, conferir(r.conteudo), vista, r.provedor, r.modelo, r.tok_entrada,
        r.tok_saida, r.latencia, custo(r.provedor, r.tok_entrada, r.tok_saida, r.modelo),
    )
