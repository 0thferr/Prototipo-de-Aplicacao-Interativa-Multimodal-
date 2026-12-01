"""Interface Gradio do conferidor de cupons."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import gradio as gr

from src.conferencia import ErroCupom, ErroExtracao, analisar
from src.config import PASTA_DADOS

EXEMPLOS = PASTA_DADOS / "exemplos"


def exibir_erro(mensagem):
    """Mostra o erro no painel e limpa os dados de uma consulta anterior."""
    return f"### Não foi possível conferir\n{mensagem}", None, None, ""


def conferir_arquivo(arquivo, confirmado):
    """Encaminha o arquivo para análise após a confirmação de privacidade."""
    if not arquivo:
        return exibir_erro("Selecione uma imagem ou um PDF antes de conferir.")
    if not confirmado:
        return exibir_erro("Confirme que o cupom não contém dados pessoais ou sigilosos.")
    try:
        r = analisar(arquivo)
    except (ErroCupom, ErroExtracao) as erro:
        return exibir_erro(str(erro))
    if r.revisao:
        decisao = "### Revisão humana necessária\n" + "\n".join(f"- {motivo}" for motivo in r.revisao)
    else:
        decisao = "### Sem divergência nas regras\nCompare a leitura com a imagem antes de usá-la."
    uso = (f"**{r.provedor} · {r.modelo}**  \n"
           f"{r.entrada} tokens de entrada · {r.saida} de saída · {r.segundos:.1f} s · "
           f"US$ {r.custo_usd:.5f} estimados")
    return decisao, r.vista, r.nota.model_dump(), uso


with gr.Blocks(title="Conferidor de cupons fiscais", analytics_enabled=False, delete_cache=(3600, 3600)) as demo:
    gr.Markdown("# Conferidor de cupons fiscais\n"
                "Confira o emitente, a data, os itens e a soma de um cupom brasileiro.")
    with gr.Row():
        with gr.Column(scale=1):
            arquivo = gr.File(label="Cupom em imagem ou PDF", file_types=[".png", ".jpg", ".jpeg", ".webp", ".pdf"])
            confirmado = gr.Checkbox(label="O cupom está livre de dados pessoais ou sigilosos",
                                     info="A imagem será enviada ao provedor do modelo.")
            botao = gr.Button("Conferir cupom", variant="primary")
            gr.Examples(
                [[str(EXEMPLOS / nome)] for nome in ("01_mercado.png", "03_total_divergente.png")],
                [arquivo], label="Cupons fictícios",
            )
        with gr.Column(scale=2):
            decisao = gr.Markdown()
            with gr.Row():
                vista = gr.Image(label="Imagem enviada ao modelo", height=320, interactive=False)
                campos = gr.JSON(label="Dados extraídos")
            uso = gr.Markdown()
    botao.click(conferir_arquivo, [arquivo, confirmado], [decisao, vista, campos, uso], api_name="conferir")


if __name__ == "__main__":
    demo.launch(theme=gr.themes.Soft(primary_hue="teal"), max_file_size="10mb")
