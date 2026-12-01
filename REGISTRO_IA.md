# Registro de uso de IA

| Etapa | Assistência utilizada | Conferência e decisão |
|---|---|---|
| Escopo | O Codex leu o enunciado e relacionou os requisitos às práticas da disciplina. | Adotou o tema já registrado de conferência de cupons. A entrada é uma imagem ou um PDF de uma página e a unidade de trabalho é um documento. |
| Implementação | O Codex reaproveitou o cliente, o esquema de resposta e a validação do projeto-base e implementou a conferência e a interface. | Os campos lidos são exibidos com o documento. A regra original de soma foi estendida para encaminhar dados incompletos e usar aritmética decimal na conferência. |
| Prompts e avaliação | O Codex preparou o prompt v2, dez cupons fictícios com referência conhecida e a comparação automatizada. | O gabarito é escrito no gerador a partir dos dados impressos e as chamadas reais são registradas. A métrica exige coincidência da extração e da revisão, inclusive em casos difíceis. |
| Interface e documentação | O Codex operou o aplicativo no navegador, testou um envio sem arquivo e uma leitura e registrou as telas. Também preparou o README e o relatório. | Um resultado parcial no navegador foi mantido como evidência da revisão, e as falhas dos testes foram preservadas. |

## Sugestões descartadas

- Incorporar RAG ou histórico de conversa, pois a extração é decidida a partir do próprio documento.
- Corrigir automaticamente o total a partir dos itens, pois isso pode mascarar discrepâncias e descontos.
- Usar cupons de clientes para a demonstração, pois a API recebe a imagem. O conjunto versionado usa documentos fictícios.
- Mostrar o texto bruto de falhas do SDK na interface, pois ele é pouco útil para o usuário e pode carregar detalhes operacionais.
