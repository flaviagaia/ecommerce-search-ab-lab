# ecommerce-search-ab-lab

## Português

`ecommerce-search-ab-lab` é um laboratório de experimentação A/B para busca em e-commerce. O projeto demonstra como comparar duas variantes de ranking de forma controlada antes de promover qualquer mudança para produção.

### Storytelling técnico

Em busca de e-commerce, mudar o ranking não é só trocar uma fórmula. Para um time de produto, a pergunta central quase sempre é:

- a nova estratégia realmente melhora a busca?

Na prática, isso exige um desenho experimental. Não basta acreditar que uma mistura entre relevância textual e sinal comercial “parece melhor”. É preciso estruturar:

- uma variante baseline;
- uma variante candidata;
- métricas comparáveis;
- leitura clara dos resultados.

Esse projeto foi feito exatamente para mostrar esse raciocínio. Ele simula o processo de um time que quer sair de um ranking puramente lexical e testar uma versão que incorpora sinais de negócio, medindo o efeito antes do rollout.

### O que o projeto faz

O pipeline:

1. gera um catálogo sintético de produtos;
2. gera queries com SKU esperado;
3. define um experimento com duas variantes;
4. executa a variante A como baseline lexical;
5. executa a variante B com sinais comerciais adicionais;
6. mede `Hit Rate@1` e `MRR`;
7. aponta a melhor variante com base no benchmark.

### Arquitetura do repositório

- [src/sample_data.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/src/sample_data.py)  
  Gera o catálogo, os casos de busca e a configuração do experimento.
- [src/modeling.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/src/modeling.py)  
  Implementa as variantes A e B, o cálculo de scores e a avaliação comparativa.
- [main.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/main.py)  
  Executa o laboratório ponta a ponta.
- [tests/test_project.py](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/tests/test_project.py)  
  Garante o contrato mínimo do projeto.
- [ab_test_config.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/experiments/ab_test_config.json)  
  Registra a definição do experimento A/B.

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

### O que cada campo representa

- `title` e `description`
  representam o texto usado no matching lexical.
- `category`
  representa a vertical do produto.
- `price`
  não entra diretamente no score atual, mas existe como contexto comercial e para evoluções futuras.
- `popularity_score`
  simula um sinal de tração histórica.
- `margin_score`
  simula um sinal comercial de rentabilidade.
- `inventory_score`
  simula viabilidade operacional do item.

### Estrutura das queries

Cada caso de busca contém:

- `query_id`
- `query_text`
- `expected_sku`

O papel desse conjunto é simples: para cada query, existe um SKU esperado como referência de relevância.

## Configuração do experimento A/B

Arquivo:

- [ab_test_config.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/experiments/ab_test_config.json)

### Variante A: `lexical_baseline`

Essa é a versão de controle do experimento.

Ela usa:

- `TF-IDF`
- `cosine similarity`

Sem sinais comerciais adicionais.

Papel:

- servir como baseline;
- representar uma busca orientada apenas por similaridade textual.

### Variante B: `lexical_plus_business`

Essa é a versão candidata.

Ela usa:

- o mesmo matching lexical da variante A;
- mais sinais comerciais normalizados.

Sinais adicionais:

- `popularity_score`
- `margin_score`
- `inventory_score`

Papel:

- simular uma versão mais próxima do que um time de produto testaria em busca de melhor performance;
- verificar se a mistura entre texto e sinal comercial melhora o topo do ranking.

## Técnicas utilizadas

### 1. TF-IDF

O projeto usa `TfidfVectorizer(ngram_range=(1, 2))`.

Função:

- transformar texto em representação vetorial;
- capturar termos e pequenas expressões;
- produzir a base do ranking lexical.

### 2. Cosine similarity

Depois da vetorização, o pipeline usa similaridade por cosseno entre query e catálogo.

Função:

- medir proximidade textual;
- gerar o score principal da variante A.

### 3. Normalização de sinais

Os sinais comerciais vivem em escalas diferentes. Por isso, o pipeline normaliza:

- `popularity_score`
- `margin_score`
- `inventory_score`

Sem isso, um único canal poderia dominar o ranking por escala, não por valor real de relevância.

### 4. Fusão de sinais

Na variante B, o score final é:

```text
0.60 * lexical_component
+ 0.20 * popularity_component
+ 0.10 * margin_component
+ 0.10 * inventory_component
```

Isso significa que:

- a relevância textual continua sendo dominante;
- mas o ranking passa a incorporar contexto de negócio.

## Estratégia de modelagem

O pipeline executa:

1. leitura do catálogo e das queries;
2. vetorização textual com `TF-IDF`;
3. cálculo do ranking da variante A;
4. cálculo e normalização dos sinais comerciais;
5. cálculo do ranking da variante B;
6. medição de `Hit Rate@1` e `MRR`;
7. escolha da melhor variante.

## Métricas

O benchmark usa:

- `Hit Rate@1`
- `MRR`

### `Hit Rate@1`

Pergunta:

- o SKU esperado ficou em primeiro lugar?

Essa métrica é importante porque o topo do ranking concentra grande parte da atenção do usuário.

### `MRR`

Pergunta:

- em média, quão cedo o item correto aparece no ranking?

Ela complementa o `Hit Rate@1`, porque duas variantes podem acertar o topo em parte das queries, mas ainda diferirem na qualidade geral da ordenação.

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

O laboratório mostra ganho real da variante B:

- a variante A acerta `75%` das queries no topo;
- a variante B sobe para `100%`;
- o ganho líquido em `Hit Rate@1` é `0.25`.

Isso mostra de forma bem clara o valor do experimento:

- o ranking textual puro nem sempre é suficiente;
- sinais comerciais podem melhorar a experiência;
- o efeito da mudança pode ser medido de forma controlada antes de qualquer rollout.

## Artefatos gerados

- [variant_a_results.csv](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/processed/variant_a_results.csv)
- [variant_b_results.csv](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/processed/variant_b_results.csv)
- [ab_search_report.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/data/processed/ab_search_report.json)
- [ab_test_config.json](/Users/flaviagaia/Documents/CV_FLAVIA_CODEX/ecommerce-search-ab-lab/experiments/ab_test_config.json)

### Como ler os artefatos

`variant_a_results.csv`:

- mostra o topo do ranking baseline por query.

`variant_b_results.csv`:

- mostra o topo do ranking da variante candidata por query.

`ab_search_report.json`:

- consolida as métricas;
- registra a melhor variante;
- registra o ganho do experimento.

## Limitações atuais

- o experimento é offline;
- o catálogo é pequeno e sintético;
- não há logs reais de clique;
- não há segmentação por dispositivo, merchant ou usuário.

## Próximos passos naturais

- ampliar o conjunto de queries;
- incluir mais variantes;
- usar logs reais de clique;
- testar segmentação por categoria ou device;
- medir `NDCG` e `Precision@k`;
- conectar o laboratório a um backend real de busca.

## English

`ecommerce-search-ab-lab` is an A/B experimentation lab for ecommerce search. It shows how to compare a lexical baseline against a candidate ranking enriched with business signals before promoting changes to production.

### What It Demonstrates

- control vs candidate ranking variants;
- explicit relevance metrics;
- offline evaluation before rollout;
- measurable gain from the candidate strategy.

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
