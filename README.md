# Conferidor de cupons fiscais

Protótipo acadêmico da PUC Minas para quem precisa transcrever e conferir comprovantes de compra. Recebe uma foto ou um PDF de uma página, exibe o documento e os campos extraídos e sinaliza pontos para revisão humana. As regras detectam problemas de leitura e divergências simples, mas não atestam a validade fiscal do documento.

## Instalação e execução

Requisitos: Python 3.12 e uma chave de API de um provedor com modelo de visão. O projeto foi testado com Groq.

No PowerShell, na raiz do repositório:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Abra o `.env` localmente e preencha `GROQ_API_KEY`. Preserve a configuração existente caso o arquivo já exista. Em seguida:

```powershell
.\.venv\Scripts\python.exe app/conferidor.py
```

No macOS/Linux, use os mesmos comandos com `.venv/bin/python` e crie o `.env` com `cp .env.example .env` se ele ainda não existir. Abra o endereço informado pelo Gradio, normalmente `http://127.0.0.1:7860`. Selecione um cupom fictício, confirme que o arquivo está livre de dados pessoais ou sigilosos e clique em **Conferir cupom**. O aplicativo aceita PNG, JPG, WEBP e PDF de uma página, até 10 MB.

## Como funciona

1. A interface Gradio envia o arquivo à camada `src/conferencia.py`.
2. Pillow ou PyMuPDF prepara uma imagem com até 1.024 px no lado maior. Uma imagem quase uniforme ou um arquivo inválido recebe uma mensagem de erro.
3. O cliente da disciplina envia a imagem e o prompt ao provedor. O esquema Pydantic valida a estrutura da resposta.
4. As regras locais conferem dados obrigatórios, data e soma dos valores. Um desconto exibido em linha separada pode exigir revisão porque o protótipo compara o total aos itens antes do ajuste.
5. O aplicativo apresenta a imagem enviada, a leitura estruturada, os motivos de revisão e a estimativa de uso.

Cada documento é tratado isoladamente. O próprio cupom fornece o contexto da extração. A conferência não utiliza memória de conversa, índice vetorial ou documentos externos.

## Avaliação

```powershell
.\.venv\Scripts\python.exe avaliacao/comparar.py
```

O script chama o provedor para os dez casos sintéticos com as duas versões do prompt. Compara emitente, data, total, lista ordenada de itens e decisão de revisão. Um caso conta como acertado quando os cinco critérios coincidem com a referência independente. O script gera detalhes em `logs/comparacao.jsonl` e o cliente registra tokens, latência e custo estimado em `logs/uso.csv`. Para recriar as entradas, execute `python avaliacao/gerar_casos.py`.

Para verificar o preparo e as regras locais sem usar a API, execute `python avaliacao/validar_local.py`. Para continuar uma comparação interrompida sem refazer as tentativas registradas, execute `python avaliacao/comparar.py --retomar`.

O ensaio publicado em [avaliacao/resultados.csv](avaliacao/resultados.csv) registra 17 dos 20 desfechos planejados. Foram 15 respostas do modelo, duas falhas da API e três pares pendentes após o limite de uso da Groq. O acerto completo foi de 0/9 na versão 1 e 1/8 na versão 2, incluindo as falhas no denominador. O teste local confirmou os dez gabaritos.

## Telas

![Conferência com leitura parcial e encaminhamento para revisão](docs/tela-conferencia.jpg)

![Página de PDF renderizada e conferida](docs/tela-pdf.jpg)

![Envio sem um cupom](docs/tela-erro.jpg)

## Privacidade e créditos

Envie somente documentos públicos sem dados pessoais, sintéticos ou adequadamente anonimizados. O provedor recebe a imagem preparada e os prompts. Os arquivos temporários do Gradio são limpos periodicamente enquanto o servidor está ativo. O log de uso registra métricas e rótulos, sem armazenar o conteúdo do cupom. O arquivo detalhado da avaliação contém respostas dos casos fictícios e é gerado na pasta ignorada pelo Git.

O cliente, os componentes de mídia, os esquemas e a estrutura de prompts foram adaptados do projeto multimodal da disciplina Desenvolvimento de Aplicações Interativas com LLMs Multimodais da PUC Minas, ministrada por Maurício Rodrigues da Silva. O modelo principal é o [Qwen 3.8 27B via Groq](https://console.groq.com/docs/model/qwen/qwen3.8-27b). Os cupons versionados foram gerados para este protótipo e são fictícios.
