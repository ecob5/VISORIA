# Arquitetura e decisões

```mermaid
flowchart LR
  Cliente --> API[FastAPI]
  API --> S[Detector simulado]
  S --> O[Observação]
  O --> M[Motor de regras]
  R[Receita versionada] --> M
  M --> API
  API --> DB[(PostgreSQL)]
  DB --> R
```

## ADR 001 · Monólito modular

Um processo facilita depuração e testes locais. O custo é escalar os módulos juntos.
A API coordena as operações. O motor em app/rules.py recebe dados validados
e funciona sem conexão ao banco. O protocolo Detector separa a origem da observação
da decisão. O simulador devolve os dados enviados pelo cliente, inclusive a confiança.

## ADR 002 · Histórico

SQLAlchemy Core usa chaves estrangeiras para relacionar produto, receita e inspeção.
Cada publicação bloqueia a linha do produto durante a transação, calcula a próxima
versão e insere uma linha. A API não permite sobrescrever versões.
JSONB mantém regras e relatórios flexíveis. Consultas analíticas frequentes podem
exigir índices ou colunas próprias. A versão identifica a receita dentro do produto.

## Como interpretar uma inspeção

1. Uma falha declarada gera ERROR. Entrada inválida recebe HTTP 422 antes da inspeção.
2. Observação inconclusiva, vazia ou com alguma confiança abaixo do limite vai para HUMAN_REVIEW.
3. O motor confere o total, cada classe e o centro das caixas em regiões normalizadas
   de 0 a 1, com origem no canto superior esquerdo. Os limites são inclusivos.
   Classe desconhecida tem máximo zero. Qualquer divergência gera REJECTED.
4. APPROVED exige que todas as regras configuradas passem.

A caixa usa quatro colunas com três unidades de cada variedade. A maleta exige
martelo, alicate e uma ou duas pontas. Em examples/tools.json, retirar a última
ponta mantém a aprovação. Retirar o martelo reprova mesmo com três peças.
Há uma região por classe. Duas detecções na mesma posição não são deduplicadas.
Ainda falta conferir cada encaixe individualmente. O tempo registrado cobre
simulação e avaliação local, sem banco ou rede. Não mede desempenho de IA.
