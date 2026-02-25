"""
Framework experimental con manejo robusto de errores y reintentos automáticos
"""
import json
import requests
import time
import logging
from typing import List, Dict, Any, Optional
from pathlib import Path
import pandas as pd
import numpy as np
from datetime import datetime
from requests.adapters import HTTPAdapter
from requests.packages.urllib3.util.retry import Retry

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def convert_numpy_types(obj):
    """Convierte tipos numpy a tipos nativos de Python para JSON serialization"""
    if isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {key: convert_numpy_types(value) for key, value in obj.items()}
    elif isinstance(obj, list):
        return [convert_numpy_types(item) for item in obj]
    else:
        return obj


class RobustExperimentFramework:
    """
    Framework experimental con:
    - Reintentos automáticos
    - Manejo robusto de errores
    - Delays configurables
    - Logs detallados
    """

    def __init__(
        self,
        mcp_api_url: str = "http://localhost:8000",
        baseline_api_url: str = "http://localhost:8001",
        max_retries: int = 3,
        retry_delay: int = 5,
        request_timeout: int = 300
    ):
        """
        Inicializa el framework

        Args:
            mcp_api_url: URL de la API del chatbot MCP
            baseline_api_url: URL de la API del chatbot baseline
            max_retries: Número máximo de reintentos por request
            retry_delay: Segundos entre reintentos
            request_timeout: Timeout en segundos para requests
        """
        self.mcp_api = mcp_api_url
        self.baseline_api = baseline_api_url
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.request_timeout = request_timeout

        # Importar métricas solo si es necesario
        try:
            from metrics import CoherenceMetrics
            self.metrics_evaluator = CoherenceMetrics()
        except ImportError:
            logger.warning("No se pudo cargar CoherenceMetrics, métricas no estarán disponibles")
            self.metrics_evaluator = None

        # Crear sesión con reintentos automáticos
        self.session = self._create_session_with_retries()

    def _create_session_with_retries(self):
        """Crea sesión de requests con estrategia de reintentos"""
        session = requests.Session()

        retry_strategy = Retry(
            total=3,  # Reintentos para errores de conexión
            connect=3,  # Reintentar conexiones fallidas
            read=0,  # NO reintentar read timeouts (lo maneja _safe_request)
            backoff_factor=1,  # Espera exponencial: 1s, 2s, 4s
            status_forcelist=[500, 502, 503, 504],  # Códigos de error a reintentar
            allowed_methods=["HEAD", "GET", "PUT", "DELETE", "OPTIONS", "TRACE", "POST"]
        )

        adapter = HTTPAdapter(max_retries=retry_strategy)
        session.mount("http://", adapter)
        session.mount("https://", adapter)

        return session

    def check_conversation_exists(self, conversation_id: str, system_type: str, output_dir: Path) -> bool:
        """Verifica si una conversación ya fue ejecutada"""
        transcript_file = output_dir / f"{conversation_id}_{system_type}_transcript.json"
        return transcript_file.exists()

    def _safe_request(self, method: str, url: str, **kwargs) -> Optional[requests.Response]:
        """
        Hace un request con reintentos y manejo de errores

        Args:
            method: Método HTTP (GET, POST, etc.)
            url: URL del endpoint
            **kwargs: Argumentos adicionales para requests

        Returns:
            Response object o None si falla después de todos los reintentos
        """
        for attempt in range(self.max_retries):
            try:
                response = self.session.request(
                    method=method,
                    url=url,
                    timeout=self.request_timeout,
                    **kwargs
                )

                # Si es 2xx, retornar exitosamente
                if 200 <= response.status_code < 300:
                    return response

                # Si es error del servidor (5xx), reintentar
                if 500 <= response.status_code < 600:
                    logger.warning(
                        f"⚠️  Error {response.status_code} en intento {attempt + 1}/{self.max_retries}: {url}"
                    )
                    if attempt < self.max_retries - 1:
                        logger.info(f"   Esperando {self.retry_delay}s antes de reintentar...")
                        time.sleep(self.retry_delay)
                        continue

                # Otros códigos de error (4xx), no reintentar
                logger.error(f"❌ Error {response.status_code}: {response.text[:200]}")
                return None

            except requests.exceptions.Timeout:
                logger.warning(f"⏱️  Timeout en intento {attempt + 1}/{self.max_retries}: {url}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return None

            except requests.exceptions.ConnectionError as e:
                logger.warning(f"🔌 Error de conexión en intento {attempt + 1}/{self.max_retries}: {str(e)}")
                if attempt < self.max_retries - 1:
                    time.sleep(self.retry_delay)
                    continue
                return None

            except Exception as e:
                logger.error(f"❌ Error inesperado: {str(e)}")
                return None

        logger.error(f"❌ Falló después de {self.max_retries} intentos: {url}")
        return None

    def run_single_conversation(
        self,
        conversation_spec: Dict[str, Any],
        system_type: str = "mcp",
        skip_if_exists: bool = True,
        output_dir: Path = None,
        delay_between_turns: float = 1.0
    ) -> Dict[str, Any]:
        """
        Ejecuta una conversación con manejo robusto de errores

        Args:
            conversation_spec: Especificación de la conversación
            system_type: "mcp" o "baseline"
            skip_if_exists: Si True, salta conversaciones ya completadas
            output_dir: Directorio para verificar existencia
            delay_between_turns: Segundos de pausa entre turnos

        Returns:
            Dict con transcript y metadatos
        """
        # Verificar si ya existe
        if skip_if_exists and output_dir:
            if self.check_conversation_exists(conversation_spec['id'], system_type, output_dir):
                logger.info(f"⏭️  Saltando {conversation_spec['id']} ({system_type}) - ya existe")
                transcript_file = output_dir / f"{conversation_spec['id']}_{system_type}_transcript.json"
                with open(transcript_file, 'r', encoding='utf-8') as f:
                    return json.load(f)

        api_url = self.mcp_api if system_type == "mcp" else self.baseline_api

        logger.info(f"🔄 Ejecutando {conversation_spec['id']} en {system_type.upper()}")

        # Iniciar conversación
        response = self._safe_request(
            "POST",
            f"{api_url}/conversation/start",
            json={"conversation_id": f"{conversation_spec['id']}_{system_type}"}
        )

        if not response:
            logger.error(f"❌ No se pudo iniciar conversación {conversation_spec['id']}")
            return {
                "conversation_id": conversation_spec['id'],
                "system_type": system_type,
                "error": "Failed to start conversation",
                "transcript": []
            }

        try:
            conv_data = response.json()
            conversation_id = conv_data["conversation_id"]
        except Exception as e:
            logger.error(f"❌ Error parseando respuesta: {str(e)}")
            return {
                "conversation_id": conversation_spec['id'],
                "system_type": system_type,
                "error": f"Parse error: {str(e)}",
                "transcript": []
            }

        # Ejecutar turnos
        transcript = []
        user_queries = conversation_spec["user_queries"]
        errors_in_conversation = 0
        max_errors_allowed = 3  # Máximo de errores consecutivos antes de abortar

        for query_idx, query in enumerate(user_queries):
            logger.info(f"  Turno {query_idx + 1}/{len(user_queries)}")

            # Agregar mensaje del usuario
            transcript.append({
                "role": "user",
                "content": query,
                "turn_number": query_idx + 1
            })

            # Obtener respuesta del asistente
            response = self._safe_request(
                "POST",
                f"{api_url}/conversation/message",
                json={
                    "conversation_id": conversation_id,
                    "message": query
                }
            )

            if not response:
                logger.error(f"❌ Error en turno {query_idx + 1}")
                errors_in_conversation += 1

                transcript.append({
                    "role": "assistant",
                    "content": "[ERROR: No se pudo obtener respuesta del servidor]",
                    "turn_number": query_idx + 1,
                    "error": True
                })

                # Si demasiados errores, abortar conversación
                if errors_in_conversation >= max_errors_allowed:
                    logger.error(f"❌ Abortando conversación {conversation_spec['id']} - demasiados errores")
                    break

                # Esperar más tiempo antes del siguiente turno
                time.sleep(delay_between_turns * 2)
                continue

            try:
                result = response.json()
                transcript.append({
                    "role": "assistant",
                    "content": result.get("response", "[ERROR: Respuesta vacía]"),
                    "turn_number": query_idx + 1
                })
                errors_in_conversation = 0  # Reset contador de errores

            except Exception as e:
                logger.error(f"❌ Error parseando respuesta turno {query_idx + 1}: {str(e)}")
                transcript.append({
                    "role": "assistant",
                    "content": f"[ERROR: {str(e)}]",
                    "turn_number": query_idx + 1,
                    "error": True
                })
                errors_in_conversation += 1

            # Pausa entre turnos
            time.sleep(delay_between_turns)

        # Clean up server-side state and flush Ollama cache
        try:
            self._safe_request(
                "POST",
                f"{api_url}/conversation/end",
                json={"conversation_id": conversation_id}
            )
            logger.info(f"🧹 Contexto limpiado para {conversation_id}")
        except Exception as e:
            logger.warning(f"⚠️  No se pudo limpiar contexto: {e}")

        logger.info(f"✅ Conversación completada: {len(transcript)} turnos")

        return {
            "conversation_id": conversation_spec["id"],
            "system_type": system_type,
            "domain": conversation_spec["domain"],
            "category": conversation_spec["category"],
            "description": conversation_spec["description"],
            "transcript": transcript,
            "total_turns": len(transcript) // 2,
            "errors_count": errors_in_conversation,
            "timestamp": datetime.now().isoformat()
        }

    def run_experiment_batch(
        self,
        conversations_file: str,
        output_dir: str = "../experimentos/resultados",
        start_from: int = 1,
        end_at: Optional[int] = None,
        skip_completed: bool = True,
        delay_between_turns: float = 1.0,
        delay_between_conversations: float = 3.0,
        system_type_filter: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Ejecuta batch de experimentos con manejo robusto

        Args:
            conversations_file: Path al archivo JSON con conversaciones
            output_dir: Directorio para guardar resultados
            start_from: Número de conversación desde donde empezar (1-indexed)
            end_at: Número de conversación donde terminar (None = todas)
            skip_completed: Si True, salta conversaciones ya completadas
            delay_between_turns: Segundos entre turnos de una conversación
            delay_between_conversations: Segundos entre conversaciones
            system_type_filter: If set ("mcp" or "baseline"), only run that system

        Returns:
            Dict con resumen de resultados
        """
        # Cargar conversaciones
        with open(conversations_file, 'r', encoding='utf-8') as f:
            all_conversations = json.load(f)

        # Filtrar rango
        start_idx = start_from - 1
        end_idx = end_at if end_at else len(all_conversations)
        conversations = all_conversations[start_idx:end_idx]

        logger.info(f"\n{'='*60}")
        logger.info(f"CONFIGURACIÓN DE EXPERIMENTO ROBUSTO")
        logger.info(f"{'='*60}")
        logger.info(f"Total conversaciones: {len(all_conversations)}")
        logger.info(f"Rango: {start_from} a {end_idx}")
        logger.info(f"A ejecutar: {len(conversations)}")
        logger.info(f"Reintentos máximos: {self.max_retries}")
        logger.info(f"Timeout requests: {self.request_timeout}s")
        logger.info(f"Delay entre turnos: {delay_between_turns}s")
        logger.info(f"{'='*60}\n")

        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)

        results = {"mcp": [], "baseline": []}
        completed = 0
        skipped = 0
        errors = 0

        # Ejecutar experimentos
        for idx, conv_spec in enumerate(conversations, start=start_from):
            logger.info(f"\n{'='*60}")
            logger.info(f"Conversación {idx}/{len(all_conversations)}: {conv_spec['id']}")
            logger.info(f"{'='*60}")

            # Determine which systems to run
            systems_to_run = [system_type_filter] if system_type_filter else ["mcp", "baseline"]

            for sys_type in systems_to_run:
                result = self.run_single_conversation(
                    conv_spec,
                    sys_type,
                    skip_if_exists=skip_completed,
                    output_dir=output_path,
                    delay_between_turns=delay_between_turns
                )
                results[sys_type].append(result)

                if "error" in result and result.get("error"):
                    errors += 1
                elif skip_completed and self.check_conversation_exists(conv_spec['id'], sys_type, output_path):
                    skipped += 1
                else:
                    completed += 1

                # Guardar transcript
                transcript_file = output_path / f"{conv_spec['id']}_{sys_type}_transcript.json"
                with open(transcript_file, 'w', encoding='utf-8') as f:
                    json.dump(result, f, ensure_ascii=False, indent=2)

                if len(systems_to_run) > 1:
                    time.sleep(delay_between_conversations / 2)

            # Progreso
            num_systems = 1 if system_type_filter else 2
            logger.info(f"\n📊 Progreso: {(idx - start_from + 1) * num_systems}/{len(conversations)*num_systems}")
            logger.info(f"   ✅ Nuevas: {completed} | ⏭️  Saltadas: {skipped} | ❌ Errores: {errors}")

            time.sleep(delay_between_conversations)

        logger.info("\n" + "="*60)
        logger.info("EXPERIMENTOS COMPLETADOS")
        logger.info("="*60)

        # Evaluar métricas si es posible
        if self.metrics_evaluator:
            logger.info("\n📊 Calculando métricas...")
            try:
                metrics_results = self._evaluate_all_transcripts(results, all_conversations)

                # Merge with existing metrics from previous runs
                metrics_file = output_path / "metrics_comparison.json"
                if metrics_file.exists():
                    try:
                        with open(metrics_file, 'r', encoding='utf-8') as f:
                            existing_metrics = json.load(f)
                        # Build lookup of existing entries by conversation_id
                        for system_type in ["mcp", "baseline"]:
                            existing_by_id = {
                                m["conversation_id"]: m
                                for m in existing_metrics.get(system_type, [])
                            }
                            # Update with new results (overwrite if same id)
                            for new_m in metrics_results.get(system_type, []):
                                existing_by_id[new_m["conversation_id"]] = new_m
                            metrics_results[system_type] = list(existing_by_id.values())
                        logger.info(f"   Métricas combinadas: {len(metrics_results.get('mcp', []))} MCP, "
                                    f"{len(metrics_results.get('baseline', []))} baseline")
                    except (json.JSONDecodeError, KeyError) as e:
                        logger.warning(f"⚠️  No se pudo leer métricas existentes, se sobreescribirán: {e}")

                # Guardar métricas (convertir tipos numpy a tipos nativos)
                metrics_clean = convert_numpy_types(metrics_results)
                with open(metrics_file, 'w', encoding='utf-8') as f:
                    json.dump(metrics_clean, f, ensure_ascii=False, indent=2)

                df = self._create_metrics_dataframe(metrics_results)
                df.to_csv(output_path / "metrics_comparison.csv", index=False)
            except Exception as e:
                logger.error(f"Error calculando métricas: {str(e)}")

        return {
            "total_conversations": len(conversations),
            "completed": completed,
            "skipped": skipped,
            "errors": errors,
            "results": results,
            "output_dir": str(output_dir)
        }

    def _evaluate_all_transcripts(
        self,
        results: Dict[str, List],
        conversation_specs: Optional[List[Dict]] = None
    ) -> Dict[str, Any]:
        """Evalúa métricas para todos los transcripts"""
        # Construir lookup de expected_behaviors por conversation_id
        eb_lookup = {}
        if conversation_specs:
            for spec in conversation_specs:
                if "expected_behaviors" in spec:
                    eb_lookup[spec["id"]] = spec["expected_behaviors"]

        metrics_results = {"mcp": [], "baseline": []}

        for system_type in ["mcp", "baseline"]:
            for conv_result in results[system_type]:
                if "transcript" in conv_result and conv_result["transcript"]:
                    try:
                        conv_id = conv_result["conversation_id"]
                        expected_behaviors = eb_lookup.get(conv_id, None)

                        metrics = self.metrics_evaluator.evaluate_conversation(
                            conv_result["transcript"],
                            expected_behaviors=expected_behaviors
                        )
                        metrics_results[system_type].append({
                            "conversation_id": conv_id,
                            "domain": conv_result["domain"],
                            "category": conv_result["category"],
                            **metrics
                        })
                    except Exception as e:
                        logger.error(f"Error evaluando {conv_result['conversation_id']}: {str(e)}")

        return metrics_results

    def _create_metrics_dataframe(self, metrics_results: Dict[str, Any]) -> pd.DataFrame:
        """Crea DataFrame con resultados de métricas"""
        rows = []
        for system_type in ["mcp", "baseline"]:
            for conv_metrics in metrics_results[system_type]:
                row = {
                    "conversation_id": conv_metrics["conversation_id"],
                    "system": system_type,
                    "domain": conv_metrics["domain"],
                    "category": conv_metrics["category"],
                    **{k: v for k, v in conv_metrics.items()
                       if k not in ["conversation_id", "domain", "category"]}
                }
                rows.append(row)
        return pd.DataFrame(rows)


def main():
    """Función principal"""
    import argparse

    parser = argparse.ArgumentParser(description="Framework experimental robusto")
    parser.add_argument("--conversations", type=str,
                       default="../experimentos/datos/all_conversations.json")
    parser.add_argument("--output", type=str,
                       default="../experimentos/resultados")
    parser.add_argument("--start-from", type=int, default=1)
    parser.add_argument("--end-at", type=int, default=None)
    parser.add_argument("--skip-completed", action="store_true", default=True)
    parser.add_argument("--no-skip", action="store_true")
    parser.add_argument("--max-retries", type=int, default=3,
                       help="Reintentos máximos por request")
    parser.add_argument("--retry-delay", type=int, default=5,
                       help="Segundos entre reintentos")
    parser.add_argument("--timeout", type=int, default=300,
                       help="Timeout en segundos para requests")
    parser.add_argument("--delay-turns", type=float, default=1.0,
                       help="Segundos entre turnos")
    parser.add_argument("--delay-conversations", type=float, default=3.0,
                       help="Segundos entre conversaciones")
    parser.add_argument("--mcp-url", type=str, default="http://localhost:8000",
                       help="URL de la API del chatbot MCP (default: http://localhost:8000)")
    parser.add_argument("--baseline-url", type=str, default="http://localhost:8001",
                       help="URL de la API del chatbot Baseline (default: http://localhost:8001)")
    parser.add_argument("--system-type", type=str, default=None, choices=["mcp", "baseline"],
                       help="Run only one system type (default: both)")

    args = parser.parse_args()

    framework = RobustExperimentFramework(
        mcp_api_url=args.mcp_url,
        baseline_api_url=args.baseline_url,
        max_retries=args.max_retries,
        retry_delay=args.retry_delay,
        request_timeout=args.timeout
    )

    results = framework.run_experiment_batch(
        conversations_file=args.conversations,
        output_dir=args.output,
        start_from=args.start_from,
        end_at=args.end_at,
        skip_completed=not args.no_skip,
        delay_between_turns=args.delay_turns,
        delay_between_conversations=args.delay_conversations,
        system_type_filter=args.system_type
    )

    print("\n" + "="*60)
    print("RESUMEN FINAL")
    print("="*60)
    print(f"✅ Nuevas: {results['completed']}")
    print(f"⏭️  Saltadas: {results['skipped']}")
    print(f"❌ Errores: {results['errors']}")
    print(f"\nResultados en: {results['output_dir']}")


if __name__ == "__main__":
    main()
