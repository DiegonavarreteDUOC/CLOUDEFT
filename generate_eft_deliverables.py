import os
import shutil
from docx import Document
from docx.shared import Inches as DInches, Pt as DPt, RGBColor as DRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

BASE_OUT = r"E:\Estudios\Desarrollo cloud\prueba final"
CAPTURA_DIR = r"E:\Estudios\Desarrollo cloud\prueba final\CLOUDEFT\capturas"
ARTIFACT_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\535a42be-2a7f-4521-8f33-dc9873c95bc5"

# ==============================================================================
# 1. PRESENTACION POWERPOINT VISUAL (14 SLIDES - 14 INDICADORES RUBRICA EFT)
# ==============================================================================
def build_pptx():
    pptx_path = os.path.join(BASE_OUT, "Presentacion_Final_EFT_Visual.pptx")
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    C_BG_DARK = RGBColor(15, 23, 42)
    C_CARD_BG = RGBColor(30, 41, 59)
    C_BORDER  = RGBColor(51, 65, 85)
    C_CYAN    = RGBColor(56, 189, 248)
    C_GREEN   = RGBColor(52, 211, 153)
    C_AMBER   = RGBColor(251, 191, 36)
    C_TEXT_W  = RGBColor(248, 250, 252)
    C_TEXT_M  = RGBColor(148, 163, 184)
    C_TEXT_B  = RGBColor(203, 213, 225)
    TOTAL_SLIDES = 14

    def set_bg(slide):
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height)
        bg.fill.solid()
        bg.fill.fore_color.rgb = C_BG_DARK
        bg.line.color.rgb = C_BG_DARK

    def add_header(slide, tag, title, subtitle):
        tb = slide.shapes.add_textbox(Inches(0.75), Inches(0.35), Inches(11.8), Inches(1.2))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        p0 = tf.paragraphs[0]
        p0.space_after = Pt(2)
        r0 = p0.add_run()
        r0.text = tag.upper()
        r0.font.size = Pt(9)
        r0.font.bold = True
        r0.font.color.rgb = C_CYAN

        p1 = tf.add_paragraph()
        p1.space_after = Pt(2)
        r1 = p1.add_run()
        r1.text = title
        r1.font.size = Pt(21)
        r1.font.bold = True
        r1.font.color.rgb = C_TEXT_W

        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = subtitle
        r2.font.size = Pt(11)
        r2.font.color.rgb = C_TEXT_M

    def add_footer(slide, idx):
        tb = slide.shapes.add_textbox(Inches(0.75), Inches(7.05), Inches(11.8), Inches(0.35))
        tf = tb.text_frame
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        p = tf.paragraphs[0]
        r1 = p.add_run()
        r1.text = "Diego Navarrete | Evaluación Final Transversal (EFT) — DSY1107 Desarrollo Cloud Native I | Duoc UC"
        r1.font.size = Pt(8.8)
        r1.font.color.rgb = C_TEXT_M
        r2 = p.add_run()
        r2.text = " " * 52
        r3 = p.add_run()
        r3.text = f"Slide {idx} / {TOTAL_SLIDES}"
        r3.font.size = Pt(9)
        r3.font.bold = True
        r3.font.color.rgb = C_CYAN

    def add_split_slide(idx, tag, title, subtitle, bullets, img_name, callout):
        s = prs.slides.add_slide(blank)
        set_bg(s)
        add_header(s, tag, title, subtitle)
        add_footer(s, idx)

        lc = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.65), Inches(5.35), Inches(5.2))
        lc.fill.solid()
        lc.fill.fore_color.rgb = C_CARD_BG
        lc.line.color.rgb = C_BORDER

        tb = s.shapes.add_textbox(Inches(0.98), Inches(1.82), Inches(4.9), Inches(4.85))
        tf = tb.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0

        for i, (bt, bd) in enumerate(bullets):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.space_after = Pt(11)
            ri = p.add_run()
            ri.text = "✦ "
            ri.font.size = Pt(11.5)
            ri.font.bold = True
            ri.font.color.rgb = C_CYAN
            rt = p.add_run()
            rt.text = bt + "\n"
            rt.font.size = Pt(12)
            rt.font.bold = True
            rt.font.color.rgb = C_TEXT_W
            rd = p.add_run()
            rd.text = bd
            rd.font.size = Pt(10)
            rd.font.color.rgb = C_TEXT_B

        if callout:
            pc = tf.add_paragraph()
            pc.space_before = Pt(6)
            rc = pc.add_run()
            rc.text = "✔ " + callout
            rc.font.size = Pt(9.5)
            rc.font.italic = True
            rc.font.color.rgb = C_GREEN

        rcard = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.35), Inches(1.65), Inches(6.2), Inches(5.2))
        rcard.fill.solid()
        rcard.fill.fore_color.rgb = C_CARD_BG
        rcard.line.color.rgb = C_BORDER

        img_path = os.path.join(CAPTURA_DIR, img_name)
        if os.path.exists(img_path):
            from PIL import Image
            with Image.open(img_path) as im:
                iw, ih = im.size
            max_w, max_h = 5.95, 4.9
            ratio = min(max_w / iw, max_h / ih)
            fw, fh = iw * ratio, ih * ratio
            left = 6.35 + (6.2 - fw) / 2
            top = 1.65 + (5.2 - fh) / 2
            s.shapes.add_picture(img_path, Inches(left), Inches(top), width=Inches(fw), height=Inches(fh))

    # SLIDE 1: PORTADA
    s1 = prs.slides.add_slide(blank)
    set_bg(s1)
    tb1 = s1.shapes.add_textbox(Inches(1.1), Inches(1.5), Inches(11.2), Inches(4.8))
    tf1 = tb1.text_frame
    tf1.word_wrap = True

    p = tf1.paragraphs[0]
    r = p.add_run()
    r.text = "DUOC UC • ESCUELA DE INFORMÁTICA Y TELECOMUNICACIONES\n"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = C_CYAN

    p2 = tf1.add_paragraph()
    p2.space_before = Pt(14)
    p2.space_after = Pt(12)
    r2 = p2.add_run()
    r2.text = "Evaluación Final Transversal (EFT)\nSolución Empresarial Distribuida Cloud Native"
    r2.font.size = Pt(31)
    r2.font.bold = True
    r2.font.color.rgb = C_TEXT_W

    p3 = tf1.add_paragraph()
    r3 = p3.add_run()
    r3.text = "Pedidos360: React Modular + AWS API Gateway + AWS Cognito (IDaaS) + Base de Datos Cloud +\nClúster RabbitMQ (2 Nodos / 3 Colas + DLQ) + Apache Kafka (3 Zookeeper / 3 Brokers + Kafka-UI)"
    r3.font.size = Pt(14.5)
    r3.font.color.rgb = C_TEXT_B

    p4 = tf1.add_paragraph()
    p4.space_before = Pt(34)
    r4 = p4.add_run()
    r4.text = "Estudiante: Diego Navarrete   |   Asignatura: DSY1107 Desarrollo Cloud Native I   |   Defensa Individual (80%)"
    r4.font.size = Pt(11.5)
    r4.font.bold = True
    r4.font.color.rgb = C_GREEN
    add_footer(s1, 1)

    # SLIDE 2: ARQUITECTURA INTEGRAL
    add_split_slide(
        2, "Visión Integral del Semestre", "Arquitectura Empresarial Cloud Native Unificada",
        "Consolidación de capas Frontend, Seguridad Perimetral, Persistencia y Mensajería Híbrida",
        [
            ("Capa de Acceso & Seguridad", "Frontend React modular autenticado con AWS Cognito (OAuth 2.0 / OIDC) accediendo vía AWS API Gateway con JWT Authorizer."),
            ("Microservicios Backend & BD Cloud", "Spring Boot (Java 21) validando JWT, con persistencia JPA/CRUD sobre Base de Datos Cloud PostgreSQL (RDS-ready)."),
            ("Clúster RabbitMQ (2 Nodos HA)", "Mensajería transaccional con exchanges direct/topic, 3 colas principales, 3 DLQs con logger y microservicio admin."),
            ("Arquitectura Kafka (3 ZK + 3 Brokers)", "Event Streaming inmutable con 2 tópicos (3p/3r) + DLT, 4 consumer groups, Kafka-UI y admin dinámico.")
        ],
        "04_docker_11_contenedores_3zk_3kafka.png",
        "11 contenedores orquestados con Docker Compose + microservicios Spring Boot y Frontend React integrados."
    )

    # SLIDE 3: API MANAGER (IND 1 & 2 = 16%)
    add_split_slide(
        3, "Rúbrica Presentación • Indicadores 1 y 2 (16%)", "Instancia de API Manager y Enrutamiento al Backend",
        "Amazon API Gateway configurado como puerta de enlace hacia todos los endpoints REST",
        [
            ("Instancia en la Nube (AWS API Gateway)", "HTTP API v2 desplegada en us-east-1 (definición OpenAPI 3.0 en api-manager/aws-api-gateway-openapi.yaml)."),
            ("Rutas Completas hacia el Backend", "Enrutamiento proxy hacia GET/POST /api/pedidos, GET/DELETE /api/pedidos/{id} y PUT /api/pedidos/{id}/estado."),
            ("Endpoints Públicos de Salud", "Exposición controlada de /api/public/health y /api/public/observabilidad para monitoreo."),
            ("Políticas CORS Habilitadas", "Permite headers Authorization y Content-Type y métodos GET, POST, PUT, DELETE, OPTIONS desde el frontend.")
        ],
        "16_api_manager_aws_openapi_jwt.png",
        "El API Manager centraliza el tráfico, desacopla la IP del backend EC2 y aplica gobernanza uniforme."
    )

    # SLIDE 4: API MANAGER + JWT VALIDATION (IND 3 & 4 = 19%)
    add_split_slide(
        4, "Rúbrica Presentación • Indicadores 3 y 4 (19%)", "Consumo vía API Manager y Validación JWT (401 / 200)",
        "Seguridad en profundidad: JWT Authorizer en API Gateway + Spring Security Resource Server",
        [
            ("Consumo desde Frontend React", "pedidoApiService.js apunta a VITE_API_MANAGER_URL adjuntando Authorization: Bearer <JWT> en cada llamada."),
            ("Rechazo de Peticiones Inválidas (401)", "Cualquier llamada sin token, con token expirado o firma alterada recibe HTTP 401 Unauthorized inmediato."),
            ("Aceptación de Peticiones Válidas (200/201)", "Tokens firmados por Cognito (issuer us-east-1_4Rgib1wIK) pasan autorización y ejecutan el CRUD en BD."),
            ("Validado con Pruebas Automatizadas", "4/4 tests JUnit/MockMvc verifican rechazo 401 sin JWT, aceptación 200 con JWT y persistencia JPA.")
        ],
        "05_jwt_validacion_401_200_y_bd_cloud.png",
        "Doble validación perimetral (API Manager) e interna (Spring Security OAuth2 Resource Server)."
    )

    # SLIDE 5: IDAAS TENANT COGNITO (IND 5 = 6%)
    add_split_slide(
        5, "Rúbrica Presentación • Indicador 5 (6%)", "Tenant IDaaS en AWS Cognito y Usuarios en la Nube",
        "Gestión centralizada de identidades sin almacenar contraseñas en el backend",
        [
            ("Tenant AWS Cognito User Pool", "User Pool 'PedidosUserPool' creado en región us-east-1 (ID: us-east-1_4Rgib1wIK)."),
            ("App Client Registrado", "PedidosAppClient (ID: 24a5q70v6ns1tsqv3trttuv63g) con flujos SRP, Password y Refresh Token."),
            ("Usuarios Almacenados en la Nube", "Usuario verificado admin@pedidos.com con políticas de contraseña y recuperación vía email."),
            ("Arquitectura Zero-Trust", "El backend jamás manipula credenciales; solo confía en las claves públicas JWKS del issuer de Cognito.")
        ],
        "02_aws_cognito_login_jwt.png",
        "Tenant en la nube operativo emitiendo ID Tokens y Access Tokens firmados con RS256."
    )

    # SLIDE 6: OAUTH 2.0 / OIDC + FRONTEND MODULAR (IND 6 = 11%)
    add_split_slide(
        6, "Rúbrica Presentación • Indicador 6 (11%)", "Flujo OAuth 2.0 / OpenID Connect y Frontend Modular",
        "Aplicación SPA React 18 + Vite modularizada en servicios y componentes funcionales",
        [
            ("Flujo OAuth 2.0 / OpenID Connect", "authService.js autentica con amazon-cognito-identity-js, obtiene el JWT ID Token y decodifica claims."),
            ("Frontend 100% Modular", "Separado en services/ (authService, pedidoApiService) y components/ (LoginView, Sidebar, DashboardView, CreateOrderView, ArchitectureView)."),
            ("Compilación Limpia Sin Errores", "Verificado con npm run build (67 módulos transformados, build exitoso en 184 ms)."),
            ("Vistas Interactivas Funcionales", "KPIs en tiempo real, creación/actualización/eliminación de pedidos y vista de observabilidad cloud.")
        ],
        "03_frontend_dashboard_modular.png",
        "Interfaz empresarial con sesión JWT activa y consumo transparente de endpoints protegidos."
    )

    # SLIDE 7: DESPLIEGUE CLOUD + BD CLOUD (IND 7 = 9%)
    add_split_slide(
        7, "Rúbrica Presentación • Indicador 7 (9%)", "Despliegue Cloud (AWS EC2) y Base de Datos Relacional",
        "Backend, Frontend y Persistencia JPA integrados en la nube",
        [
            ("Despliegue en Amazon EC2 (Ubuntu)", "Instancia t3.micro en us-east-1 (IP 34.203.212.217) con puertos 22, 80, 443 y 8080 habilitados."),
            ("Backend & Frontend Activos", "Spring Boot Java 21 ejecutándose en EC2 con CI/CD en GitHub Actions + Docker."),
            ("Base de Datos Cloud (JPA / PostgreSQL)", "Entidad PedidoEntity + PedidoRepository (CRUD completo) configurado con variables DB_URL para AWS RDS PostgreSQL."),
            ("Orquestación con Docker Compose", "Infraestructura reproducible en cualquier nodo cloud con docker compose up -d.")
        ],
        "01b_aws_ec2_backend_corriendo.png",
        "Evidencia real del backend Spring Boot corriendo en AWS EC2 e integrado con el frontend Cognito."
    )

    # SLIDE 8: CLUSTER RABBITMQ 2 NODOS (IND 8 & 9 = 7%)
    add_split_slide(
        8, "Rúbrica Presentación • Indicadores 8 y 9 (7%)", "Clúster RabbitMQ de 2 Nodos en Alta Disponibilidad",
        "Dos nodos independientes sincronizados mediante Erlang Cookie compartida",
        [
            ("Dos Nodos Configurados", "rabbit@rabbitmq1 (5672 / 15672) y rabbit@rabbitmq2 (5673 / 15673) levantados con Docker Compose."),
            ("Integración en Clúster Activo", "Sincronización mediante rabbitmqctl join_cluster rabbit@rabbitmq1 verificada con cluster_status."),
            ("Alta Disponibilidad (HA)", "Ambos nodos aparecen en verde en RabbitMQ Management sin particiones de red ni alarmas."),
            ("Failover desde Microservicios", "Spring AMQP configurado con addresses: localhost:5672,localhost:5673 para reconexión automática.")
        ],
        "06_rabbitmq_cluster_2nodos.png",
        "RabbitMQ Management confirma 2 disk/running nodes operativos (rabbit@rabbitmq1 y rabbit@rabbitmq2)."
    )

    # SLIDE 9: EXCHANGES DIRECT Y TOPIC (IND 12 = 5%)
    add_split_slide(
        9, "Rúbrica Presentación • Indicador 12 (5%)", "Exchanges de Tipo Direct y Topic en RabbitMQ",
        "Enrutamiento especializado de mensajes según reglas de dominio",
        [
            ("Direct Exchange: pedidos.direct", "Enrutamiento exacto por routing key (pedidos.crear -> pedidos; notificaciones.enviar -> notificaciones)."),
            ("Topic Exchange: pedidos.topic", "Enrutamiento por patrones jerárquicos (reportes.# / reportes.generar -> reportes)."),
            ("3 Dead Letter Exchanges (DLX)", "pedidos.dlx, notificaciones.dlx y reportes.dlx para capturar mensajes rechazados."),
            ("Administración Dinámica REST", "rabbit-admin (:8081) permite crear y eliminar colas, exchanges y bindings vía API REST.")
        ],
        "07_rabbitmq_exchanges_direct_topic.png",
        "Todos los exchanges (direct, topic y DLX) declarados, durables y verificados en RabbitMQ Management."
    )

    # SLIDE 10: 3 COLAS + 3 DLQ + LOGGING (IND 10 & 11 = 12%)
    add_split_slide(
        10, "Rúbrica Presentación • Indicadores 10 y 11 (12%)", "3 Colas de Mensajes, 3 DLQs y Logging de Fallos",
        "Aislamiento de mensajes no entregados mediante Manual ACK/NACK y DlqLoggerConsumer",
        [
            ("3 Colas Funcionales Principales", "pedidos, notificaciones y reportes con durabilidad (D), x-dead-letter-exchange y x-dead-letter-routing-key."),
            ("3 Dead Letter Queues (DLQ)", "pedidos.dlq, notificaciones.dlq y reportes.dlq capturando mensajes en estado de carta muerta."),
            ("Manual ACK / NACK (requeue=false)", "Pedidos válidos confirman ACK; pedidos inválidos (ej. cantidad=0) ejecutan NACK derivando a DLQ."),
            ("DlqLoggerConsumer Dedicado", "Microservicio escucha las 3 DLQs, registra en logs el payload y headers x-death y expone auditoría.")
        ],
        "08_rabbitmq_3colas_3dlqs.png",
        "Verificado en vivo: Pedido 205 (cantidad=0) fue derivado a pedidos.dlq y registrado en logs automáticamente."
    )

    # SLIDE 11: DOCKER COMPOSE KAFKA 3 ZOOKEEPER + 3 BROKERS (ENCARGO 15%)
    add_split_slide(
        11, "Arquitectura Kafka • Docker Compose (15% Encargo)", "Ensemble Zookeeper (3 Nodos) + Clúster Kafka (3 Brokers)",
        "Tolerancia a fallos completa sin punto único de falla (SPOF)",
        [
            ("Ensemble Zookeeper de 3 Nodos", "zookeeper1 (2181), zookeeper2 (2182) y zookeeper3 (2183) formando quorum distribuido (2888:3888)."),
            ("Clúster Kafka de 3 Brokers", "kafka1 (9092), kafka2 (9093) y kafka3 (9094) conectados a los 3 nodos Zookeeper simultáneamente."),
            ("Quorum Verificado", "zookeeper-shell ls /brokers/ids confirma los 3 brokers [1, 2, 3] sincronizados en el clúster."),
            ("Archivos Modulares y Unificado", "Incluye docker-compose.yml integral + docker-compose-rabbitmq.yml, docker-compose-kafka.yml y docker-compose-kafka-ui.yml.")
        ],
        "10_kafka_ui_3brokers_3zk.png",
        "Kafka-UI confirma los 3 brokers activos y balanceados sobre el ensemble Zookeeper de 3 nodos."
    )

    # SLIDE 12: KAFKA-UI 2 TOPICOS 3P / 3R (IND 13 & 14 = 15%)
    add_split_slide(
        12, "Rúbrica Presentación • Indicadores 13 y 14 (15%)", "Kafka-UI: Tópicos con 3 Particiones y 3 Réplicas",
        "Administración completa de brokers y tópicos verificada visualmente en Kafka-UI",
        [
            ("pedidos.eventos (3 Particiones / 3 Réplicas)", "Flujo principal de eventos del ciclo de vida de pedidos. Retención 24 hrs y partition key = pedidoId."),
            ("pedidos.metricas (3 Particiones / 3 Réplicas)", "Telemetría operacional y tiempos de respuesta en vivo. Retención configurable (modificada vía Admin API)."),
            ("pedidos.eventos.DLT (3 Particiones / 3 Réplicas)", "Dead Letter Topic para aislar Poison Pills sin detener la partición."),
            ("0 Out-of-Sync Replicas", "Kafka-UI demuestra sincronización total (ISR = 3) y capacidad completa de administración.")
        ],
        "11_kafka_ui_topicos_3p_3r.png",
        "Cumplimiento exacto: 2 tópicos de negocio + DLT con 3 particiones y 3 réplicas cada uno en Kafka-UI."
    )

    # SLIDE 13: STREAMING, CONSUMER GROUPS, DLT Y ADMIN KAFKA
    add_split_slide(
        13, "Resiliencia Streaming & Administración", "Consumer Groups, Kafka DLT y Microservicio Admin",
        "Procesamiento paralelo multi-consumidor y mantención completa de tópicos/configuraciones",
        [
            ("4 Consumer Groups en Estado STABLE", "grupo-analitica-ventas, grupo-auditoria-tiempo-real, grupo-metricas-stream y grupo-dlt-monitoring."),
            ("Aislamiento de Poison Pills (DLT)", "DefaultErrorHandler + DeadLetterPublishingRecoverer reintenta y desvía fallos a pedidos.eventos.DLT."),
            ("Microservicio Admin Unificado (:8081)", "CRUD completo de RabbitMQ (colas, exchanges, bindings) y Kafka (crear, modificar config/particiones, eliminar)."),
            ("Modificación Dinámica Verificada", "PUT /admin/kafka/topics/pedidos.metricas/config actualizó retention.ms en caliente sin reiniciar brokers.")
        ],
        "15_admin_api_rabbitmq_y_kafka_crud_config.png",
        "Consumo paralelo sin bloqueo, trazabilidad total y administración 100% automatizada vía REST."
    )

    # SLIDE 14: COMPARATIVA Y CONCLUSIONES
    s14 = prs.slides.add_slide(blank)
    set_bg(s14)
    add_header(s14, "Síntesis y Cierre EFT", "Cuadro Comparativo y Conclusiones de la Arquitectura",
               "Justificación de diseño, resultados verificados y repositorio oficial GitHub")
    add_footer(s14, 14)

    tcard = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(1.65), Inches(6.9), Inches(5.2))
    tcard.fill.solid()
    tcard.fill.fore_color.rgb = C_CARD_BG
    tcard.line.color.rgb = C_BORDER

    tbl = s14.shapes.add_table(rows=6, cols=4, left=Inches(0.92), top=Inches(1.82), width=Inches(6.55), height=Inches(4.8)).table
    for i, w in enumerate([Inches(1.55), Inches(1.75), Inches(1.65), Inches(1.6)]):
        tbl.columns[i].width = w

    for i, h in enumerate(["Componente", "Tecnología EFT", "Alta Disp. / Seg.", "Rol Arquitectónico"]):
        c = tbl.cell(0, i)
        c.fill.solid()
        c.fill.fore_color.rgb = RGBColor(24, 76, 120)
        r = c.text_frame.paragraphs[0].add_run()
        r.text = h
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = C_TEXT_W

    rows = [
        ("Seguridad & API", "Cognito + API Gateway", "OAuth2 / OIDC + JWT", "Control perimetral 401/200"),
        ("App & BD Cloud", "React + Spring + RDS", "JPA CRUD + CORS", "Negocio y persistencia"),
        ("Broker Colas", "RabbitMQ Cluster", "2 Nodos + 3 DLQs", "Tareas transaccionales"),
        ("Event Streaming", "Apache Kafka", "3 ZK + 3 Brokers + DLT", "Analítica y auditoría"),
        ("Administración", "rabbit-admin + Kafka-UI", "REST @Valid + UI", "Gobierno y observabilidad")
    ]
    for ri, row in enumerate(rows, 1):
        for ci, val in enumerate(row):
            c = tbl.cell(ri, ci)
            c.fill.solid()
            c.fill.fore_color.rgb = RGBColor(20, 29, 43) if ri % 2 == 0 else RGBColor(25, 36, 52)
            r = c.text_frame.paragraphs[0].add_run()
            r.text = val
            r.font.size = Pt(9)
            r.font.color.rgb = C_TEXT_W if ci == 0 else C_TEXT_B

    ccard = s14.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.85), Inches(1.65), Inches(4.7), Inches(5.2))
    ccard.fill.solid()
    ccard.fill.fore_color.rgb = C_CARD_BG
    ccard.line.color.rgb = C_BORDER

    tbc = s14.shapes.add_textbox(Inches(8.08), Inches(1.85), Inches(4.25), Inches(4.8))
    tfc = tbc.text_frame
    tfc.word_wrap = True
    p0 = tfc.paragraphs[0]
    r0 = p0.add_run()
    r0.text = "Logros Verificados (100% EFT)"
    r0.font.size = Pt(14)
    r0.font.bold = True
    r0.font.color.rgb = C_CYAN

    concls = [
        ("1. Seguridad Integral:", "JWT validado en API Manager y Spring Security contra AWS Cognito."),
        ("2. Alta Disponibilidad Real:", "Clúster RabbitMQ (2 nodos) y Kafka (3 Zookeeper + 3 Brokers) sin SPOF."),
        ("3. Resiliencia Demostrada:", "DLQs de RabbitMQ con logger activo y DLT en Kafka aislando Poison Pills."),
        ("4. Calidad de Ingeniería:", "Backend (4/4 tests OK), Frontend modular (build OK) y Admin REST completo."),
    ]
    for ct, cd in concls:
        pc = tfc.add_paragraph()
        pc.space_before = Pt(10)
        r1 = pc.add_run()
        r1.text = ct + "\n"
        r1.font.size = Pt(10.5)
        r1.font.bold = True
        r1.font.color.rgb = C_TEXT_W
        r2 = pc.add_run()
        r2.text = cd
        r2.font.size = Pt(9.5)
        r2.font.color.rgb = C_TEXT_B

    pf = tfc.add_paragraph()
    pf.space_before = Pt(14)
    rf = pf.add_run()
    rf.text = "GitHub: https://github.com/DiegonavarreteDUOC/CLOUDEFT"
    rf.font.size = Pt(9.5)
    rf.font.bold = True
    rf.font.color.rgb = C_GREEN

    prs.save(pptx_path)
    shutil.copy2(pptx_path, os.path.join(ARTIFACT_DIR, "Presentacion_Final_EFT_Visual.pptx"))
    print(f"[OK] PPTX EFT generado: {pptx_path}")


# ==============================================================================
# 2. INFORME WORD DE EVIDENCIAS TECNICAS EFT (12 INDICADORES DEL ENCARGO)
# ==============================================================================
def build_word_report():
    docx_path = os.path.join(BASE_OUT, "Informe_Final_EFT_DSY1107.docx")
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = DInches(0.95)

    def set_bg_cell(cell, hex_color):
        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))

    def h(text, lvl=1):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = DPt(12)
        p.paragraph_format.space_after = DPt(4)
        p.paragraph_format.keep_with_next = True
        r = p.add_run(text)
        r.bold = True
        r.font.size = DPt(15 if lvl == 1 else 12)
        r.font.color.rgb = DRGB(24, 76, 120) if lvl == 1 else DRGB(40, 116, 166)

    def add_img(img_name, caption):
        ip = os.path.join(CAPTURA_DIR, img_name)
        if os.path.exists(ip):
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = DPt(6)
            p.paragraph_format.space_after = DPt(2)
            p.paragraph_format.keep_with_next = True
            p.add_run().add_picture(ip, width=DInches(6.2))
            pc = doc.add_paragraph()
            pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
            pc.paragraph_format.space_after = DPt(8)
            rc = pc.add_run(f"Figura: {caption}")
            rc.font.size = DPt(8.5)
            rc.font.italic = True
            rc.font.color.rgb = DRGB(100, 100, 100)

    # Portada
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = DPt(16)
    r = p.add_run("DUOC UC — ESCUELA DE INFORMÁTICA Y TELECOMUNICACIONES\n")
    r.bold = True; r.font.size = DPt(11); r.font.color.rgb = DRGB(80, 80, 80)
    r2 = p.add_run("INFORME FINAL DE EVIDENCIAS TÉCNICAS — EVALUACIÓN FINAL TRANSVERSAL (EFT)\n")
    r2.bold = True; r2.font.size = DPt(18); r2.font.color.rgb = DRGB(24, 76, 120)
    r3 = p.add_run("Solución Empresarial Distribuida Cloud Native: Pedidos360 (CLOUDEFT)\n")
    r3.font.size = DPt(13); r3.font.color.rgb = DRGB(40, 116, 166)

    pm = doc.add_paragraph()
    pm.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pm.add_run("Asignatura: Desarrollo Cloud Native I (DSY1107)\nEstudiante: Diego Navarrete\nRepositorio GitHub: https://github.com/DiegonavarreteDUOC/CLOUDEFT\nFecha: Noviembre 2026").font.size = DPt(10)

    h("1. Resumen Ejecutivo y Matriz de Cumplimiento EFT (12 Indicadores)")
    doc.add_paragraph(
        "Este documento consolida la evidencia técnica completa de la Evaluación Final Transversal (EFT) de Desarrollo Cloud Native I. "
        "La solución empresarial distribuida Pedidos360 integra de extremo a extremo un Frontend React modular, seguridad IDaaS con AWS Cognito (OAuth 2.0 / OIDC), "
        "API Manager en Amazon API Gateway con JWT Authorizer, backend Spring Boot Java 21 con validación JWT y persistencia JPA en Base de Datos Cloud, "
        "clúster RabbitMQ de 2 nodos con 3 colas y 3 DLQs con logger dedicado, arquitectura Apache Kafka con Zookeeper de 3 nodos y 3 brokers administrada mediante Kafka-UI, "
        "y un microservicio administrador REST para ambos motores de mensajería."
    )

    sections = [
        ("2. Seguridad Perimetral: API Manager (AWS API Gateway) e IDaaS (AWS Cognito)",
         "Se configuró Amazon API Gateway (especificación OpenAPI 3.0 en api-manager/aws-api-gateway-openapi.yaml) exponiendo todos los endpoints del backend "
         "con políticas CORS y JWT Authorizer vinculado al tenant de AWS Cognito (User Pool us-east-1_4Rgib1wIK, Client ID 24a5q70v6ns1tsqv3trttuv63g). "
         "Tanto el API Manager como el filtro Spring Security OAuth2 Resource Server (SecurityConfig.java) validan la firma RS256 del token JWT, "
         "rechazando peticiones sin token o inválidas con HTTP 401 Unauthorized y aceptando tokens válidos con HTTP 200/201.",
         [("16_api_manager_aws_openapi_jwt.png", "Configuración OpenAPI 3.0 de AWS API Gateway con JWT Authorizer y CORS"),
          ("02_aws_cognito_login_jwt.png", "Flujo de login OAuth 2.0 / OIDC contra tenant AWS Cognito")]),

        ("3. Backend Unificado, Validación JWT, Base de Datos Cloud (JPA) y Pruebas",
         "El backend mini-pedidos (Java 21 + Spring Boot 4.1.1) incorpora la entidad JPA PedidoEntity y el repositorio PedidoRepository (Spring Data JPA) "
         "conectado a Base de Datos relacional PostgreSQL (compatible 100% con AWS RDS PostgreSQL vía variables DB_URL, DB_USER, DB_PASS). "
         "El proyecto compila sin errores y supera las 4 pruebas automatizadas (mvn test): endpoint público 200, rechazo 401 sin JWT, acceso 200 con JWT Cognito y CRUD JPA.",
         [("05_jwt_validacion_401_200_y_bd_cloud.png", "Validación 401 sin JWT, salud de BD Cloud y ejecución 4/4 tests Maven PASSED"),
          ("01b_aws_ec2_backend_corriendo.png", "Backend Spring Boot desplegado y activo en Amazon EC2 (us-east-1)")]),

        ("4. Frontend React Modular Integrado con IDaaS y API Manager",
         "El frontend React 18 + Vite fue modularizado en servicios especializados (src/services/authService.js y pedidoApiService.js) "
         "y componentes independientes (LoginView, Sidebar, DashboardView, CreateOrderView y ArchitectureView). Compila limpiamente con npm run build (0 errores) "
         "y consume todos los endpoints adjuntando Authorization: Bearer <JWT> hacia el API Manager.",
         [("03_frontend_dashboard_modular.png", "Dashboard funcional del Frontend React con sesión AWS Cognito activa")]),

        ("5. Infraestructura Docker Compose: 3 Nodos Zookeeper + 3 Brokers Kafka + Clúster RabbitMQ",
         "Para cumplir con el indicador de mayor ponderación del encargo (15%), se configuró un Ensemble real de 3 nodos Zookeeper "
         "(zookeeper1, zookeeper2, zookeeper3 con quorum 2888:3888) coordinando 3 brokers Kafka (kafka1, kafka2, kafka3), Kafka-UI (:8085), "
         "un clúster RabbitMQ de 2 nodos (rabbitmq1, rabbitmq2), PostgreSQL Cloud-ready y ElasticMQ (11 contenedores en total). "
         "Además se incluyen archivos docker-compose modulares dedicados por componente.",
         [("04_docker_11_contenedores_3zk_3kafka.png", "11 contenedores activos: 3 Zookeeper + 3 Kafka + Kafka-UI + 2 RabbitMQ + PostgreSQL + ElasticMQ")]),

        ("6. Clúster RabbitMQ (2 Nodos), Exchanges Direct/Topic, 3 Colas y 3 DLQs con Logging",
         "El clúster RabbitMQ de 2 nodos sincronizados (rabbit@rabbitmq1 y rabbit@rabbitmq2) opera con dos tipos de exchanges: "
         "pedidos.direct (direct) y pedidos.topic (topic), enrutando hacia las 3 colas principales (pedidos, notificaciones, reportes), "
         "respaldadas por 3 Dead Letter Exchanges y 3 DLQs (pedidos.dlq, notificaciones.dlq, reportes.dlq). "
         "El nuevo consumidor DlqLoggerConsumer escucha las 3 DLQs y registra en logs cada mensaje no entregado rechazado mediante NACK.",
         [("06_rabbitmq_cluster_2nodos.png", "RabbitMQ Management: Clúster activo de 2 nodos (rabbit@rabbitmq1 y rabbit@rabbitmq2)"),
          ("07_rabbitmq_exchanges_direct_topic.png", "Exchanges de tipo direct (pedidos.direct), topic (pedidos.topic) y DLXs"),
          ("08_rabbitmq_3colas_3dlqs.png", "3 colas transaccionales principales y sus 3 Dead Letter Queues (DLQ)"),
          ("09_rabbitmq_dlq_logger_y_nack.png", "DlqLoggerConsumer registrando en logs el pedido inválido 205 desde pedidos.dlq")]),

        ("7. Apache Kafka, Tópicos (3 Particiones / 3 Réplicas), Consumer Groups, DLT y Kafka-UI",
         "En Kafka-UI conectado al clúster eft-kafka-cluster (3 Zookeeper + 3 Brokers) se verifican los tópicos pedidos.eventos y pedidos.metricas "
         "(más pedidos.eventos.DLT), cada uno con 3 particiones y factor de replicación 3 (0 Out-of-Sync Replicas). "
         "Los mensajes se particionan por clave pedidoId, son consumidos en paralelo por 4 Consumer Groups en estado STABLE, "
         "y los mensajes venenosos (POISON_PILL) son aislados automáticamente en pedidos.eventos.DLT.",
         [("10_kafka_ui_3brokers_3zk.png", "Kafka-UI: 3 brokers activos y sincronizados sobre Zookeeper de 3 nodos"),
          ("11_kafka_ui_topicos_3p_3r.png", "Kafka-UI: Tópicos pedidos.eventos y pedidos.metricas con 3 particiones y 3 réplicas"),
          ("12_kafka_ui_mensajes_particiones.png", "Kafka-UI: Mensajes distribuidos en particiones 0, 1 y 2 con Partition Key"),
          ("13_kafka_ui_consumer_groups.png", "Kafka-UI: 4 Consumer Groups independientes en estado STABLE"),
          ("14_kafka_ui_dlt_poison_pill.png", "Kafka-UI: Aislamiento de mensaje POISON_PILL en pedidos.eventos.DLT")]),

        ("8. Microservicio Administrador Unificado (RabbitMQ + Kafka CRUD y Configuraciones)",
         "El microservicio rabbit-admin (puerto 8081) provee administración integral vía REST con validación @Valid: "
         "creación y eliminación de colas, exchanges y bindings en RabbitMQ, y creación, consulta, modificación dinámica de configuraciones "
         "(PUT /admin/kafka/topics/{name}/config), aumento de particiones (PUT .../partitions) y eliminación de tópicos en Apache Kafka.",
         [("15_admin_api_rabbitmq_y_kafka_crud_config.png", "Modificación dinámica de retention.ms vía PUT y endpoints administrativos unificados")]),
    ]

    for title, body, imgs in sections:
        h(title, 1)
        doc.add_paragraph(body)
        for im_fn, cap in imgs:
            add_img(im_fn, cap)

    doc.save(docx_path)
    shutil.copy2(docx_path, os.path.join(ARTIFACT_DIR, "Informe_Final_EFT_DSY1107.docx"))
    print(f"[OK] Informe Word EFT generado: {docx_path}")


# ==============================================================================
# 3. GUION ORAL PARA VIDEO DE DEFENSA INDIVIDUAL EFT (7 - 8.5 MINUTOS)
# ==============================================================================
def build_script():
    docx_path = os.path.join(BASE_OUT, "Guion_Video_Defensa_EFT.docx")
    doc = Document()
    for s in doc.sections:
        s.top_margin = s.bottom_margin = s.left_margin = s.right_margin = DInches(0.95)

    def set_bg_cell(cell, hex_color):
        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = p.add_run("DUOC UC • DESARROLLO CLOUD NATIVE I (DSY1107)\n")
    r1.bold = True; r1.font.size = DPt(11); r1.font.color.rgb = DRGB(80, 80, 80)
    r2 = p.add_run("GUIÓN DE VIDEO — DEFENSA INDIVIDUAL EFT (80%)\n")
    r2.bold = True; r2.font.size = DPt(18); r2.font.color.rgb = DRGB(24, 76, 120)
    r3 = p.add_run("Duración objetivo: 7 min 45 seg (Rango exigido por rúbrica: 5 a 10 minutos)\nEstudiante: Diego Navarrete\n")
    r3.font.size = DPt(10.5); r3.font.color.rgb = DRGB(40, 116, 166)

    doc.add_paragraph(
        "CONSEJO PARA GRABAR EL VIDEO: Abre Presentacion_Final_EFT_Visual.pptx en pantalla completa y graba con OBS / Clipchamp / Zoom "
        "siguiendo el ritmo de este guión. Cada bloque está calibrado para cubrir los 14 indicadores de la pauta de evaluación (80% de la EFT) "
        "con lenguaje técnico preciso y sin pasarte de los 10 minutos."
    )

    slides_script = [
        (1, "Portada y Presentación", "25 seg",
         "Hola, profesor. Mi nombre es Diego Navarrete y presento mi defensa individual de la Evaluación Final Transversal de Desarrollo Cloud Native I. "
         "Hoy demostraré Pedidos360, nuestra solución empresarial distribuida que integra Frontend React modular, AWS Cognito como IDaaS, "
         "Amazon API Gateway como API Manager, microservicios Spring Boot con Base de Datos Cloud, clúster RabbitMQ de alta disponibilidad y arquitectura Apache Kafka.",
         "Muestra Slide 1 en pantalla completa."),

        (2, "Arquitectura Empresarial Unificada", "35 seg",
         "En esta vista panorámica observamos cómo conviven todas las capas del semestre. El usuario se autentica en AWS Cognito obteniendo un JWT, "
         "consume todos los endpoints a través del API Manager, el backend valida el token y persiste en Base de Datos Cloud con JPA, y simultáneamente "
         "orquesta dos motores de mensajería complementarios: RabbitMQ en clúster para tareas transaccionales y Apache Kafka para event streaming y analítica en tiempo real.",
         "Señala la captura de los 11 contenedores Docker activos a la derecha."),

        (3, "Instancia de API Manager y Rutas al Backend (Ind. 1 y 2)", "40 seg",
         "Pasando a la capa perimetral, configuramos nuestra instancia de API Manager en Amazon API Gateway en la región us-east-1 mediante especificación OpenAPI 3.0. "
         "Como se aprecia a la derecha, el API Manager expone y enruta todos los endpoints del backend desplegado en EC2: GET y POST sobre /api/pedidos, "
         "GET y DELETE por ID, actualización de estado con PUT, y rutas públicas de observabilidad, con políticas CORS completamente habilitadas para el frontend.",
         "Apunta a las rutas GET, POST, PUT, DELETE y al bloque CORS en la captura OpenAPI."),

        (4, "Consumo vía API Manager y Validación JWT 401/200 (Ind. 3 y 4)", "45 seg",
         "Un requisito crítico de seguridad es que el API Manager valide los JWT emitidos por nuestro IDaaS antes de dejar pasar cualquier solicitud al backend. "
         "Nuestro API Gateway incorpora el CognitoJwtAuthorizer validando el issuer y audience del User Pool, respaldado además por Spring Security OAuth2 Resource Server. "
         "En la captura de prueba observamos claramente que una petición sin JWT hacia /api/pedidos es rechazada de inmediato con HTTP 401 Unauthorized, "
         "mientras que las peticiones con JWT válido de Cognito retornan 200 OK y pasan los 4 tests automatizados de Maven.",
         "Señala el error HTTP 401 Unauthorized en rojo y los 4 tests PASSED en verde."),

        (5, "Tenant IDaaS en AWS Cognito y Usuarios (Ind. 5)", "30 seg",
         "Respecto al proveedor de identidad en la nube, creamos el tenant 'PedidosUserPool' en AWS Cognito (ID us-east-1_4Rgib1wIK) junto con su App Client "
         "y usuarios registrados y verificados como admin@pedidos.com. De este modo delegamos completamente la gestión de contraseñas y sesiones al IDaaS en la nube.",
         "Señala la pantalla de login con el identificador del User Pool AWS Cognito."),

        (6, "Flujo OAuth 2.0 / OpenID Connect y Frontend Modular (Ind. 6)", "35 seg",
         "En el frontend desarrollamos una aplicación React 18 con Vite completamente modularizada en servicios (authService y pedidoApiService) "
         "y componentes independientes. Al iniciar sesión, el frontend ejecuta el flujo OAuth 2.0 y OpenID Connect contra Cognito, obtiene el ID Token JWT "
         "y lo adjunta en la cabecera Authorization Bearer en todas las llamadas hacia el API Manager para renderizar el Dashboard, crear pedidos y consultar observabilidad.",
         "Muestra el Dashboard autenticado con el badge de sesión JWT activa."),

        (7, "Despliegue Cloud (Backend, Frontend y BD Cloud) (Ind. 7)", "35 seg",
         "Tanto el backend Spring Boot Java 21 como el frontend fueron desplegados e integrados en la nube sobre Amazon EC2 en us-east-1, "
         "automatizados con Docker y pipeline CI/CD en GitHub Actions. A nivel de datos, el backend integra Spring Data JPA con la entidad PedidoEntity "
         "y su repositorio CRUD configurado para operar sobre Base de Datos Cloud PostgreSQL (compatible con AWS RDS).",
         "Señala la captura de Spring Boot corriendo en la instancia EC2 Ubuntu."),

        (8, "Clúster RabbitMQ de 2 Nodos (Ind. 8 y 9)", "30 seg",
         "Entrando a la mensajería transaccional, levantamos mediante Docker Compose dos nodos independientes de RabbitMQ: rabbit@rabbitmq1 y rabbit@rabbitmq2, "
         "unidos en un clúster real mediante Erlang Cookie compartida y el comando join_cluster. En la consola de RabbitMQ Management confirmamos ambos nodos "
         "activos en verde, sin alarmas ni particiones de red.",
         "Apunta a los dos nodos verdes en la tabla Nodes de RabbitMQ Management."),

        (9, "Exchanges Direct y Topic en RabbitMQ (Ind. 12)", "30 seg",
         "Para el enrutamiento de mensajes configuramos los dos tipos de exchanges exigidos: pedidos.direct de tipo direct, que enruta por coincidencia exacta "
         "hacia pedidos y notificaciones; y pedidos.topic de tipo topic, que permite enrutamiento por patrones hacia la cola de reportes. "
         "Adicionalmente declaramos tres Dead Letter Exchanges para el manejo de rechazos.",
         "Señala pedidos.direct (direct) y pedidos.topic (topic) en la tabla de Exchanges."),

        (10, "3 Colas, 3 DLQs y Logging de Cartas Muertas (Ind. 10 y 11)", "40 seg",
         "Como se observa en la pestaña Queues, tenemos operativas tres colas funcionales —pedidos, notificaciones y reportes— y cada una cuenta con su "
         "respectiva Dead Letter Queue: pedidos.dlq, notificaciones.dlq y reportes.dlq. Cuando un mensaje inválido llega al consumidor —como nuestro pedido de prueba "
         "con cantidad cero—, se ejecuta NACK con requeue en falso, RabbitMQ lo redirige vía DLX a la DLQ y nuestro DlqLoggerConsumer lo registra inmediatamente en los logs.",
         "Señala las 6 colas (3 principales + 3 DLQs) con los badges DLX y DLK en RabbitMQ."),

        (11, "Docker Compose: 3 Nodos Zookeeper + 3 Brokers Kafka", "35 seg",
         "Para la capa de Event Streaming diseñamos el archivo docker-compose cumpliendo el estándar de alta disponibilidad sin punto único de falla: "
         "un ensemble de tres nodos Zookeeper (zookeeper1, zookeeper2 y zookeeper3) coordinando un clúster de tres brokers Apache Kafka (kafka1, kafka2 y kafka3), "
         "más el contenedor de Kafka-UI. Verificamos con zookeeper-shell que los tres brokers [1, 2, 3] están sincronizados en el quorum.",
         "Muestra la pestaña Brokers de Kafka-UI con los 3 brokers activos."),

        (12, "Kafka-UI: 2 Tópicos con 3 Particiones y 3 Réplicas (Ind. 13 y 14)", "40 seg",
         "Aquí vemos uno de los puntos clave de la rúbrica en Kafka-UI: los dos tópicos principales pedidos.eventos y pedidos.metricas —junto al Dead Letter Topic "
         "pedidos.eventos.DLT— creados cada uno con exactamente 3 particiones y factor de replicación 3, con cero réplicas fuera de sincronía. "
         "Desde Kafka-UI administramos brokers, particiones, mensajes particionados por pedidoId y grupos de consumidores en vivo.",
         "Enfatiza las columnas Partitions = 3, Out of sync replicas = 0 y Replication Factor = 3."),

        (13, "Consumer Groups, Kafka DLT y Microservicio Administrador", "35 seg",
         "Los eventos son procesados en paralelo por cuatro Consumer Groups independientes en estado STABLE (analítica de ventas, auditoría, métricas y monitoreo DLT), "
         "aislando cualquier Poison Pill en el tópico DLT sin bloquear las particiones. Además, el microservicio administrador rabbit-admin en el puerto 8081 "
         "permite crear y eliminar colas, exchanges y bindings en RabbitMQ, y crear, modificar configuraciones como retention.ms vía PUT, aumentar particiones y eliminar tópicos en Kafka.",
         "Señala el comando PUT /admin/kafka/topics/pedidos.metricas/config retornando status UPDATED."),

        (14, "Comparativa Final y Cierre", "35 seg",
         "Para concluir, la combinación de AWS Cognito y API Gateway garantiza seguridad perimetral robusta; RabbitMQ resuelve el enrutamiento transaccional "
         "con confirmación manual y DLQs; y Apache Kafka sobre 3 Zookeeper y 3 brokers habilita analítica escalable y resiliente en tiempo real. "
         "Todo el código fuente, los Docker Compose y las evidencias se encuentran versionados en nuestro repositorio oficial de GitHub CLOUDEFT. Muchas gracias por su atención.",
         "Muestra la tabla comparativa final y la URL del repositorio GitHub.")
    ]

    for num, title, dur, text, tip in slides_script:
        ph = doc.add_paragraph()
        ph.paragraph_format.space_before = DPt(10)
        ph.paragraph_format.space_after = DPt(3)
        ph.paragraph_format.keep_with_next = True
        rh = ph.add_run(f"Slide {num}: {title}  [{dur}]")
        rh.bold = True; rh.font.size = DPt(11.5); rh.font.color.rgb = DRGB(24, 76, 120)

        t = doc.add_table(rows=1, cols=1)
        t.alignment = WD_TABLE_ALIGNMENT.CENTER
        c = t.cell(0, 0)
        c.width = DInches(6.5)
        set_bg_cell(c, "F8FAFC")
        p1 = c.paragraphs[0]
        p1.add_run("🎙️ Locución: ").bold = True
        r_loc = p1.add_run(f'"{text}"')
        r_loc.font.size = DPt(9.8); r_loc.font.italic = True

        p2 = c.add_paragraph()
        p2.paragraph_format.space_before = DPt(3)
        r_tl = p2.add_run("👉 Acción en video: ")
        r_tl.bold = True; r_tl.font.size = DPt(9); r_tl.font.color.rgb = DRGB(22, 120, 60)
        r_tv = p2.add_run(tip)
        r_tv.font.size = DPt(9)

    doc.save(docx_path)
    shutil.copy2(docx_path, os.path.join(ARTIFACT_DIR, "Guion_Video_Defensa_EFT.docx"))
    print(f"[OK] Guion Oral EFT generado: {docx_path}")


if __name__ == "__main__":
    build_pptx()
    build_word_report()
    build_script()
    print("\n=== TODOS LOS ENTREGABLES EFT GENERADOS CON EXITO ===")
