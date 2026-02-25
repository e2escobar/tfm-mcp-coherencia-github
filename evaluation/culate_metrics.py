"""
Script para recalcular métricas de TODOS los transcripts existentes
"""
import json
import hashlib
import pandas as pd
import numpy as np
from pathlib import Path
import sys
import re
import logging
import argparse

# Añadir el directorio padre al path
sys.path.insert(0, str(Path(__file__).parent.parent))

from evaluation.metrics import CoherenceMetrics

logging.basicConfig(level=logging.INFO)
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

def load_all_transcripts(results_dir: Path, start: int = None, end: int = None):
    """Carga todos los archivos de transcripts, opcionalmente filtrados por rango"""
    transcripts = {"mcp": [], "baseline": []}

    # Buscar todos los archivos de transcripts
    transcript_files = sorted(results_dir.glob("*_transcript.json"))

    # Filtrar por rango numérico si se especifica
    if start is not None or end is not None:
        filtered = []
        for fp in transcript_files:
            m = re.search(r'(\d{4})', fp.name)
            if m:
                num = int(m.group(1))
                if (start is None or num >= start) and (end is None or num <= end):
                    filtered.append(fp)
        transcript_files = filtered

    logger.info(f"📂 Encontrados {len(transcript_files)} archivos de transcripts")

    for file_path in transcript_files:
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # Determinar el tipo de sistema
            system_type = data.get('system_type', '')

            if system_type in ['mcp', 'baseline']:
                transcripts[system_type].append(data)
            else:
                logger.warning(f"⚠️ Tipo de sistema desconocido en {file_path.name}: {system_type}")

        except Exception as e:
            logger.error(f"❌ Error cargando {file_path.name}: {str(e)}")

    logger.info(f"✅ Cargados: {len(transcripts['mcp'])} MCP, {len(transcripts['baseline'])} Baseline")

    return transcripts

def _transcript_hash(transcript_data: dict) -> str:
    """Genera un hash del contenido del transcript para invalidar cache si cambia."""
    content = json.dumps(transcript_data.get('transcript', []), sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(content.encode()).hexdigest()[:16]


def _load_metrics_cache(cache_path: Path) -> dict:
    """Carga la cache de métricas desde disco."""
    if cache_path.exists():
        with open(cache_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def _save_metrics_cache(cache_path: Path, cache: dict):
    """Guarda la cache de métricas a disco."""
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    with open(cache_path, 'w', encoding='utf-8') as f:
        json.dump(cache, f, ensure_ascii=False, indent=2)


def calculate_all_metrics(transcripts, evaluator, eb_lookup=None, force=False, cache_dir=None):
    """Calcula métricas para todos los transcripts, con cache en disco."""
    if eb_lookup is None:
        eb_lookup = {}
    all_metrics = []

    # Cache en disco
    cache_path = (cache_dir or Path(__file__).parent.parent / "experimentos" / "resultados_gemini") / ".metrics_cache.json"
    cache = {} if force else _load_metrics_cache(cache_path)
    hits, misses = 0, 0

    for system_type in ["mcp", "baseline"]:
        logger.info(f"\n📊 Calculando métricas para sistema: {system_type.upper()}")

        for idx, transcript_data in enumerate(transcripts[system_type], 1):
            try:
                conversation_id = transcript_data.get('conversation_id', f'unknown_{idx}')
                transcript = transcript_data.get('transcript', [])

                if not transcript:
                    logger.warning(f"⚠️ Transcript vacío para {conversation_id}")
                    continue

                # Cache key = conversation_id + system + content hash
                content_hash = _transcript_hash(transcript_data)
                cache_key = f"{conversation_id}_{system_type}_{content_hash}"

                if cache_key in cache:
                    all_metrics.append(cache[cache_key])
                    hits += 1
                    logger.info(f"  ⚡ {conversation_id}: cached (score={cache[cache_key].get('overall_score', 0):.3f})")
                    continue

                # Calcular métricas
                misses += 1
                expected_behaviors = eb_lookup.get(conversation_id, None)
                metrics = evaluator.evaluate_conversation(
                    transcript, expected_behaviors=expected_behaviors
                )

                # Añadir metadatos
                metrics_entry = {
                    'conversation_id': conversation_id,
                    'system': system_type,
                    'domain': transcript_data.get('domain', 'unknown'),
                    'category': transcript_data.get('category', 'unknown'),
                    **metrics
                }

                all_metrics.append(metrics_entry)
                cache[cache_key] = convert_numpy_types(metrics_entry)

                logger.info(f"  ✅ {conversation_id}: score={metrics.get('overall_score', 0):.3f}")

            except Exception as e:
                logger.error(f"  ❌ Error en {conversation_id}: {str(e)}")

    # Guardar cache actualizada
    _save_metrics_cache(cache_path, cache)
    logger.info(f"\n💾 Cache: {hits} hits, {misses} computed, {len(cache)} total entries")

    return all_metrics

def main():
    """Función principal"""
    parser = argparse.ArgumentParser()
    parser.add_argument('--start', type=int, default=None, help='Conv number start (e.g. 96)')
    parser.add_argument('--end', type=int, default=None, help='Conv number end (e.g. 141)')
    parser.add_argument('--force', action='store_true', help='Ignore cache, recalculate all metrics')
    args = parser.parse_args()

    results_dir = Path(__file__).parent.parent / "experimentos" / "resultados_gemini"

    logger.info("="*60)
    logger.info("RECALCULANDO MÉTRICAS PARA TODOS LOS TRANSCRIPTS")
    if args.start or args.end:
        logger.info(f"  Rango: {args.start or '???'} - {args.end or '???'}")
    logger.info("="*60)

    # Cargar transcripts
    transcripts = load_all_transcripts(results_dir, start=args.start, end=args.end)

    # Verificar que hay datos
    total_transcripts = len(transcripts['mcp']) + len(transcripts['baseline'])
    if total_transcripts == 0:
        logger.error("❌ No se encontraron transcripts para procesar")
        return

    # Inicializar evaluador
    logger.info("\n🔧 Inicializando evaluador de métricas...")
    evaluator = CoherenceMetrics()

    # Cargar expected_behaviors desde gemini_conversations.json
    conversations_file = Path(__file__).parent.parent / "experimentos" / "datos" / "gemini_conversations.json"
    eb_lookup = {}
    if conversations_file.exists():
        with open(conversations_file, 'r', encoding='utf-8') as f:
            conv_specs = json.load(f)
        eb_lookup = {
            c["id"]: c["expected_behaviors"]
            for c in conv_specs
            if "expected_behaviors" in c
        }
        logger.info(f"📋 Expected behaviors cargados para {len(eb_lookup)} conversaciones")
    else:
        logger.warning(f"⚠️ No se encontró {conversations_file}")

    # Calcular métricas
    all_metrics = calculate_all_metrics(transcripts, evaluator, eb_lookup, force=args.force)

    # Guardar resultados (merge con existentes si hay rango)
    logger.info("\n💾 Guardando resultados...")

    metrics_json = results_dir / "metrics_comparison.json"
    metrics_csv = results_dir / "metrics_comparison.csv"

    # Si es un rango parcial, merge con resultados previos
    if (args.start or args.end) and metrics_json.exists():
        with open(metrics_json, 'r', encoding='utf-8') as f:
            existing = json.load(f)
        # Reemplazar las conversaciones recalculadas, mantener el resto
        new_ids = {m['conversation_id'] + m['system'] for m in all_metrics}
        merged = [m for m in existing if m['conversation_id'] + m['system'] not in new_ids]
        merged.extend(all_metrics)
        all_metrics = merged
        logger.info(f"  🔄 Merged: {len(all_metrics)} total ({len(new_ids)} recalculados)")

    # JSON
    metrics_clean = convert_numpy_types(all_metrics)
    with open(metrics_json, 'w', encoding='utf-8') as f:
        json.dump(metrics_clean, f, ensure_ascii=False, indent=2)
    logger.info(f"  ✅ JSON guardado: {metrics_json}")

    # CSV
    df = pd.DataFrame(all_metrics)
    df.to_csv(metrics_csv, index=False)
    logger.info(f"  ✅ CSV guardado: {metrics_csv}")

    # Mostrar estadísticas
    logger.info("\n" + "="*60)
    logger.info("ESTADÍSTICAS")
    logger.info("="*60)
    logger.info(f"Total de conversaciones evaluadas: {len(all_metrics)}")
    logger.info(f"  - MCP: {len([m for m in all_metrics if m['system'] == 'mcp'])}")
    logger.info(f"  - Baseline: {len([m for m in all_metrics if m['system'] == 'baseline'])}")

    logger.info("\n📊 Coherencia promedio:")
    logger.info(f"  - MCP: {df[df['system']=='mcp']['overall_score'].mean():.4f}")
    logger.info(f"  - Baseline: {df[df['system']=='baseline']['overall_score'].mean():.4f}")

    logger.info("\n✅ ¡Listo! Ahora ejecuta el análisis estadístico:")
    logger.info("   python statistical_analysis.py")

if __name__ == "__main__":
    main()
