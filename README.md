# Caça à fraude só com SQL

![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge&logo=sqlite&logoColor=white)
![Python](https://img.shields.io/badge/python-3670A0?style=for-the-badge&logo=python&logoColor=ffdd54)

Dá para pegar fraude de cartão sem machine learning? Escrevi três regras em SQL e testei em 19.368 compras fictícias. Elas acharam **85% do dinheiro das fraudes**.

O coração do projeto é o arquivo [`regras.sql`](regras.sql):

- **Valor alto:** compra 5 vezes acima da média das últimas 30 do cliente (`AVG() OVER`)
- **Rajada:** 4 compras em 10 minutos (`COUNT() OVER` com `RANGE`)
- **Duas cidades:** compras em cidades diferentes em menos de 1 hora (`LAG`)

![Precisão e cobertura de cada regra](imagens/regras.svg)

A regra de valor alto foi a surpresa: só 12% dos alertas eram fraude, porque muita gente faz uma compra grande de vez em quando. Já a rajada não errou nenhuma, mas só avisa na quarta compra, e as três primeiras passam.

Juntas, as regras pegam 59% das fraudes. As que parecem uma compra comum escapam, e aí regra simples não resolve mesmo.

Um aviso: eu inventei os golpes, e eles seguem padrões que as regras conhecem. Com compras de verdade, o acerto seria menor.

## Rodando

Precisa do Python 3.11 ou mais novo.

```bash
pip install -r requirements.txt
python gerar_dados.py   # cria o banco com as compras
python avaliar.py       # roda as regras e mede o resultado
python -m pytest
```
