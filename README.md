# ClearBank — Análise Financeira com Python

Projeto didático para ler e validar transações bancárias fictícias, calcular indicadores mensais, sinalizar valores acima de R$ 10.000 e exportar um relatório JSON. A solução principal usa a biblioteca padrão do Python, sem pandas. Os extras incluem uma implementação alternativa com pandas e um gráfico matplotlib.

## Arquivos

| Arquivo | Finalidade |
|---|---|
| `desafio-final.ipynb` | Notebook com explicações, código, testes e saídas executadas |
| `transacoes.csv` | Entrada fictícia escrita previamente: 18 registros válidos e 9 inválidos |
| `relatorio.json` | Relatório produzido pelo notebook |
| `analise_pandas.py` | Agrupamento alternativo com pandas |
| `regras_financeiras.py` | Validação compartilhada e cálculo em centavos |
| `grafico.png` | Gráfico de barras dos saldos mensais |

## Executar no Google Colab

1. [Abra o notebook diretamente no Google Colab](https://colab.research.google.com/github/dadessa/clearbank-analise/blob/main/desafio-final.ipynb).
2. Para usar seu CSV personalizado, envie-o pelo painel Arquivos antes de executar. No Colab, a primeira célula baixa apenas os arquivos de apoio que faltarem, inclusive a base fictícia de exemplo se nenhum CSV tiver sido enviado. Não sobrescreve arquivos existentes. Também é possível enviar manualmente `transacoes.csv`, `regras_financeiras.py` e `analise_pandas.py`.
3. Execute as células na ordem ou escolha Ambiente de execução > Executar tudo.
4. Confira os testes e o relatório; baixe `relatorio.json` e `grafico.png` se quiser guardar as saídas atualizadas.
5. Salve o notebook com as saídas e baixe o `.ipynb` atualizado.

## Executar localmente

Requer Python 3.10 ou superior. Na pasta do projeto, execute:

```bash
python -m pip install notebook pandas matplotlib
jupyter notebook
```

Abra o notebook e execute todas as células em ordem. Para executar apenas a análise alternativa: `python analise_pandas.py`.

## Regras e resultados

- Descartamos linhas com ID não inteiro, cliente vazio, tipo incorreto, data inválida ou valor não numérico, não finito ou não positivo. IDs repetidos são descartados após a primeira ocorrência válida.
- O alerta de suspeita exige valor estritamente maior que 10000; não é confirmação de fraude.
- São calculados quantidade, crédito, débito, saldo, média, maior e menor valor de cada mês.
- Calculamos a duração do período e os dias desde as duas datas extremas até a execução.
- O conjunto de exemplo contém 27 linhas, 18 válidas e 9 inválidas, 3 meses e 2 alertas. O saldo acumulado é R$ 20.725,20. Os valores mensais e as contagens coincidem com pandas.
- O JSON é gravado com acentos, indentação e datas em texto ISO. O gráfico contém título, eixos e legenda.

## Revisão individual

Este material é uma solução de estudo assistida. O desafio determina autoria individual e a criação manual do CSV. Revise as funções, monte ou personalize manualmente seu próprio CSV. As datas relativas à execução serão atualizadas a cada rodada. Confirme as regras de uso de IA do curso antes de submeter. Use apenas dados fictícios.

A entrega solicitada pelo curso é o link de um repositório **público** no GitHub contendo o notebook executado e o README. Inclua também os arquivos de entrada e os extras para permitir a reprodução. Este projeto foi executado em um kernel Python/Jupyter, não na conta pessoal do Google Colab.

## Robustez e precisão

- Valores são convertidos para float e normalizados em centavos com Decimal e HALF_UP; médias também usam HALF_UP. O alerta usa o valor original, antes do arredondamento.
- Limites operacionais: R$ 1 trilhão por transação, ID de até 128 dígitos e representação monetária de até 128 caracteres. Linhas com colunas faltantes ou extras são descartadas; erros de cabeçalho, leitura e sintaxe CSV são tratados.
- Testes de regressão usam arquivos temporários independentes do CSV de entrega. Os quatro critérios mínimos são informados sem bloquear outras bases. A gravação do JSON é atômica.
