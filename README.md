# Adaptacion Contextual Dinamica para la Coherencia Conversacional

Codigo fuente del experimento presentado en el Trabajo de Fin de Master: **"Evaluacion del Model Context Protocol en Chatbots Empresariales"**.

Este repositorio contiene la implementacion de dos chatbots de soporte tecnico para UVdesk (MCP y Baseline), el framework de evaluacion con 9 metricas automaticas de coherencia, y el pipeline de analisis estadistico utilizado para comparar ambas arquitecturas.

## Estructura del repositorio

```
chatbot_mastra/                 # Chatbots MCP y Baseline (TypeScript + Mastra)
  src/
    agents/                     # Agentes MCP (con herramientas) y Baseline (sin herramientas)
    tools/                      # 4 herramientas MCP: search-documentation, query-knowledge-base,
                                #   check-ticket-status, get-onboarding-info
    data/                       # Base de conocimiento y contexto estatico
    prompts/                    # System prompts para ambos agentes
    conversations/              # Gestion de sesiones conversacionales
    config.ts                   # Configuracion del modelo Gemini via Vercel AI SDK
    server.ts                   # Servidor HTTP Hono con API REST
    index.ts                    # Punto de entrada (seleccion MCP/Baseline por flag)

evaluation/                     # Framework de evaluacion
  metrics.py                    # Clase CoherenceMetrics con las 9 metricas automaticas
  recalculate_metrics.py        # Pipeline de calculo con cache por hash de contenido
  experiment_framework_robust.py # Framework de ejecucion de experimentos

experimentos/                   # Datos y resultados
  datos/                        # Corpus de 171 conversaciones de prueba
    gemini_conversations.json   # Conversaciones multi-turno generadas
  resultados_gemini/            # Resultados del experimento
    metrics_comparison.csv      # Metricas por conversacion y sistema
    statistical_summary.csv     # Resumen de pruebas estadisticas
    barplot_comparison.png      # Grafico de barras comparativo
    boxplots_comparison.png     # Box plots por metrica
    correlations_heatmap.png    # Heatmaps de correlaciones entre metricas
```

## Stack tecnologico

| Componente | Tecnologia | Version |
|---|---|---|
| Runtime | Node.js + TypeScript | TS 5.7 |
| Framework de agentes | Mastra (`@mastra/core`) | 1.7.0 |
| Servidor HTTP | Hono | 4.7.0 |
| Modelo de lenguaje | Gemini via `@ai-sdk/google` | 3.0.30 |
| Validacion de esquemas | Zod | 3.24.0 |
| SDK de IA | Vercel AI SDK (`ai`) | 6.0.97 |
| Metricas | Python 3 (sentence-transformers, spaCy, bert-score, scipy) | -- |

## Requisitos previos

- Node.js >= 24
- Python >= 3.10
- Una API key de Google Gemini

```bash
# Dependencias de Python
pip install sentence-transformers spacy scipy pandas seaborn matplotlib bert-score
python -m spacy download es_core_news_sm
```

## Configuracion

Crear un archivo `.env` en `chatbot_mastra/`:

```
GEMINI_API_KEY=tu_api_key_aqui
GEMINI_MODEL=gemini-2.5-flash-preview
```

## Uso

### 1. Iniciar los chatbots

```bash
# Sistema MCP (puerto 8005)
cd chatbot_mastra && npm install && npm run start:mcp

# Sistema Baseline (puerto 8004) — en otra terminal
cd chatbot_mastra && npm run start:baseline
```

### 2. Ejecutar experimentos

```bash
# Ejecutar las 171 conversaciones en ambos sistemas
python evaluation/experiment_framework_robust.py
```

### 3. Calcular metricas

```bash
# Calcula las 9 metricas de coherencia (usa cache automaticamente)
python evaluation/recalculate_metrics.py

# Forzar recalculo sin cache
python evaluation/recalculate_metrics.py --force
```

### 4. Analisis estadistico

```bash
python evaluation/experiment_framework_robust.py --analyze
```

## Metricas de evaluacion

| Metrica | Dimension | Descripcion |
|---|---|---|
| `factual_grounding` | Fundamentacion factual | Max coseno respuesta vs. chunks KB |
| `information_specificity` | Densidad de contenido especifico | Ratio indicadores especificos / (especificos + vagos) |
| `information_coverage` | Cobertura informativa | 1 - (respuestas "no tengo info" / total) |
| `bert_score_f1` | Alineacion semantica | BERTScore F1 con IDF weighting |
| `expected_behavior_fulfillment` | Cumplimiento funcional | Max similitud oracion vs. comportamiento esperado |
| `response_groundedness` | Fundamentacion por oracion | Media de max coseno por oracion vs. KB |
| `entity_consistency` | Consistencia referencial | Jaccard pairwise de entidades estructuradas |
| `discourse_coherence` | Continuidad tematica | Coseno entre respuestas consecutivas |
| `context_utilization` | Integracion de contexto previo | Coseno respuesta vs. contexto acumulado |

## Diseno experimental

- **Diseno**: Intra-sujetos (within-subjects), 171 conversaciones pareadas
- **Variable independiente**: Estrategia de contexto (MCP dinamico vs. Baseline estatico)
- **Modelo**: Gemini 3 Flash (identico para ambos sistemas)
- **Corpus**: 342 transcripciones (171 x 2 sistemas), sin datos faltantes
- **Analisis**: Shapiro-Wilk para normalidad, t-test / Mann-Whitney U, Cohen's d

## Resultados principales

| Favorece a MCP | Favorece a Baseline | Sin diferencia significativa |
|---|---|---|
| information_coverage (+2.5%) | factual_grounding (+2.7%) | information_specificity |
| entity_consistency (+10.1%) | response_groundedness (+3.8%) | bert_score_f1 |
| discourse_coherence (+2.8%) | expected_behavior_fulfillment (+1.7%) | context_utilization |

La puntuacion global no alcanza significancia (p=0.180): los sistemas son complementarios, no competidores.

## Autor

**Luis Eduardo Escobar Gallo** — Master en Inteligencia Artificial, Universidad Internacional de La Rioja (UNIR)

## Licencia

Este repositorio se publica con fines academicos como parte del TFM. Consultar con el autor para otros usos.
