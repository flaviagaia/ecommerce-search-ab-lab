# ecommerce-search-ab-lab

## Português

`ecommerce-search-ab-lab` é um laboratório de experimentação A/B para busca em e-commerce. O projeto mostra como comparar, de forma controlada, duas variantes de ranking antes de qualquer mudança ser promovida para produção.

### Storytelling técnico

Em busca de e-commerce, uma mudança de ranking quase nunca deve ser publicada apenas porque “parece melhor”. O que times de produto precisam saber é:

- a nova variante melhora o topo do ranking?
- a melhora é consistente?
- o ganho vem de relevância ou só de um ajuste arbitrário?

Por isso, evoluções em search normalmente passam por uma estrutura experimental:

- uma variante baseline;
- uma variante candidata;
- métricas comparáveis;
- leitura do impacto antes do rollout.

Este projeto reproduz exatamente esse raciocínio em um benchmark pequeno e auditável.

### O que o projeto faz

O pipeline:

1. gera um catálogo sintético de produtos;
2. gera queries de benchmark com SKU esperado;
3. define a configuração do experimento A/B;
4. executa a variante A com ranking lexical puro;
5. executa a variante B com sinais comerciais adicionais;
6. calcula `Hit Rate@1` e `MRR`;
7. escolhe a melhor variante com base nas métricas.

### Arquitetura do repositório

- [src/sample_data.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/src/sample_data.py)  
  Gera o catálogo, os casos de busca e a configuração do experimento.
- [src/modeling.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/src/modeling.py)  
  Implementa as variantes A e B, além da avaliação comparativa.
- [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/main.py)  
  Executa o benchmark ponta a ponta.
- [tests/test_project.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/tests/test_project.py)  
  Garante o contrato mínimo do laboratório.
- [ab_test_config.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/experiments/ab_test_config.json)  
  Descreve as variantes e métricas do experimento.

### Pipeline conceitual

```mermaid
flowchart LR
    A["Search products"] --> B["Variant A lexical baseline"]
    A --> C["Variant B lexical + business signals"]
    B --> D["Relevance evaluation"]
    C --> D
    D --> E["A/B comparison report"]
```

## Dataset local

Arquivos:

- [search_products.csv](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/raw/search_products.csv)
- [search_cases.csv](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/raw/search_cases.csv)

### Estrutura do catálogo

Cada produto contém:

- `sku`
- `title`
- `description`
- `category`
- `price`
- `popularity_score`
- `margin_score`
- `inventory_score`

### Estrutura das queries

Cada caso de busca contém:

- `query_id`
- `query_text`
- `expected_sku`

O papel desse dataset é permitir um benchmark claro: para cada query, existe um SKU esperado como referência de relevância.

## Configuração do experimento

Arquivo:

- [ab_test_config.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/experiments/ab_test_config.json)

### Variante A: `lexical_baseline`

A variante A representa o baseline.

Ela usa:

- `TF-IDF`
- `cosine similarity`

Sem sinais comerciais adicionais.

Objetivo:

- servir como ponto de comparação;
- representar um ranking orientado apenas por matching textual.

### Variante B: `lexical_plus_business`

A variante B mantém o matching lexical, mas incorpora sinais de negócio:

- `popularity_score`
- `margin_score`
- `inventory_score`

Objetivo:

- simular uma versão mais próxima do que um time de produto poderia testar em um experimento real;
- verificar se a mistura entre texto e sinal comercial melhora a qualidade do topo do ranking.

## Técnicas utilizadas

### 1. TF-IDF

O projeto usa `TfidfVectorizer(ngram_range=(1, 2))`.

Papel:

- transformar o catálogo em representação vetorial textual;
- capturar termos e pequenas expressões;
- servir como base do ranking lexical.

### 2. Cosine similarity

Depois da vetorização, o pipeline usa similaridade por cosseno entre query e catálogo.

Papel:

- medir proximidade textual;
- produzir o score base da variante A.

### 3. Normalização de sinais

Os sinais comerciais vivem em escalas diferentes. Por isso, o pipeline normaliza:

- `popularity_score`
- `margin_score`
- `inventory_score`

Isso evita que um canal domine o ranking apenas por escala numérica.

### 4. Fusão de sinais

Na variante B, o score final é construído como:

- `0.60 * lexical_component`
- `0.20 * popularity_component`
- `0.10 * margin_component`
- `0.10 * inventory_component`

Ou seja, a variante B continua ancorada em relevância textual, mas passa a considerar sinais úteis para a experiência comercial.

## Estratégia de modelagem

O pipeline executa:

1. leitura do catálogo e dos casos de busca;
2. vetorização textual com `TF-IDF`;
3. cálculo do ranking da variante A;
4. cálculo dos sinais de negócio normalizados;
5. cálculo do ranking da variante B;
6. medição de `Hit Rate@1` e `MRR`;
7. seleção da melhor variante.

## Métricas

O benchmark usa:

- `Hit Rate@1`
- `MRR`

### `Hit Rate@1`

Pergunta:

- o SKU esperado ficou em primeiro lugar?

### `MRR`

Pergunta:

- em média, quão cedo o item correto aparece no ranking?

Isso é importante porque duas variantes podem empatar no topo em parte dos casos, mas ainda assim diferirem na qualidade geral da ordenação.

## Resultados atuais

- `dataset_source = ecommerce_search_ab_sample`
- `product_count = 8`
- `query_count = 4`
- `variant_a hit_rate_at_1 = 0.75`
- `variant_a mrr = 0.875`
- `variant_b hit_rate_at_1 = 1.0`
- `variant_b mrr = 1.0`
- `best_variant = B`
- `improvement_hit_rate = 0.25`

### Interpretação dos resultados

O experimento mostra ganho real da variante B sobre o baseline:

- o baseline lexical acerta `75%` das queries no topo;
- a variante com sinais comerciais sobe para `100%`;
- o ganho líquido em `Hit Rate@1` é `0.25`.

Isso mostra bem o valor do laboratório:

- nem sempre o ranking textual puro é suficiente;
- sinais comerciais podem melhorar a experiência;
- e esse ganho pode ser medido de forma explícita antes de qualquer rollout.

## Artefatos gerados

- [variant_a_results.csv](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/processed/variant_a_results.csv)
- [variant_b_results.csv](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/processed/variant_b_results.csv)
- [ab_search_report.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/processed/ab_search_report.json)
- [ab_test_config.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/experiments/ab_test_config.json)

### Como ler os artefatos

`variant_a_results.csv`:

- mostra o vencedor do ranking baseline por query.

`variant_b_results.csv`:

- mostra o vencedor da variante enriquecida por sinais de negócio.

`ab_search_report.json`:

- consolida métricas e a decisão de melhor variante.

## Limitações atuais

- o experimento é offline;
- o catálogo ainda é pequeno e sintético;
- não há logs de clique reais;
- o laboratório não simula latência, tráfego ou segmentação.

## Próximos passos naturais

- adicionar mais queries e julgamentos;
- testar mais variantes;
- usar logs reais de cliques;
- introduzir segmentação por categoria ou device;
- medir `NDCG` e `Precision@k`;
- acoplar o experimento a um backend de busca real.

## English

`ecommerce-search-ab-lab` is an A/B experimentation lab for ecommerce search. It demonstrates how to compare a lexical baseline against a candidate ranking enriched with business signals before promoting changes to production.

### Current Results

- `dataset_source = ecommerce_search_ab_sample`
- `product_count = 8`
- `query_count = 4`
- `variant_a hit_rate_at_1 = 0.75`
- `variant_a mrr = 0.875`
- `variant_b hit_rate_at_1 = 1.0`
- `variant_b mrr = 1.0`
- `best_variant = B`
- `improvement_hit_rate = 0.25`
