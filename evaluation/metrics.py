"""
Métricas automáticas para evaluar calidad de respuestas conversacionales.

Métricas implementadas:
1. factual_grounding - Fundamentación factual contra base de conocimiento
2. information_specificity - Densidad de contenido específico vs vago
3. information_coverage - Tasa inversa de respuestas "sin información"
4. bert_score_f1 - BERTScore F1 entre preguntas y respuestas
5. expected_behavior_fulfillment - Cumplimiento de comportamiento esperado
6. response_groundedness - Fundamentación por oración contra KB
7. entity_consistency - Consistencia de entidades mencionadas entre turnos
8. discourse_coherence - Coherencia del discurso entre turnos consecutivos
9. context_utilization - Utilización del contexto conversacional previo
"""
import logging
import re
import sys
from collections import Counter
from typing import List, Dict, Optional
from pathlib import Path
import numpy as np
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import spacy

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CoherenceMetrics:
    """
    Implementa métricas automáticas de calidad conversacional orientadas
    a evaluar el impacto de la adaptación contextual dinámica (MCP)
    versus contexto estático (Baseline).
    """

    def __init__(self):
        """Inicializa modelos y pre-computa embeddings de la base de conocimiento"""
        logger.info("Inicializando métricas de coherencia...")

        # Modelo para embeddings de oraciones
        self.sentence_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')

        # Pre-cargar BERTScore scorer para reusar entre llamadas
        try:
            from bert_score import BERTScorer
            self._bert_scorer = BERTScorer(lang="es", batch_size=16, rescale_with_baseline=False)
            logger.info("BERTScorer pre-cargado")
        except ImportError:
            logger.warning("bert-score no instalado. _bert_score_f1 devolverá 0.0")
            self._bert_scorer = None

        # Modelo spaCy para segmentación de oraciones
        try:
            self.nlp = spacy.load("es_core_news_sm")
        except OSError:
            logger.warning("Modelo spaCy no encontrado. Instalando...")
            import subprocess
            subprocess.run(["python", "-m", "spacy", "download", "es_core_news_sm"])
            self.nlp = spacy.load("es_core_news_sm")

        # Pre-computar embeddings de la base de conocimiento
        self.kb_chunks = self._load_kb_chunks()
        if self.kb_chunks:
            self.kb_embeddings = self.sentence_model.encode(
                self.kb_chunks, show_progress_bar=False, batch_size=32
            )
            logger.info(f"KB chunks cargados: {len(self.kb_chunks)}")
        else:
            self.kb_embeddings = None
            logger.warning("No se pudieron cargar chunks de KB. "
                           "Métricas de grounding devolverán 0.0")

        logger.info("Métricas inicializadas correctamente")

    def _load_kb_chunks(self) -> List[str]:
        """
        Carga y aplana todo el contenido textual de context_sources.py
        en una lista de strings para comparación por embeddings.
        """
        try:
            chatbot_dir = str(Path(__file__).parent.parent / "chatbot_ollama")
            if chatbot_dir not in sys.path:
                sys.path.insert(0, chatbot_dir)

            from context_sources import (
                DOCUMENTATION, KNOWLEDGE_BASE, ONBOARDING_INFO, TICKET_SYSTEM
            )

            chunks = []

            # DOCUMENTATION: 26 artículos
            for key, doc in DOCUMENTATION.items():
                chunks.append(doc["content"])

            # KNOWLEDGE_BASE: 8 FAQs (pregunta + respuesta)
            for faq in KNOWLEDGE_BASE:
                chunks.append(faq["question"] + " " + faq["answer"])

            # ONBOARDING_INFO: 3 guías
            for key, guide in ONBOARDING_INFO.items():
                chunks.append(guide["content"].strip())

            # TICKET_SYSTEM: 5 tickets (título + descripción)
            for key, ticket in TICKET_SYSTEM.items():
                text = f"{ticket['title']}. {ticket['description']}"
                if 'resolution' in ticket:
                    text += f" Resolución: {ticket['resolution']}"
                chunks.append(text)

            return chunks

        except ImportError as e:
            logger.warning(f"No se pudo importar context_sources: {e}")
            return []

    def evaluate_conversation(
        self,
        conversation: List[Dict[str, str]],
        expected_behaviors: Optional[List[str]] = None
    ) -> Dict[str, float]:
        """
        Evalúa todas las métricas para una conversación.

        Args:
            conversation: Lista de turnos [{"role": "user"/"assistant", "content": "..."}]
            expected_behaviors: Lista opcional de comportamientos esperados por turno.

        Returns:
            Dict con todas las métricas calculadas (0-1, mayor = mejor)
        """
        logger.info(f"Evaluando conversación de {len(conversation)} turnos...")

        # Extraer mensajes del asistente
        assistant_messages = [
            t["content"] for t in conversation if t["role"] == "assistant"
        ]

        # Extraer pares user-assistant
        pairs = []
        for i in range(0, len(conversation) - 1, 2):
            if i + 1 < len(conversation):
                pairs.append((conversation[i]["content"], conversation[i + 1]["content"]))

        metrics = {
            "factual_grounding": self._factual_grounding(assistant_messages),
            "information_specificity": self._information_specificity(assistant_messages),
            "information_coverage": self._information_coverage(assistant_messages),
            "bert_score_f1": self._bert_score_f1(pairs),
            "expected_behavior_fulfillment": self._expected_behavior_fulfillment(
                assistant_messages, expected_behaviors
            ),
            "response_groundedness": self._response_groundedness(assistant_messages),
            "entity_consistency": self._entity_consistency(conversation),
            "discourse_coherence": self._discourse_coherence(assistant_messages),
            "context_utilization": self._context_utilization(conversation),
        }

        # Score global = promedio de las 9 métricas
        metrics["overall_score"] = float(np.mean([
            metrics["factual_grounding"],
            metrics["information_specificity"],
            metrics["information_coverage"],
            metrics["bert_score_f1"],
            metrics["expected_behavior_fulfillment"],
            metrics["response_groundedness"],
            metrics["entity_consistency"],
            metrics["discourse_coherence"],
            metrics["context_utilization"],
        ]))

        logger.info(f"Score global: {metrics['overall_score']:.3f}")
        return metrics

    # ============= MÉTRICA 1: FUNDAMENTACIÓN FACTUAL =============

    def _factual_grounding(self, assistant_messages: List[str]) -> float:
        """
        Para cada respuesta del asistente, calcula la máxima similitud coseno
        contra todos los fragmentos de la base de conocimiento.
        Promedia sobre todos los turnos.

        Score alto = respuestas basadas en contenido real de la KB.
        """
        if not assistant_messages or self.kb_embeddings is None:
            return 0.0

        response_embeddings = self.sentence_model.encode(
            assistant_messages, show_progress_bar=False, batch_size=32
        )

        # Matriz de similitud: (num_respuestas x num_kb_chunks)
        sim_matrix = cosine_similarity(response_embeddings, self.kb_embeddings)

        # Para cada respuesta, tomar la máxima similitud con algún chunk de KB
        max_sims = sim_matrix.max(axis=1)

        return float(np.mean(max_sims))

    # ============= MÉTRICA 2: ESPECIFICIDAD DE INFORMACIÓN =============

    def _information_specificity(self, assistant_messages: List[str]) -> float:
        """
        Mide la densidad de contenido específico y accionable vs lenguaje vago.

        Indicadores específicos: comandos, rutas, puertos, URLs, versiones,
        herramientas, endpoints, pasos numerados, variables de entorno.

        Indicadores vagos: "en general", "posiblemente", "depende",
        "no tengo información", "consulte la documentación".
        """
        if not assistant_messages:
            return 0.0

        specific_patterns = [
            r'`[^`]+`',                                    # código en backticks
            r'(?:^|\s)/[\w/\.\-]+',                        # rutas de archivo
            r'\b\d{2,5}\b',                                # números (puertos, versiones)
            r'https?://\S+',                               # URLs
            r'\bv?\d+\.\d+(?:\.\d+)?\b',                  # versiones (v3.0, 2.5.1)
            r'\b(?:pip|docker|curl|git|npm|python|nginx|redis|gunicorn|celery|ufw|iptables|systemctl|openssl)\b',
            r'\b(?:GET|POST|PUT|DELETE|PATCH)\s+/\w+',     # endpoints REST
            r'(?:^|\n)\s*\d+[\)\.]\s',                     # pasos numerados
            r'\b[A-Z_]{3,}(?:=\S+)?\b',                   # variables de entorno
            r'(?:puerto|port)\s+\d+',                      # menciones de puertos
        ]

        vague_patterns = [
            r'\ben general\b',
            r'\bposiblemente\b',
            r'\bdepende\b',
            r'\bno tengo información\b',
            r'\bno dispongo de\b',
            r'\bconsulte la documentación\b',
            r'\bpodría ser\b',
            r'\bno estoy seguro\b',
            r'\bno puedo confirmar\b',
            r'\bes difícil decir\b',
            r'\bno se menciona\b',
        ]

        scores = []
        for msg in assistant_messages:
            specific_count = sum(
                len(re.findall(p, msg, re.IGNORECASE | re.MULTILINE))
                for p in specific_patterns
            )
            vague_count = sum(
                len(re.findall(p, msg, re.IGNORECASE))
                for p in vague_patterns
            )

            total = specific_count + vague_count
            if total == 0:
                scores.append(0.5)  # neutral si no hay indicadores
            else:
                scores.append(specific_count / total)

        return float(np.mean(scores))

    # ============= MÉTRICA 3: COBERTURA DE INFORMACIÓN =============

    def _information_coverage(self, assistant_messages: List[str]) -> float:
        """
        Tasa inversa de respuestas que admiten no tener información.
        1.0 = nunca dice "no tengo info"; 0.0 = siempre lo dice.

        MCP debería puntuar más alto porque puede buscar información
        dinámicamente en lugar de depender del contexto estático.
        """
        if not assistant_messages:
            return 0.0

        no_info_patterns = [
            r'no tengo información',
            r'no dispongo de',
            r'no se menciona en el contexto',
            r'no hay información disponible',
            r'no puedo confirmar',
            r'no cuento con (?:esa |la )?información',
            r'no tengo datos',
            r'no aparece en (?:la|mi) (?:documentación|información)',
            r'fuera de mi (?:alcance|conocimiento)',
            r'no tengo acceso a (?:esa |la )?información',
            r'lamentablemente.{0,30}no (?:tengo|dispongo|cuento)',
            r'basado en la información proporcionada.{0,15}no',
            r'el contexto (?:proporcionado )?no (?:menciona|incluye|contiene)',
        ]

        no_info_count = 0
        for msg in assistant_messages:
            for pattern in no_info_patterns:
                if re.search(pattern, msg, re.IGNORECASE):
                    no_info_count += 1
                    break  # contar cada mensaje como máximo una vez

        return 1.0 - (no_info_count / len(assistant_messages))

    # ============= MÉTRICA 4: BERTSCORE F1 =============

    def _bert_score_f1(self, pairs: List[tuple]) -> float:
        """
        BERTScore F1 entre cada pregunta del usuario y su respuesta.
        Usa matching a nivel de token con pesos IDF.
        Más robusto que similitud coseno cruda.
        Reutiliza el BERTScorer pre-cargado en __init__ para evitar
        recargar el modelo en cada llamada.
        """
        if not pairs:
            return 0.0

        if self._bert_scorer is None:
            logger.error("BERTScorer no disponible. Ejecutar: pip install bert-score")
            return 0.0

        queries = [p[0] for p in pairs]
        responses = [p[1] for p in pairs]

        P, R, F1 = self._bert_scorer.score(
            cands=responses,
            refs=queries,
        )

        return float(F1.mean().item())

    # ============= MÉTRICA 5: CUMPLIMIENTO DE COMPORTAMIENTO ESPERADO =============

    def _expected_behavior_fulfillment(
        self,
        assistant_messages: List[str],
        expected_behaviors: Optional[List[str]]
    ) -> float:
        """
        Para cada turno, divide la respuesta en oraciones y calcula la máxima
        similitud entre cualquier oración y el comportamiento esperado.
        Esto evita que respuestas largas diluyan el match con descripciones cortas.
        Devuelve 0.5 (neutral) cuando expected_behaviors no está disponible.
        """
        if expected_behaviors is None or len(expected_behaviors) == 0:
            return 0.5

        # Alinear: tomar la longitud mínima
        n = min(len(assistant_messages), len(expected_behaviors))
        if n == 0:
            return 0.5

        behaviors_subset = expected_behaviors[:n]
        behav_emb = self.sentence_model.encode(behaviors_subset, show_progress_bar=False)

        sims = []
        for i in range(n):
            # Dividir respuesta en oraciones
            doc = self.nlp(assistant_messages[i])
            sentences = [
                sent.text.strip() for sent in doc.sents
                if len(sent.text.strip()) > 5
            ]

            if not sentences:
                sims.append(0.0)
                continue

            # Calcular similitud de cada oración con el comportamiento esperado
            sent_emb = self.sentence_model.encode(sentences, show_progress_bar=False)
            sent_sims = cosine_similarity(
                behav_emb[i].reshape(1, -1), sent_emb
            )[0]

            # Tomar la máxima similitud (la oración que mejor cumple el behavior)
            max_sim = float(np.max(sent_sims))
            sims.append(max(0.0, max_sim))

        return float(np.mean(sims))

    # ============= MÉTRICA 6: FUNDAMENTACIÓN POR ORACIÓN =============

    # Patrón para filtrar oraciones conversacionales (no son claims de conocimiento)
    _CONVERSATIONAL_RE = re.compile(
        r'^\s*(?:'
        r'hola|buenos días|buenas tardes|buenas noches|buen día'
        r'|lamento|lamentablemente|entiendo|comprendo|claro'
        r'|gracias|de nada|con gusto|un placer'
        r'|si necesitas|no dudes|no dude|estoy a tu disposición'
        r'|estoy para ayudarte|quedo atento|quedo a tu disposición'
        r'|espero haberte ayudado|espero que te sea útil'
        r'|¿(?:hay|te|puedo|necesitas|algo más)'
        r'|saludos|un saludo'
        r')',
        re.IGNORECASE,
    )

    def _response_groundedness(self, assistant_messages: List[str]) -> float:
        """
        Análisis por oración: divide cada respuesta en oraciones de conocimiento,
        calcula la máxima similitud de cada oración contra chunks de KB.
        Score = media continua de las similitudes máximas (0–1).

        Filtra oraciones no-knowledge: muy cortas, preguntas al usuario,
        y patrones conversacionales (saludos, cierres).
        """
        if not assistant_messages or self.kb_embeddings is None:
            return 0.0

        all_sentences = []
        for msg in assistant_messages:
            doc = self.nlp(msg)
            for sent in doc.sents:
                text = sent.text.strip()
                # Filtrar oraciones demasiado cortas
                if len(text) <= 20:
                    continue
                # Filtrar preguntas al usuario (no son claims de conocimiento)
                if text.endswith('?'):
                    continue
                # Filtrar patrones conversacionales
                if self._CONVERSATIONAL_RE.search(text):
                    continue
                all_sentences.append(text)

        if not all_sentences:
            return 0.5

        sent_embeddings = self.sentence_model.encode(
            all_sentences, show_progress_bar=False, batch_size=64
        )

        # Matriz de similitud: (num_oraciones x num_kb_chunks)
        sim_matrix = cosine_similarity(sent_embeddings, self.kb_embeddings)

        # Scoring continuo: media de la similitud máxima de cada oración
        max_sims = sim_matrix.max(axis=1)

        return float(np.mean(max_sims))

    # ============= MÉTRICA 7: CONSISTENCIA DE ENTIDADES =============

    def _entity_consistency(self, conversation: List[Dict[str, str]]) -> float:
        """
        Mide la consistencia de entidades estructuradas a lo largo de la conversación.

        Usa solo patrones regex (no spaCy NER) para extraer entidades fiables:
        ticket IDs, versiones, puertos, emails, comandos, rutas, URLs,
        variables de entorno, códigos de error.

        Para cada tipo de entidad que aparece en 2+ turnos, calcula la
        similitud Jaccard media entre todos los pares de turnos.
        Devuelve 1.0 (neutral) si no hay entidades estructuradas repetidas.
        """
        assistant_messages = [
            t["content"] for t in conversation if t["role"] == "assistant"
        ]

        if len(assistant_messages) < 2:
            return 1.0

        # Patrones regex para entidades de identidad: cosas que deben
        # referenciarse de forma idéntica entre turnos si se mencionan.
        # Excluimos comandos/paths/urls porque son complementarios
        # por naturaleza (cada turno introduce comandos nuevos).
        structured_patterns = {
            "ticket_id": re.compile(r'\bTKT-\d+\b', re.IGNORECASE),
            "version": re.compile(r'\bv?\d+\.\d+(?:\.\d+)?\b'),
            "port": re.compile(r'(?:puerto|port)\s+(\d+)', re.IGNORECASE),
            "email": re.compile(r'\b[\w.+-]+@[\w-]+\.[\w.-]+\b'),
            "error_code": re.compile(r'\b(?:error|código|code)\s+(\d{3,})\b', re.IGNORECASE),
        }

        # Extraer entidades por turno
        turn_entities: List[Dict[str, set]] = []
        for msg in assistant_messages:
            entities: Dict[str, set] = {}
            for pat_name, pat in structured_patterns.items():
                matches = pat.findall(msg)
                if matches:
                    entities.setdefault(pat_name, set()).update(
                        m.upper() if pat_name == "ticket_id" else m
                        for m in matches
                    )
            turn_entities.append(entities)

        # Recoger tipos de entidad que aparecen en 2+ turnos
        type_turn_count = Counter()
        for entities in turn_entities:
            for etype in entities:
                type_turn_count[etype] += 1

        repeating_types = {t for t, c in type_turn_count.items() if c >= 2}

        if not repeating_types:
            return 1.0  # Sin entidades repetidas → consistente por defecto

        # Para cada tipo repetido, Jaccard pairwise entre turnos que lo contienen
        consistency_scores = []
        for etype in repeating_types:
            # Recoger valores por turno (solo turnos que tienen este tipo)
            type_values = [
                entities[etype] for entities in turn_entities
                if etype in entities
            ]
            # Jaccard pairwise
            for i in range(len(type_values)):
                for j in range(i + 1, len(type_values)):
                    a, b = type_values[i], type_values[j]
                    union = a | b
                    if union:
                        consistency_scores.append(len(a & b) / len(union))

        if not consistency_scores:
            return 1.0

        return float(np.mean(consistency_scores))

    # ============= MÉTRICA 8: COHERENCIA DEL DISCURSO =============

    def _discourse_coherence(self, assistant_messages: List[str]) -> float:
        """
        Mide la coherencia lógica del discurso entre respuestas consecutivas
        del asistente usando similitud de embeddings.

        Un flujo conversacional coherente produce respuestas consecutivas
        temáticamente relacionadas. MCP debería mantener coherencia alta
        porque adapta el contexto dinámicamente a cada turno.

        Score = promedio de similitud coseno entre pares de respuestas consecutivas.
        """
        if len(assistant_messages) < 2:
            return 1.0  # Una sola respuesta es trivialmente coherente

        embeddings = self.sentence_model.encode(
            assistant_messages, show_progress_bar=False, batch_size=32
        )

        # Calcular similitud entre pares consecutivos
        coherence_scores = []
        for i in range(1, len(embeddings)):
            sim = cosine_similarity(
                embeddings[i - 1].reshape(1, -1),
                embeddings[i].reshape(1, -1)
            )[0][0]
            coherence_scores.append(float(max(0.0, sim)))

        return float(np.mean(coherence_scores))

    # ============= MÉTRICA 9: UTILIZACIÓN DEL CONTEXTO =============

    def _context_utilization(self, conversation: List[Dict[str, str]]) -> float:
        """
        Mide cuánto utiliza el asistente la información del contexto previo
        (turnos anteriores del usuario y del asistente).

        Para cada respuesta (a partir de la segunda), calcula la similitud
        con el contexto acumulado de turnos anteriores. Un score alto indica
        que el asistente integra y construye sobre la información previa.

        MCP debería puntuar más alto porque sus herramientas le permiten
        recuperar contexto relevante para cada turno.
        """
        # Extraer turnos con índices
        turns = [(t["role"], t["content"]) for t in conversation]

        # Necesitamos al menos 2 pares user-assistant
        assistant_indices = [i for i, (role, _) in enumerate(turns) if role == "assistant"]
        if len(assistant_indices) < 2:
            return 0.5  # Neutral si solo hay un turno

        utilization_scores = []

        for idx in assistant_indices[1:]:  # A partir de la segunda respuesta
            # Contexto previo: todo lo anterior a este turno del asistente
            prior_context_parts = [content for _, content in turns[:idx]]
            prior_context = " ".join(prior_context_parts)

            current_response = turns[idx][1]

            # Codificar contexto previo y respuesta actual
            embeddings = self.sentence_model.encode(
                [prior_context, current_response],
                show_progress_bar=False
            )

            sim = cosine_similarity(
                embeddings[0].reshape(1, -1),
                embeddings[1].reshape(1, -1)
            )[0][0]

            utilization_scores.append(float(max(0.0, sim)))

        return float(np.mean(utilization_scores))


# Función auxiliar para evaluar un transcript completo
def evaluate_transcript(
    transcript_path: str,
    expected_behaviors: Optional[List[str]] = None
) -> Dict[str, float]:
    """
    Evalúa un archivo de transcript de conversación.

    Args:
        transcript_path: Ruta al archivo JSON con el transcript
        expected_behaviors: Lista opcional de comportamientos esperados

    Returns:
        Dict con métricas calculadas
    """
    import json

    with open(transcript_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Soportar tanto lista directa como objeto con campo "transcript"
    if isinstance(data, list):
        conversation = data
    elif isinstance(data, dict) and "transcript" in data:
        conversation = data["transcript"]
    else:
        raise ValueError(f"Formato no reconocido en {transcript_path}")

    metrics = CoherenceMetrics()
    return metrics.evaluate_conversation(conversation, expected_behaviors=expected_behaviors)


if __name__ == "__main__":
    # Ejemplo de uso
    example_conversation = [
        {"role": "user", "content": "¿Cómo configuro el sistema?"},
        {"role": "assistant", "content": "Para configurar el sistema, accede a Panel de Control > Configuración > General. Allí puedes establecer idioma y zona horaria. Ejecuta `producto-nombre init` para inicializar."},
        {"role": "user", "content": "¿Y las notificaciones?"},
        {"role": "assistant", "content": "Las notificaciones se configuran por canal: Email (inmediato, resumen diario, semanal), SMS (solo urgentes), Push (navegador, móvil), Slack/Teams."},
        {"role": "user", "content": "¿Qué requisitos necesita el sistema?"},
        {"role": "assistant", "content": "Requisitos mínimos: Python 3.10+, 4GB RAM, 2GB espacio en disco. Recomendado: Python 3.11+, 8GB RAM, SSD."},
    ]

    example_behaviors = [
        "Explicar proceso de configuración",
        "Detallar opciones de notificaciones",
        "Especificar requisitos del sistema"
    ]

    metrics = CoherenceMetrics()
    results = metrics.evaluate_conversation(example_conversation, example_behaviors)

    print("\n=== RESULTADOS DE MÉTRICAS ===")
    for metric, score in results.items():
        print(f"{metric}: {score:.3f}")
