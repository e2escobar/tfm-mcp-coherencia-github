/**
 * Fuentes de información expandidas para MCP
 * Datos fragmentados para simular búsqueda dinámica vs contexto estático
 */

export interface DocumentEntry {
  topic: string;
  category: string;
  content: string;
  keywords: string[];
}

export interface KnowledgeBaseEntry {
  id: string;
  question: string;
  category: string;
  answer: string;
  keywords: string[];
  views: number;
  helpful_votes: number;
}

export interface TicketEntry {
  id: string;
  title: string;
  status: string;
  priority: string;
  assigned_to: string;
  created_at: string;
  updated_at: string;
  description: string;
  tags: string[];
  comments: number;
  sla_status: string;
  resolution?: string;
  related_tickets?: string[];
}

export interface OnboardingEntry {
  title: string;
  content: string;
  keywords: string[];
}

// === DOCUMENTACIÓN TÉCNICA EXPANDIDA ===

export const DOCUMENTATION: Record<string, DocumentEntry> = {
  // Configuración General
  config_general_basico: {
    topic: "Configuración General Básica",
    category: "configuration",
    content:
      "Para acceder a la configuración general: 1) Inicia sesión como administrador, 2) Navega a Panel de Control > Configuración > General. Aquí encontrarás las opciones de idioma (soportamos 15 idiomas), zona horaria (UTC, local, personalizada) y formato de fecha/hora.",
    keywords: ["configuración", "general", "idioma", "zona horaria"],
  },

  config_general_notificaciones: {
    topic: "Configuración de Notificaciones",
    category: "configuration",
    content:
      "Sistema de notificaciones configurable por canal: Email (inmediato, resumen diario, semanal), SMS (solo urgentes), Push (navegador, móvil), Slack/Teams (integración empresarial). Configuración granular por tipo de evento: tickets, métricas, alertas de sistema, actualizaciones.",
    keywords: [
      "notificaciones",
      "email",
      "sms",
      "alertas",
      "configuración",
    ],
  },

  config_general_permisos: {
    topic: "Sistema de Permisos y Roles",
    category: "configuration",
    content:
      "Roles predefinidos: Admin (acceso completo), Manager (gestión de equipos), Agent (operación básica), Viewer (solo lectura). Permisos personalizables: crear/editar/eliminar tickets, acceso a reportes, configuración de sistema, gestión de usuarios. Implementa RBAC (Role-Based Access Control).",
    keywords: [
      "permisos",
      "roles",
      "admin",
      "seguridad",
      "rbac",
      "configuración",
    ],
  },

  config_general_personalizacion: {
    topic: "Personalización de Interfaz",
    category: "configuration",
    content:
      "Opciones de personalización: Temas (claro, oscuro, alto contraste), layout (compacto, cómodo, espacioso), panel lateral (fijo, colapsable, oculto), widgets configurables. Configuración por usuario y por organización.",
    keywords: [
      "personalización",
      "tema",
      "interfaz",
      "layout",
      "configuración",
    ],
  },

  // Instalación y Setup
  install_requisitos_sistema: {
    topic: "Requisitos del Sistema",
    category: "installation",
    content:
      "Requisitos mínimos: Python 3.10+, 4GB RAM, 2GB espacio en disco, SO (Linux, macOS, Windows 10+). Requisitos recomendados: Python 3.11+, 8GB RAM, 5GB espacio, SSD para mejor performance. Bases de datos soportadas: PostgreSQL 12+, MySQL 8+, SQLite (dev only).",
    keywords: [
      "requisitos",
      "python",
      "sistema",
      "instalación",
      "ram",
      "disco",
    ],
  },

  install_pasos_basicos: {
    topic: "Instalación Básica",
    category: "installation",
    content:
      "Pasos de instalación: 1) pip install producto-nombre, 2) producto-nombre init (crea configuración), 3) producto-nombre db migrate (configura base de datos), 4) producto-nombre runserver (inicia servidor). Tiempo estimado: 10-15 minutos.",
    keywords: ["instalación", "pip", "install", "setup", "pasos"],
  },

  install_variables_entorno: {
    topic: "Configuración de Variables de Entorno",
    category: "installation",
    content:
      "Variables requeridas: DATABASE_URL (conexión a BD), SECRET_KEY (seguridad), ALLOWED_HOSTS (dominios permitidos). Variables opcionales: EMAIL_HOST, EMAIL_PORT, REDIS_URL (caché), CELERY_BROKER_URL (tareas asíncronas), DEBUG (dev only).",
    keywords: [
      "variables de entorno",
      "env",
      "configuración",
      "database",
      "instalación",
    ],
  },

  install_docker: {
    topic: "Instalación con Docker",
    category: "installation",
    content:
      "Instalación containerizada: 1) docker pull producto/app:latest, 2) docker-compose up -d (inicia todos los servicios), 3) docker exec producto python manage.py migrate. Incluye: app, postgresql, redis, nginx. Volúmenes para persistencia de datos.",
    keywords: ["docker", "container", "instalación", "compose"],
  },

  install_produccion: {
    topic: "Despliegue en Producción",
    category: "installation",
    content:
      "Configuración para producción: DEBUG=False, SECRET_KEY único, HTTPS obligatorio, base de datos externa (no SQLite), servidor WSGI (Gunicorn/uWSGI), proxy inverso (Nginx/Apache), caché (Redis/Memcached), monitoreo (Sentry/DataDog).",
    keywords: [
      "producción",
      "deployment",
      "https",
      "gunicorn",
      "nginx",
      "instalación",
    ],
  },

  // API Documentation
  api_autenticacion: {
    topic: "Autenticación API",
    category: "api",
    content:
      "API REST disponible en https://api.ejemplo.com/v1. Autenticación mediante: 1) API Key (header: Authorization: Bearer <token>), 2) OAuth 2.0 (flows: authorization_code, client_credentials), 3) JWT tokens (expiración configurable). Rate limiting: 1000 req/hora (tier básico), 10000 req/hora (premium).",
    keywords: ["api", "autenticación", "oauth", "jwt", "token", "bearer"],
  },

  api_endpoints_tickets: {
    topic: "API Endpoints - Tickets",
    category: "api",
    content:
      "Endpoints de tickets: GET /tickets (listar), POST /tickets (crear), GET /tickets/{id} (detalle), PATCH /tickets/{id} (actualizar), DELETE /tickets/{id} (eliminar). Filtros: status, priority, assignee, date_range. Paginación: ?page=N&per_page=M. Ordenamiento: ?sort_by=created_at&order=desc",
    keywords: ["api", "tickets", "endpoints", "rest", "get", "post"],
  },

  api_endpoints_usuarios: {
    topic: "API Endpoints - Usuarios",
    category: "api",
    content:
      "Endpoints de usuarios: GET /users (listar), POST /users (crear), GET /users/{id} (perfil), PATCH /users/{id} (actualizar), GET /users/me (usuario actual). Incluye gestión de permisos, roles y equipos. Requiere permisos de admin para la mayoría de operaciones.",
    keywords: ["api", "usuarios", "users", "perfil", "endpoints"],
  },

  api_webhooks: {
    topic: "Webhooks y Eventos",
    category: "api",
    content:
      "Sistema de webhooks para eventos en tiempo real: ticket.created, ticket.updated, ticket.closed, user.created, comment.added. Configuración: POST /webhooks con url y events. Headers incluyen: X-Webhook-Signature (HMAC-SHA256), X-Event-Type. Retry automático 3 veces con exponential backoff.",
    keywords: ["api", "webhooks", "eventos", "real-time", "callbacks"],
  },

  api_rate_limits: {
    topic: "Límites y Quotas API",
    category: "api",
    content:
      "Rate limits por tier: Gratis (100 req/hora), Básico (1000 req/hora), Pro (10000 req/hora), Enterprise (ilimitado). Headers de respuesta: X-RateLimit-Limit, X-RateLimit-Remaining, X-RateLimit-Reset. Error 429 cuando se excede límite. Burst allowance: 20 req/minuto.",
    keywords: ["api", "rate limit", "quotas", "límites", "throttling"],
  },

  // Troubleshooting
  trouble_conexion_red: {
    topic: "Problemas de Conexión a Red",
    category: "troubleshooting",
    content:
      "Error de conexión - Diagnóstico: 1) Verificar firewall (puertos 80, 443, 8000), 2) Comprobar DNS (ping api.ejemplo.com), 3) Revisar proxy/VPN, 4) Verificar certificado SSL (fecha, cadena de confianza). Comando útil: curl -v https://api.ejemplo.com/health. Log: /var/log/producto/network.log",
    keywords: [
      "conexión",
      "red",
      "firewall",
      "troubleshooting",
      "network",
      "dns",
    ],
  },

  trouble_performance: {
    topic: "Performance Lento",
    category: "troubleshooting",
    content:
      "Sistema lento - Soluciones: 1) Incrementar memoria asignada (editar config: MEMORY_LIMIT=8G), 2) Habilitar caché Redis, 3) Optimizar consultas DB (ver slow query log), 4) Escalar workers (config: WORKERS=4), 5) Revisar uso de CPU/memoria con htop. Performance ideal: < 200ms por request.",
    keywords: [
      "performance",
      "lento",
      "slow",
      "optimización",
      "memoria",
      "troubleshooting",
    ],
  },

  trouble_sincronizacion: {
    topic: "Problemas de Sincronización de Datos",
    category: "troubleshooting",
    content:
      "Datos no sincronizando - Causas: 1) Permisos de usuario (verificar roles), 2) Conectividad a base de datos (check connection pool), 3) Caché desactualizado (ejecutar: cache-clear), 4) Conflictos de concurrencia (revisar locks). Log: /var/log/producto/sync.log",
    keywords: [
      "sincronización",
      "datos",
      "sync",
      "permisos",
      "troubleshooting",
    ],
  },

  trouble_autenticacion: {
    topic: "Errores de Autenticación",
    category: "troubleshooting",
    content:
      "Fallos de autenticación - Soluciones: 1) Verificar credenciales (usuario/contraseña correctos), 2) Revisar expiración de token (renovar si es necesario), 3) Comprobar permisos del usuario (puede estar deshabilitado), 4) Limpiar cookies/caché del navegador, 5) Verificar configuración CORS para requests cross-origin.",
    keywords: [
      "autenticación",
      "login",
      "credenciales",
      "token",
      "troubleshooting",
    ],
  },

  trouble_errores_500: {
    topic: "Errores HTTP 500 (Internal Server Error)",
    category: "troubleshooting",
    content:
      "Error 500 - Diagnóstico: 1) Revisar logs del servidor (/var/log/producto/error.log), 2) Verificar base de datos está accesible, 3) Comprobar variables de entorno, 4) Revisar permisos de archivos (logs, uploads), 5) Verificar espacio en disco (df -h). Activar DEBUG=True temporalmente para más detalles (solo en dev).",
    keywords: [
      "error 500",
      "internal server error",
      "troubleshooting",
      "logs",
      "debug",
    ],
  },

  trouble_ssl_certificados: {
    topic: "Problemas con SSL/Certificados",
    category: "troubleshooting",
    content:
      "Errores SSL - Soluciones: 1) Verificar fecha de expiración del certificado, 2) Comprobar cadena de certificados completa, 3) Validar dominio coincide con certificado, 4) Renovar certificado (Let's Encrypt: certbot renew), 5) Verificar configuración de Nginx/Apache. Comando: openssl s_client -connect dominio.com:443",
    keywords: [
      "ssl",
      "certificados",
      "https",
      "tls",
      "troubleshooting",
    ],
  },

  // Migraciones y Actualizaciones
  update_proceso: {
    topic: "Proceso de Actualización",
    category: "updates",
    content:
      "Actualización a nueva versión: 1) Backup de base de datos, 2) pip install --upgrade producto, 3) Revisar CHANGELOG para breaking changes, 4) Ejecutar migraciones: producto migrate, 5) Reiniciar servicios, 6) Verificar health checks. Downtime estimado: 5-10 minutos.",
    keywords: [
      "actualización",
      "update",
      "upgrade",
      "migración",
      "versión",
    ],
  },

  update_breaking_changes: {
    topic: "Breaking Changes por Versión",
    category: "updates",
    content:
      "v3.0: Requiere Python 3.10+ (anteriormente 3.8+), API v1 deprecada (usar v2), autenticación ahora requiere MFA. v2.5: Cambios en schema de BD (ejecutar migración especial), nuevo formato de configuración. v2.0: Arquitectura basada en microservicios, Redis ahora requerido.",
    keywords: [
      "breaking changes",
      "versión",
      "upgrade",
      "migración",
      "compatibilidad",
    ],
  },

  update_rollback: {
    topic: "Rollback de Actualización",
    category: "updates",
    content:
      "Si actualización falla: 1) Restaurar backup de BD, 2) pip install producto==VERSION_ANTERIOR, 3) Revertir migraciones: producto migrate APP MIGRATION_NAME, 4) Reiniciar servicios. IMPORTANTE: Testear rollback en ambiente de staging primero.",
    keywords: [
      "rollback",
      "revertir",
      "downgrade",
      "backup",
      "actualización",
    ],
  },

  // Integraciones
  integration_slack: {
    topic: "Integración con Slack",
    category: "integrations",
    content:
      "Configuración de Slack: 1) Crear Slack App en api.slack.com, 2) Obtener OAuth token, 3) Configurar en Panel > Integraciones > Slack, 4) Seleccionar canales para notificaciones. Eventos soportados: nuevo ticket, updates, menciones. Comandos disponibles: /ticket, /status, /assign.",
    keywords: ["slack", "integración", "notificaciones", "chat"],
  },

  integration_jira: {
    topic: "Integración con Jira",
    category: "integrations",
    content:
      "Sincronización bidireccional con Jira: 1) Generar API token en Jira, 2) Configurar en Integraciones > Jira, 3) Mapear estados y prioridades, 4) Activar sincronización. Sincroniza: tickets<->issues, comentarios, attachments, estado, asignaciones.",
    keywords: ["jira", "integración", "tickets", "atlassian", "sync"],
  },

  integration_github: {
    topic: "Integración con GitHub",
    category: "integrations",
    content:
      "Conectar repositorios GitHub: 1) Install GitHub App, 2) Autorizar repos, 3) Link commits a tickets (formato: #TKT-123 en mensaje), 4) PRs automáticamente crean tickets de revisión. Webhooks: push, pull_request, issues. Deploy automático con GitHub Actions.",
    keywords: [
      "github",
      "integración",
      "git",
      "commits",
      "pull requests",
    ],
  },
};

// === BASE DE CONOCIMIENTO (FAQs) EXPANDIDA ===

export const KNOWLEDGE_BASE: KnowledgeBaseEntry[] = [
  {
    id: "kb_001",
    question: "¿Cómo reseteo mi contraseña?",
    category: "account",
    answer:
      "Para resetear tu contraseña: 1) Ve a la página de login (https://app.ejemplo.com/login), 2) Haz clic en '¿Olvidaste tu contraseña?', 3) Ingresa tu email registrado, 4) Recibirás un email con link de reseteo (válido 24 horas), 5) Crea nueva contraseña (mínimo 8 caracteres, incluye mayúsculas, números y símbolos). Si no recibes el email, revisa spam o contacta soporte.",
    keywords: ["contraseña", "password", "reset", "olvidé"],
    views: 1547,
    helpful_votes: 892,
  },
  {
    id: "kb_002",
    question: "¿Cuál es el horario de soporte?",
    category: "support",
    answer:
      "Horarios de soporte por plan: Plan Básico (Lunes-Viernes 9:00-18:00 GMT, email/tickets), Plan Pro (Lunes-Viernes 8:00-20:00 GMT, email/tickets/chat), Plan Enterprise (24/7, todos los canales + teléfono dedicado + Slack privado). Tiempo de primera respuesta: Básico (24h), Pro (4h), Enterprise (1h). Emergencias críticas: Enterprise tiene línea directa 24/7.",
    keywords: ["soporte", "support", "horario", "contacto"],
    views: 2341,
    helpful_votes: 1876,
  },
  {
    id: "kb_003",
    question: "¿Cómo actualizo a la última versión?",
    category: "updates",
    answer:
      "Proceso de actualización: 1) Haz backup completo (BD + archivos), 2) Lee CHANGELOG en https://ejemplo.com/changelog para breaking changes, 3) En ambiente de testing ejecuta: pip install --upgrade producto, 4) Ejecuta migraciones: producto migrate, 5) Prueba funcionalidad crítica, 6) Repite en producción. Para actualizaciones mayores (ej. v2 → v3), consulta guía de migración específica. Actualizaciones automáticas disponibles en Plan Enterprise.",
    keywords: ["actualizar", "update", "versión", "upgrade"],
    views: 987,
    helpful_votes: 654,
  },
  {
    id: "kb_004",
    question: "¿Qué hacer si el sistema está lento?",
    category: "troubleshooting",
    answer:
      "Optimización de performance: Inmediato: 1) Limpiar caché (Configuración > Sistema > Limpiar Caché), 2) Cerrar sesiones inactivas, 3) Reducir widgets activos. Largo plazo: 1) Incrementar memoria del servidor (mínimo 8GB recomendado), 2) Habilitar Redis para caché, 3) Optimizar consultas DB (usar filtros, índices), 4) Escalar a múltiples workers, 5) CDN para assets estáticos. Monitoreo: Panel > Métricas muestra uso de recursos en tiempo real.",
    keywords: ["lento", "slow", "performance", "optimizar"],
    views: 1234,
    helpful_votes: 987,
  },
  {
    id: "kb_005",
    question:
      "¿Cómo configuro autenticación de dos factores (2FA)?",
    category: "security",
    answer:
      "Activar 2FA: 1) Ve a Configuración > Seguridad > Autenticación de Dos Factores, 2) Selecciona método (App autenticadora como Google Authenticator/Authy, SMS, o Hardware key), 3) Escanea código QR con app, 4) Ingresa código de verificación, 5) Guarda códigos de recuperación en lugar seguro. 2FA obligatorio para admins en Plan Enterprise. Soporta múltiples métodos simultáneamente.",
    keywords: ["2fa", "dos factores", "seguridad", "autenticación", "mfa"],
    views: 876,
    helpful_votes: 743,
  },
  {
    id: "kb_006",
    question: "¿Cómo exporto datos históricos?",
    category: "data",
    answer:
      "Exportación de datos: 1) Panel > Reportes > Exportar Datos, 2) Selecciona rango de fechas (hasta 5 años), 3) Elige tipo de datos (tickets, usuarios, métricas, audit logs), 4) Formato (CSV, JSON, Excel), 5) Descarga directa o email cuando esté listo. Límites: Plan Básico (6 meses), Pro (2 años), Enterprise (ilimitado). Exportaciones programadas disponibles vía API. Cumple con GDPR para datos personales.",
    keywords: ["exportar", "export", "datos", "backup", "csv"],
    views: 654,
    helpful_votes: 534,
  },
  {
    id: "kb_007",
    question: "¿El sistema soporta múltiples idiomas?",
    category: "features",
    answer:
      "Soporte multiidioma: 15 idiomas disponibles (Español, Inglés, Francés, Alemán, Italiano, Portugués, Chino, Japonés, Coreano, Ruso, Árabe, Hindi, Holandés, Sueco, Noruego). Configuración: 1) Usuario individual (Perfil > Idioma), 2) Organización (Configuración > General > Idioma por defecto). Soporte RTL para árabe/hebreo. Traducciones personalizadas disponibles en Enterprise. API soporta header Accept-Language.",
    keywords: [
      "idioma",
      "language",
      "traducción",
      "multiidioma",
      "i18n",
    ],
    views: 432,
    helpful_votes: 387,
  },
  {
    id: "kb_008",
    question: "¿Cómo configuro webhooks para integraciones?",
    category: "integrations",
    answer:
      "Configuración de webhooks: 1) Panel > Integraciones > Webhooks > Nuevo, 2) URL de destino (debe ser HTTPS), 3) Selecciona eventos (ticket.created, ticket.updated, etc.), 4) Opcional: Secret para validar firma HMAC, 5) Prueba con botón 'Enviar Evento de Prueba'. Headers incluidos: X-Webhook-Signature, X-Event-Type, X-Delivery-ID. Retry automático 3x con exponential backoff (1min, 5min, 15min). Logs de deliveries disponibles 30 días.",
    keywords: [
      "webhook",
      "integración",
      "api",
      "eventos",
      "callback",
    ],
    views: 765,
    helpful_votes: 645,
  },
];

// === INFORMACIÓN DE ONBOARDING ===

export const ONBOARDING_INFO: Record<string, OnboardingEntry> = {
  primeros_pasos: {
    title: "Primeros Pasos - Guía de Inicio Rápido",
    content: `
Bienvenido! Sigue estos pasos para comenzar:

1. CREAR TU CUENTA (5 min)
   - Registra tu organización en https://app.ejemplo.com/signup
   - Verifica tu email (link expira en 24h)
   - Completa información básica de la organización

2. CONFIGURACIÓN INICIAL (10 min)
   - Configuración > General: Idioma, zona horaria, formato de fecha
   - Configuración > Usuarios: Invita a tu equipo
   - Configuración > Seguridad: Configura 2FA (recomendado)

3. PERSONALIZAR WORKSPACE (15 min)
   - Crea categorías de tickets personalizadas
   - Define workflows y estados
   - Configura prioridades y SLAs
   - Personaliza campos customizados

4. INTEGRACIONES (20 min)
   - Conecta email (soporte via email automático)
   - Integra Slack/Teams para notificaciones
   - Opcional: Jira, GitHub, otras herramientas

5. PRIMER TICKET (5 min)
   - Crea un ticket de prueba
   - Asígnalo a un miembro del equipo
   - Prueba comentarios y actualizaciones
   - Cierra el ticket

Tiempo total estimado: 55 minutos
Recursos: Videos tutoriales en https://ejemplo.com/tutorials
        `,
    keywords: [
      "primeros pasos",
      "inicio",
      "onboarding",
      "comenzar",
      "getting started",
    ],
  },

  configuracion_cuenta: {
    title: "Configuración de Cuenta Detallada",
    content: `
Configuración completa de tu cuenta en 5 pasos:

PASO 1: PERFIL PERSONAL
- Foto de perfil (formato: JPG/PNG, max 2MB)
- Información básica: nombre, email, teléfono
- Zona horaria personal (si difiere de organización)
- Preferencias de notificaciones por canal

PASO 2: CONFIGURACIÓN DE SEGURIDAD
- Contraseña segura (mín. 12 caracteres recomendado)
- Autenticación de dos factores (2FA/MFA)
- Sesiones activas (revisa y cierra sesiones antiguas)
- API keys personales (si usas la API)

PASO 3: PREFERENCIAS DE NOTIFICACIONES
- Email: inmediato, resumen diario, semanal, o desactivado
- Push: navegador y móvil (requiere app)
- Slack/Teams: solo menciones o todos los eventos
- Tipos de eventos: tickets asignados, menciones, updates, comentarios

PASO 4: PRIVACIDAD Y DATOS
- Visibilidad de perfil (equipo, organización, público)
- Compartir estadísticas de actividad
- Retención de datos (según plan)
- Solicitar exportación de datos personales (GDPR)

PASO 5: INTEGRACIONES PERSONALES
- Calendario (Google Calendar, Outlook)
- Almacenamiento (Google Drive, Dropbox, OneDrive)
- Comunicación (Slack personal, Teams)
        `,
    keywords: [
      "configuración",
      "cuenta",
      "perfil",
      "setup",
      "onboarding",
    ],
  },

  equipos_y_roles: {
    title: "Gestión de Equipos y Roles",
    content: `
Organiza tu equipo eficientemente:

ROLES PREDEFINIDOS:
1. ADMIN (Administrador)
   - Acceso completo a configuración
   - Gestión de usuarios y permisos
   - Facturación y plan
   - Integraciones y webhooks

2. MANAGER (Gerente)
   - Gestión de equipos y asignaciones
   - Acceso a reportes y analíticas
   - Configuración de workflows
   - No puede modificar configuración global

3. AGENT (Agente)
   - Gestión de tickets asignados
   - Comentar y actualizar tickets
   - Ver tickets de su equipo
   - Sin acceso a configuración

4. VIEWER (Observador)
   - Solo lectura de tickets
   - Acceso a reportes básicos
   - No puede modificar nada
   - Útil para stakeholders

EQUIPOS:
- Crea equipos por departamento (Soporte, Ventas, Técnico)
- Asigna tickets automáticamente a equipos
- Round-robin o carga balanceada
- Métricas por equipo

PERMISOS PERSONALIZADOS (Plan Pro+):
- Configuración granular por módulo
- Crear roles customizados
- Temporal vs permanente
- Delegación de permisos
        `,
    keywords: [
      "equipos",
      "roles",
      "permisos",
      "usuarios",
      "admin",
      "onboarding",
    ],
  },
};

// === SISTEMA DE TICKETS (Datos de ejemplo) ===

export const TICKET_SYSTEM: Record<string, TicketEntry> = {
  "TKT-001": {
    id: "TKT-001",
    title: "Error de conexión a base de datos en producción",
    status: "open",
    priority: "high",
    assigned_to: "Ana García",
    created_at: "2024-12-10 09:30:00",
    updated_at: "2024-12-10 14:20:00",
    description:
      "Los usuarios reportan errores intermitentes al cargar dashboards. Logs muestran timeouts de conexión a PostgreSQL.",
    tags: ["database", "production", "performance"],
    comments: 5,
    sla_status: "at_risk",
  },
  "TKT-002": {
    id: "TKT-002",
    title: "Solicitud de integración con Salesforce",
    status: "in_progress",
    priority: "medium",
    assigned_to: "Carlos López",
    created_at: "2024-12-09 11:00:00",
    updated_at: "2024-12-14 10:15:00",
    description:
      "Cliente Enterprise solicita integración bidireccional con Salesforce para sincronizar leads y oportunidades.",
    tags: ["integration", "salesforce", "enterprise"],
    comments: 12,
    sla_status: "on_track",
  },
  "TKT-003": {
    id: "TKT-003",
    title: "Bug: Exportación de reportes en formato Excel",
    status: "resolved",
    priority: "low",
    assigned_to: "María Pérez",
    created_at: "2024-12-08 15:45:00",
    updated_at: "2024-12-13 09:30:00",
    description:
      "Exportación de reportes grandes a Excel falla con error de memoria. Funciona correctamente con CSV.",
    tags: ["bug", "export", "excel"],
    comments: 8,
    sla_status: "met",
    resolution:
      "Fixed en versión 2.5.1. Error en librería openpyxl corregido.",
  },
  "TKT-015": {
    id: "TKT-015",
    title: "Migración de datos desde sistema legacy",
    status: "in_progress",
    priority: "high",
    assigned_to: "Ana García",
    created_at: "2024-11-20 08:00:00",
    updated_at: "2024-12-14 16:45:00",
    description:
      "Migración de 50,000 tickets históricos y 500 usuarios desde sistema antiguo. Requiere mapeo de campos customizados.",
    tags: ["migration", "data", "legacy"],
    comments: 34,
    sla_status: "on_track",
    related_tickets: ["TKT-016", "TKT-017"],
  },
  "TKT-042": {
    id: "TKT-042",
    title: "Configuración de SSO con Azure AD",
    status: "open",
    priority: "high",
    assigned_to: "Carlos López",
    created_at: "2024-12-13 10:30:00",
    updated_at: "2024-12-14 11:20:00",
    description:
      "Cliente requiere Single Sign-On (SSO) con Azure Active Directory para 200+ usuarios. Incluye mapeo de grupos y roles.",
    tags: ["sso", "azure", "enterprise", "security"],
    comments: 6,
    sla_status: "at_risk",
    related_tickets: ["TKT-015"],
  },
};
