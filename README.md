# World Cup Performance Lab

Site em Python para prever resultados de jogos e analisar performance recente de jogadores escalados para a próxima Copa do Mundo.

## O que já existe

- Pipeline de ciência de dados com `pandas` e `scikit-learn`.
- Modelo inicial de classificação para prever `win`, `draw` ou `loss`.
- Dados demonstrativos de partidas recentes em `data/team_matches.csv`.
- Dados demonstrativos de forma de jogadores em `data/player_form.csv`.
- Site interativo em `Streamlit` com:
  - simulador de confronto;
  - probabilidades de vitória, empate e derrota;
  - ranking de força recente das seleções;
  - média por seleção e por elenco;
  - jogadores reais com clube, função, nota média, status e minutos projetados;
  - escalação provável em 4-3-3 para a seleção escolhida;
  - comparação visual entre seleção e adversário;
  - página individual de seleção;
  - página individual de jogador;
  - card visual estilo EA FC com overall próprio do projeto;
  - atributos PAC, SHO, PAS, DRI, DEF e PHY derivados de métricas recentes;
  - valor de mercado estimado/normalizado para visualização;
  - histórico estimado de clube e seleção por jogador;
  - simulador de chaves até a final;
  - catálogo de fontes e ingestão de dados.

## Rodar localmente

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python train.py
streamlit run app.py
```

## Estrutura

```text
.
├── app.py
├── components
│   ├── charts.py
│   ├── formation_lab.py
│   ├── hero.py
│   ├── hud.py
│   ├── landing.py
│   ├── model_selector.py
│   ├── pitch.py
│   ├── player_explainability.py
│   ├── player_table.py
│   ├── prediction_panel.py
│   ├── sidebar.py
│   ├── sources_panel.py
│   └── team_cards.py
├── data
│   ├── player_form.csv
│   ├── player_media.csv
│   ├── team_profiles.csv
│   ├── team_matches.csv
│   ├── world_cup_history.csv
│   └── data_sources.csv
├── data_sources
│   ├── api_football.py
│   ├── base.py
│   ├── demo_data.py
│   ├── fbref_style_schema.py
│   ├── normalizer.py
│   ├── sportmonks.py
│   ├── sportradar.py
│   ├── statsbomb_open.py
│   ├── transfermarkt.py
│   └── understat.py
├── models
│   ├── feature_engineering.py
│   ├── elo_model.py
│   ├── ensemble.py
│   ├── feature_model.py
│   ├── formation_predictor.py
│   ├── match_predictor.py
│   ├── matchup_simulator.py
│   ├── monte_carlo.py
│   ├── player_ratings.py
│   ├── poisson_model.py
│   └── ranking_model.py
├── utils
│   ├── caching.py
│   ├── config.py
│   ├── formatting.py
│   ├── styles.py
│   └── validation.py
├── requirements.txt
├── src
│   ├── data_prep.py
│   └── model.py
└── train.py
```

## API keys opcionais

```bash
export API_FOOTBALL_KEY="..."
export SPORTMONKS_KEY="..."
export SPORTRADAR_KEY="..."
```

Se as chaves não existirem, o app usa dados demonstrativos locais. Se uma integração falhar, a arquitetura dos adapters permite voltar para cache/demo data sem quebrar a UI.

## Modelos de previsão

- **Monte Carlo:** simulação repetida de partidas/torneio.
- **Elo:** diferença de força ajustada por campo neutro.
- **Poisson xG:** matriz de placares prováveis a partir de xG/xGA.
- **Feature model:** blend logístico de ranking, mercado, forma, lesões, xG e minutos.
- **Ensemble:** combinação dos modelos com indicação de discordância.

## HUD e explicabilidade

O Match Lab usa um HUD tático com marcadores circulares, formação, reservas, indisponíveis, leitura de técnico/estilo e motivos de vitória para cada lado. A página Player Lab inclui uma tabela estilo FBref com schema próprio e um painel de explicabilidade por atributo, com percentil por posição, comparação com média do time, média do pool e fonte de cada métrica.

## Próximos passos recomendados

1. Substituir os CSVs de exemplo por dados reais.
2. Criar um script de coleta em `src/ingestion.py`.
3. Adicionar features de lesão, viagem, descanso, mando de campo e Elo rating.
4. Separar previsão de seleção e previsão de jogador.
5. Publicar no GitHub e depois no Streamlit Community Cloud.

## Ideias de fontes de dados

- FIFA official rankings: ranking e pontos por seleção.
- FIFA official tournament pages: classificados, formato e calendário.
- StatsBomb Open Data: eventos, escalações e dados históricos.
- football-data.org: fixtures, resultados e standings via API.
- FBref/Stathead: estatísticas de clube e per-90, respeitando termos de uso.
- Transfermarkt/Wikimedia: metadados e mídia, respeitando termos de uso.

## Aviso

Os dados incluídos aqui são demonstrativos e editáveis. A lista usa jogadores reais para deixar a experiência mais próxima de scouting, mas status, notas e minutos projetados devem ser conectados a uma fonte atualizada antes de uma publicação pública.

O overall dos jogadores é uma métrica própria do projeto. Ele não é rating oficial da EA Sports. A versão atual combina nota recente, forma, minutos, status físico, valor de mercado normalizado, idade, função e posição.
