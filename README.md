# StrongFit — Novo dashboard "Visão geral"

Revisão do dashboard do MVP 0.2, deixando a tela inicial parecida com o
mockup de referência (`Designer.png`): 4 KPI cards, gráfico de receita,
donut de planos, tabela de próximos vencimentos com busca e filtro, e
gráfico de movimentação de alunos.

## Arquivos entregues

Cada arquivo abaixo está **completo** — é só copiar por cima do
arquivo correspondente no projeto, sem editar trechos. Guarde este
pacote como backup dos arquivos novos.

| Arquivo nesta pasta | Copiar para (dentro do projeto) |
|---|---|
| `strongfit/repositorio_dashboard.py` | `strongfit/repositorio_dashboard.py` |
| `strongfit/ui/graficos_dashboard.py` | `strongfit/ui/graficos_dashboard.py` |
| `strongfit/ui/pagina_inicio.py` | `strongfit/ui/pagina_inicio.py` |
| `strongfit/tema.py` | `strongfit/tema.py` |

## Instalação

### 1. Faça backup dos arquivos atuais

Na pasta do projeto, copie os 4 arquivos originais para um lugar
seguro (por exemplo, uma pasta `backup-dashboard-antigo/`):

- `strongfit/repositorio_dashboard.py`
- `strongfit/ui/graficos_dashboard.py`
- `strongfit/ui/pagina_inicio.py`
- `strongfit/tema.py`

### 2. Copie os arquivos novos

Copie cada arquivo da tabela acima para o caminho exato indicado,
substituindo o original. Não renomeie nada e não mova os arquivos
para outras pastas — os imports do projeto esperam esses caminhos.

### 3. Rode o aplicativo

Na pasta raiz do projeto (onde está o `main.py`):

```bash
python main.py
```

Não há nenhuma dependência nova: os gráficos usam `QtCharts`, que o
projeto já usa, e o resto é só PySide6 + SQLite, como antes.

### 4. O que conferir na tela "Visão geral"

- Cabeçalho "Visão geral" com o seletor de mês (padrão: mês atual) e
  o botão preto **"↻ Atualizar painel"**.
- 4 KPI cards: **Alunos cadastrados**, **Matrículas ativas**,
  **Receita do mês** e **Valor em atraso**, cada um com ícone
  colorido e variação % em relação ao mês anterior (verde = bom,
  vermelho = ruim; no "Valor em atraso" a lógica é invertida: subir
  é ruim. Sem base anterior, aparece "sem base anterior" em cinza).
- **Receita mensal**: linha + área dos últimos 6 meses até o mês
  selecionado, com os valores escritos sobre os pontos
  ("R$ 38.600").
- **Distribuição dos planos**: donut com o total no centro e a
  legenda ao lado (nome + quantidade + %).
- **Próximos vencimentos**: busca por nome do aluno (ao vivo) e
  filtro Todas / Pendente / Em atraso; por padrão mostra 8 linhas e
  o botão **"Ver todos →"** expande.
- **Movimentação de alunos**: barras dos últimos 3 meses, amarelo
  para novas matrículas e preto para encerramentos.
- Trocar o mês no seletor atualiza os KPIs de receita/atraso e
  "rebobina" os gráficos de receita e movimentação.

## O que esperar com o banco de teste atual

O `strongfit.db` enviado está quase vazio (1 aluno, 1 matrícula
ativa, 1 mensalidade pendente de R$ 270 e **0 pagamentos**). Com ele,
o dashboard vai abrir assim — e isso é **normal, não é erro**:

- Alunos cadastrados: **1** · Matrículas ativas: **1**
- Receita do mês: **R$ 0** · Valor em atraso: **R$ 0**
- Gráfico de receita: linha zerada nos últimos 6 meses
- Donut: 1 matrícula, 100% no plano Trimestral
- Movimentação: barras zeradas
- Próximos vencimentos: 1 linha (Nureyev Santos, Trimestral,
  24/02/2027, R$ 270,00, Pendente)

Os números grandes do mockup (420 alunos, R$ 38.600 etc.) são do
desenho de referência, não dados reais. Os gráficos só vão se
encher quando houver pagamentos e matrículas de verdade no banco.

## O que mudou (resumo)

- **`repositorio_dashboard.py`**: removida a função duplicada
  `listar_receita_ultimos_meses` (havia duas cópias). Novas funções:
  `valor_em_atraso()`, `receita_por_competencia()`,
  `alunos_novos_no_mes()` e `matriculas_novas_no_mes()`.
  `listar_receita_ultimos_meses()` e `movimentacao_ultimos_meses()`
  agora aceitam `fim_competencia` opcional. Todas as funções antigas
  continuam existindo, com a mesma assinatura.
- **`graficos_dashboard.py`**: rótulos dos pontos da receita
  formatados em pt-BR; donut com legenda lateral própria e total no
  centro; novo `CartaoGraficoMovimentacao`.
- **`pagina_inicio.py`**: reescrita no layout do mockup — 4 KPI
  cards (antes eram 10), gráficos finalmente instanciados (antes
  eram importados e nunca usados), seletor de mês, busca e filtro
  nos vencimentos. A API usada por `janela_principal.py`
  (`PaginaInicio(conexao)` e `atualizar()`) foi mantida.
- **`tema.py`**: todos os estilos antigos foram preservados;
  foram acrescentados os estilos dos componentes novos
  (`subtituloGrafico`, `campoBusca`, `seletorMes`,
  `botaoFantasma`, `variacaoNeutra`, `totalDonut`, legenda do
  donut, ícones dos KPIs por destaque, estados hover/pressed/
  disabled que faltavam e scrollbar mais fina).

## O que NÃO foi alterado

Nada fora dos 4 arquivos acima: `main.py`, `janela_principal.py`,
demais páginas, repositórios, serviços, `schema.sql` e o banco
`strongfit.db` continuam iguais. Nenhuma tabela foi criada ou
modificada.

## Limitações do teste feito aqui

- Os 4 arquivos passaram em `python3 -m py_compile` e as consultas
  do repositório foram executadas contra uma **cópia** do banco de
  teste, com os resultados esperados (ver seção acima).
- A interface **não foi executada** neste ambiente, porque o PySide6
  não está instalado nele. O primeiro teste visual tem que ser no
  seu computador, rodando `python main.py` como no passo 3.
- Um detalhe conhecido do QtCharts: o eixo Y da receita mostra
  valores sem separador de milhar ("R$ 50000"), porque o Qt não
  formata o eixo com separador. Os valores exatos, formatados
  ("R$ 38.600"), estão nos rótulos sobre cada ponto da linha.
