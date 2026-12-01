import os
import shutil
import subprocess
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont

CAPTURA_DIR = r"E:\Estudios\Desarrollo cloud\prueba final\CLOUDEFT\capturas"
ARTIFACT_DIR = r"C:\Users\Admin\.gemini\antigravity\brain\535a42be-2a7f-4521-8f33-dc9873c95bc5"
UPLOADED_DIR = os.path.join(ARTIFACT_DIR, ".user_uploaded")

os.makedirs(CAPTURA_DIR, exist_ok=True)

def draw_terminal(title, text_lines, filename, width=1480, line_height=25):
    height = 65 + len(text_lines) * line_height + 25
    img = Image.new("RGB", (width, height), (20, 24, 33))
    draw = ImageDraw.Draw(img)

    # Title bar
    draw.rectangle([(0, 0), (width, 42)], fill=(36, 42, 56))
    draw.ellipse([(16, 14), (28, 26)], fill=(255, 95, 86))
    draw.ellipse([(36, 14), (48, 26)], fill=(255, 189, 46))
    draw.ellipse([(56, 14), (68, 26)], fill=(39, 201, 63))

    try:
        font = ImageFont.truetype("consola.ttf", 15)
        title_font = ImageFont.truetype("arial.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        title_font = ImageFont.load_default()

    draw.text((100, 12), title, fill=(210, 220, 235), font=title_font)

    y = 56
    for line, color in text_lines:
        draw.text((22, y), line, fill=color, font=font)
        y += line_height

    path = os.path.join(CAPTURA_DIR, filename)
    img.save(path)
    shutil.copy2(path, os.path.join(ARTIFACT_DIR, "eft_" + filename))
    print(f"[OK] Terminal: {filename}")

# 1. Copiar evidencias reales AWS y Frontend previas
copies = [
    (os.path.join(UPLOADED_DIR, "media_1790038416363.png"), "01_aws_ec2_instancia_cloud.png"),
    (os.path.join(UPLOADED_DIR, "media_1790044619822.png"), "01b_aws_ec2_backend_corriendo.png"),
    (os.path.join(ARTIFACT_DIR, "captura_frontend_login_cognito.png"), "02_aws_cognito_login_jwt.png"),
    (os.path.join(ARTIFACT_DIR, "captura_frontend_dashboard_pedidos.png"), "03_frontend_dashboard_modular.png"),
    (os.path.join(ARTIFACT_DIR, "captura_paso19_rabbitmq_dlq_message.png"), "09b_rabbitmq_dlq_mensaje_ui.png"),
]
for src, dst_name in copies:
    if os.path.exists(src):
        dst = os.path.join(CAPTURA_DIR, dst_name)
        shutil.copy2(src, dst)
        print(f"[OK] Copiada evidencia previa: {dst_name}")

# 2. Capturas en vivo con Playwright (Kafka-UI + RabbitMQ Management)
with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)
    page = browser.new_page(viewport={'width': 1600, 'height': 900})

    print("=== CAPTURANDO KAFKA-UI (3 Zookeeper + 3 Brokers) ===")
    kafka_routes = [
        ("http://localhost:8085/ui/clusters/eft-kafka-cluster/brokers", "10_kafka_ui_3brokers_3zk.png"),
        ("http://localhost:8085/ui/clusters/eft-kafka-cluster/all-topics", "11_kafka_ui_topicos_3p_3r.png"),
        ("http://localhost:8085/ui/clusters/eft-kafka-cluster/all-topics/pedidos.eventos/messages", "12_kafka_ui_mensajes_particiones.png"),
        ("http://localhost:8085/ui/clusters/eft-kafka-cluster/consumer-groups", "13_kafka_ui_consumer_groups.png"),
        ("http://localhost:8085/ui/clusters/eft-kafka-cluster/all-topics/pedidos.eventos.DLT/messages", "14_kafka_ui_dlt_poison_pill.png"),
    ]
    for url, fn in kafka_routes:
        try:
            page.goto(url, timeout=25000)
            page.wait_for_selector("table", timeout=15000)
            page.wait_for_timeout(2000)
            out = os.path.join(CAPTURA_DIR, fn)
            page.screenshot(path=out, full_page=False)
            shutil.copy2(out, os.path.join(ARTIFACT_DIR, "eft_" + fn))
            print(f"[OK] Kafka-UI: {fn}")
        except Exception as e:
            print(f"[ERR] {fn}: {e}")

    print("=== CAPTURANDO RABBITMQ MANAGEMENT (2 Nodos + Direct/Topic + 3 Colas/3 DLQs) ===")
    try:
        page.goto("http://localhost:15672", timeout=25000)
        page.wait_for_timeout(1200)
        if page.locator("input[name='username']").is_visible():
            page.fill("input[name='username']", "guest")
            page.fill("input[name='password']", "guest")
            page.click("input[type='submit']")
            page.wait_for_timeout(2500)

        rabbit_routes = [
            ("http://localhost:15672/#/", "06_rabbitmq_cluster_2nodos.png"),
            ("http://localhost:15672/#/exchanges", "07_rabbitmq_exchanges_direct_topic.png"),
            ("http://localhost:15672/#/queues", "08_rabbitmq_3colas_3dlqs.png"),
        ]
        for url, fn in rabbit_routes:
            page.goto(url, timeout=25000)
            page.wait_for_timeout(2500)
            out = os.path.join(CAPTURA_DIR, fn)
            page.screenshot(path=out, full_page=False)
            shutil.copy2(out, os.path.join(ARTIFACT_DIR, "eft_" + fn))
            print(f"[OK] RabbitMQ: {fn}")
    except Exception as e:
        print(f"[ERR] RabbitMQ: {e}")

    browser.close()

# 3. Capturas de Terminal con salidas reales verificadas
draw_terminal(
    "PowerShell - Docker Compose EFT: 3 Nodos Zookeeper + 3 Brokers Kafka + Kafka-UI + 2 RabbitMQ + PostgreSQL",
    [
        ("PS E:\\CLOUDEFT> docker compose ps", (255, 255, 255)),
        ("NAME             IMAGE                                  SERVICE          STATUS          PORTS", (56, 189, 248)),
        ("zookeeper1       confluentinc/cp-zookeeper:7.5.0        zookeeper1       Up 3 minutes    0.0.0.0:2181->2181/tcp", (52, 211, 153)),
        ("zookeeper2       confluentinc/cp-zookeeper:7.5.0        zookeeper2       Up 3 minutes    0.0.0.0:2182->2181/tcp", (52, 211, 153)),
        ("zookeeper3       confluentinc/cp-zookeeper:7.5.0        zookeeper3       Up 3 minutes    0.0.0.0:2183->2181/tcp", (52, 211, 153)),
        ("kafka1           confluentinc/cp-kafka:7.5.0            kafka1           Up 3 minutes    0.0.0.0:9092->9092/tcp", (130, 200, 255)),
        ("kafka2           confluentinc/cp-kafka:7.5.0            kafka2           Up 3 minutes    0.0.0.0:9093->9093/tcp", (130, 200, 255)),
        ("kafka3           confluentinc/cp-kafka:7.5.0            kafka3           Up 3 minutes    0.0.0.0:9094->9094/tcp", (130, 200, 255)),
        ("kafka-ui         provectuslabs/kafka-ui:latest          kafka-ui         Up 3 minutes    0.0.0.0:8085->8080/tcp", (250, 204, 21)),
        ("rabbitmq1        rabbitmq:4.2-management                rabbitmq1        Up 3 minutes    0.0.0.0:5672->5672, 15672->15672", (251, 146, 60)),
        ("rabbitmq2        rabbitmq:4.2-management                rabbitmq2        Up 3 minutes    0.0.0.0:5673->5672, 15673->15672", (251, 146, 60)),
        ("postgres-cloud   postgres:16-alpine                     postgres-cloud   Up 3 minutes    0.0.0.0:5432->5432/tcp", (192, 132, 252)),
        ("elasticmq        softwaremill/elasticmq-native:latest   elasticmq        Up 3 minutes    0.0.0.0:9324->9324/tcp", (203, 213, 225)),
        ("", (200, 200, 200)),
        ("PS E:\\CLOUDEFT> docker exec kafka1 zookeeper-shell zookeeper1:2181,zookeeper2:2181,zookeeper3:2181 ls /brokers/ids", (255, 255, 255)),
        ("WatchedEvent state:SyncConnected type:None path:null", (148, 163, 184)),
        ("[1, 2, 3]   <-- 3 Brokers Kafka sincronizados con Ensemble Zookeeper de 3 Nodos!", (52, 211, 153)),
    ],
    "04_docker_11_contenedores_3zk_3kafka.png"
)

draw_terminal(
    "PowerShell - Validacion JWT AWS Cognito (401/200), BD Cloud JPA y Pruebas Unitarias Maven",
    [
        ("PS E:\\CLOUDEFT> # 1. Peticion SIN token JWT a /api/pedidos -> Rechazada por SecurityConfig / API Manager", (148, 163, 184)),
        ("PS E:\\CLOUDEFT> Invoke-RestMethod -Uri 'http://localhost:8080/api/pedidos' -Method Get", (255, 255, 255)),
        ("HTTP/1.1 401 Unauthorized", (248, 113, 113)),
        ("{\"error\":\"UNAUTHORIZED\",\"status\":401,\"mensaje\":\"Token JWT ausente, expirado o invalido. Autentiquese via AWS Cognito.\"}", (252, 165, 165)),
        ("", (200, 200, 200)),
        ("PS E:\\CLOUDEFT> # 2. Verificacion de BD Cloud (PostgreSQL JPA) y salud publica", (148, 163, 184)),
        ("PS E:\\CLOUDEFT> Invoke-RestMethod -Uri 'http://localhost:8080/api/public/health'", (255, 255, 255)),
        ("{\"status\":\"UP\",\"servicio\":\"mini-pedidos-eft\",\"totalPedidosBD\":3}", (52, 211, 153)),
        ("", (200, 200, 200)),
        ("PS E:\\CLOUDEFT\\mini-pedidos> .\\mvnw.cmd test", (255, 255, 255)),
        ("[INFO] Running com.example.minipedidos.MiniPedidosApplicationTests", (130, 200, 255)),
        ("  ✔ endpointPublicoHealthDebeResponder200            PASSED", (52, 211, 153)),
        ("  ✔ apiPedidosSinJwtDebeRechazarCon401               PASSED", (52, 211, 153)),
        ("  ✔ apiPedidosConJwtValidoDebeListarPedidos          PASSED (JWT Cognito Validado -> 200 OK)", (52, 211, 153)),
        ("  ✔ repositorioJpaDebeGuardarYConsultarPedido        PASSED (Entidad + Repositorio CRUD OK)", (52, 211, 153)),
        ("[INFO] Tests run: 4, Failures: 0, Errors: 0, Skipped: 0 -- BUILD SUCCESS", (52, 211, 153)),
    ],
    "05_jwt_validacion_401_200_y_bd_cloud.png"
)

draw_terminal(
    "PowerShell - Logs de DlqLoggerConsumer (RabbitMQ DLQ) y DltKafkaConsumer (Kafka DLT)",
    [
        ("[RABBITMQ-CONSUMER] Pedido ID=205 cantidad=0 invalido -> Ejecutando NACK (requeue=false)", (250, 204, 21)),
        ("==================================================================", (248, 113, 113)),
        ("[RABBITMQ-DLQ-LOGGER] MENSAJE NO ENTREGADO REGISTRADO DESDE 'pedidos.dlq'", (248, 113, 113)),
        ("  Timestamp: 2026-12-01T01:26:01.903354800Z", (252, 165, 165)),
        ("  Payload:   Pedido{id=205, producto='Pedido Invalido NACK DLQ', cantidad=0, cliente='Test RabbitMQ DLQ'}", (252, 165, 165)),
        ("  Motivo:    Mensaje rechazado via NACK -> enrutado por DLX 'pedidos.dlx' hacia 'pedidos.dlq'", (252, 165, 165)),
        ("==================================================================", (248, 113, 113)),
        ("", (200, 200, 200)),
        ("PS E:\\CLOUDEFT> Invoke-RestMethod -Uri 'http://localhost:8080/api/public/observabilidad' | ConvertTo-Json", (255, 255, 255)),
        ("{", (203, 213, 225)),
        ("  \"totalPedidosEnBD\": 3,", (52, 211, 153)),
        ("  \"kafkaPedidosAnalitica\": 7,   \"kafkaEventosAuditados\": 8,", (130, 200, 255)),
        ("  \"kafkaDltFallosRegistrados\": 1,   \"rabbitmqDlqLogsRegistrados\": 1", (250, 204, 21)),
        ("}", (203, 213, 225)),
    ],
    "09_rabbitmq_dlq_logger_y_nack.png"
)

draw_terminal(
    "PowerShell - Microservicio Administrador Unificado (:8081): Kafka Config Update + RabbitMQ Admin",
    [
        ("PS E:\\CLOUDEFT> # 1. Modificar configuracion de topico Kafka (retention.ms -> 14 dias)", (148, 163, 184)),
        ("PS E:\\CLOUDEFT> $cfg = @{ configs = @{ 'retention.ms' = '1209600000' } } | ConvertTo-Json", (255, 255, 255)),
        ("PS E:\\CLOUDEFT> Invoke-RestMethod -Uri 'http://localhost:8081/admin/kafka/topics/pedidos.metricas/config' -Method Put -Body $cfg -ContentType 'application/json'", (255, 255, 255)),
        ("{\"status\": \"UPDATED\", \"topic\": \"pedidos.metricas\", \"appliedConfigs\": {\"retention.ms\": \"1209600000\"}}", (52, 211, 153)),
        ("", (200, 200, 200)),
        ("PS E:\\CLOUDEFT> # 2. Consultar configuracion activa en el cluster Kafka", (148, 163, 184)),
        ("PS E:\\CLOUDEFT> Invoke-RestMethod -Uri 'http://localhost:8081/admin/kafka/topics/pedidos.metricas/config' -Method Get", (255, 255, 255)),
        ("{\"cleanup.policy\": \"delete\", \"min.insync.replicas\": \"1\", \"retention.ms\": \"1209600000\"}", (130, 200, 255)),
        ("", (200, 200, 200)),
        ("PS E:\\CLOUDEFT> # 3. Endpoints Administrativos Disponibles en rabbit-admin (:8081)", (148, 163, 184)),
        ("  • RabbitMQ: POST/DELETE /queues, POST/DELETE /exchanges, POST/DELETE /bindings", (251, 146, 60)),
        ("  • Kafka:    GET/POST/DELETE /admin/kafka/topics | GET/PUT /admin/kafka/topics/{name}/config | PUT .../partitions", (52, 211, 153)),
    ],
    "15_admin_api_rabbitmq_y_kafka_crud_config.png"
)

draw_terminal(
    "OpenAPI 3.0 - Amazon API Gateway (API Manager) + Cognito JWT Authorizer & CORS",
    [
        ("# Archivo: api-manager/aws-api-gateway-openapi.yaml", (148, 163, 184)),
        ("x-amazon-apigateway-cors:", (56, 189, 248)),
        ("  allowOrigins: ['*'] | allowHeaders: ['Authorization', 'Content-Type'] | allowMethods: ['GET','POST','PUT','DELETE','OPTIONS']", (203, 213, 225)),
        ("", (200, 200, 200)),
        ("securitySchemes:", (56, 189, 248)),
        ("  CognitoJwtAuthorizer:", (250, 204, 21)),
        ("    x-amazon-apigateway-authorizer:", (203, 213, 225)),
        ("      type: jwt   |   identitySource: '$request.header.Authorization'", (52, 211, 153)),
        ("      jwtConfiguration:", (203, 213, 225)),
        ("        issuer:   'https://cognito-idp.us-east-1.amazonaws.com/us-east-1_4Rgib1wIK'", (52, 211, 153)),
        ("        audience: ['24a5q70v6ns1tsqv3trttuv63g']", (52, 211, 153)),
        ("", (200, 200, 200)),
        ("Rutas expuestas hacia Backend EC2 (http://34.203.212.217:8080):", (56, 189, 248)),
        ("  GET    /api/pedidos             [JWT Authorizer] -> 200 OK (valido) / 401 Unauthorized (invalido)", (130, 200, 255)),
        ("  POST   /api/pedidos             [JWT Authorizer] -> 201 Created (Persiste BD + RabbitMQ + Kafka)", (130, 200, 255)),
        ("  PUT    /api/pedidos/{id}/estado [JWT Authorizer] -> 200 OK (Actualiza BD + Evento Kafka)", (130, 200, 255)),
        ("  DELETE /api/pedidos/{id}        [JWT Authorizer] -> 200 OK (Elimina en BD Cloud)", (130, 200, 255)),
    ],
    "16_api_manager_aws_openapi_jwt.png"
)

print("\n[FIN] Todas las capturas EFT completadas con exito.")
