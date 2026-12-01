# CLOUDEFT — Solución Empresarial Distribuida Cloud Native (Evaluación Final Transversal)

**Asignatura:** Desarrollo Cloud Native I (`DSY1107`) — Duoc UC  
**Estudiante:** Diego Navarrete  
**Evaluación:** Evaluación Final Transversal (EFT — Encargo 20% + Defensa Individual 80%)

---

## 🏗️ Arquitectura Integral Cloud Native

Este proyecto consolida la solución empresarial distribuida completa del semestre, integrando todas las capas exigidas en la EFT:

```
                         ┌──────────────────────────────┐
                         │   AWS Cognito (IDaaS)        │
                         │   User Pool: us-east-1_4R... │
                         │   OAuth 2.0 / OpenID Connect │
                         └──────────────▲───────────────┘
                                        │ 1. Login & JWT ID Token
┌──────────────────────┐                │
│  Frontend React 18   │────────────────┤
│  (Modular + Vite)    │                │ 2. Authorization: Bearer <JWT>
└──────────┬───────────┘                ▼
           │           ┌────────────────────────────────┐
           └──────────►│  API Manager (AWS API Gateway) │
                       │  JWT Authorizer + CORS         │
                       │  401 Invalid / 200 Valid       │
                       └────────────────┬───────────────┘
                                        │
                                        ▼
┌────────────────────────────────────────────────────────────────────────┐
│       Backend Principal: mini-pedidos (Java 21 + Spring Boot 4.1.1)    │
│  • Spring Security OAuth2 Resource Server (Validación JWT Cognito)     │
│  • Spring Data JPA (Entidad PedidoEntity + Repositorio CRUD Cloud DB)  │
│  • Productores/Consumidores RabbitMQ (3 Colas + 3 DLQs con Logger)     │
│  • Productores/Consumidores Kafka (3 Tópicos 3p/3r + 4 Groups + DLT)   │
│  • Integración AWS SQS (ElasticMQ)                                     │
└───────┬───────────────────────┬──────────────────────────┬─────────────┘
        │                       │                          │
        ▼                       ▼                          ▼
┌───────────────┐   ┌───────────────────────┐   ┌───────────────────────────────┐
│ Base de Datos │   │ Clúster RabbitMQ (HA) │   │ Arquitectura Apache Kafka     │
│ Cloud DB      │   │ • 2 Nodos: rabbitmq1  │   │ • Zookeeper Ensemble: 3 Nodos │
│ PostgreSQL    │   │   + rabbitmq2         │   │   (zk1, zk2, zk3)             │
│ (RDS-ready)   │   │ • Exchanges: direct   │   │ • 3 Brokers: kafka1..3        │
└───────────────┘   │   y topic             │   │ • 2 Tópicos (3p / 3r) + DLT   │
                    │ • 3 Colas + 3 DLQs    │   │ • Kafka-UI (puerto 8085)      │
                    └───────────▲───────────┘   └───────────────▲───────────────┘
                                │                               │
                    ┌───────────┴───────────────────────────────┴───────────┐
                    │   Microservicio Administrador: rabbit-admin (:8081)   │
                    │   • RabbitMQ: Crear/Eliminar Colas, Exchanges, Bindings│
                    │   • Kafka: Crear, Modificar Configs/Particiones, Borrar│
                    └───────────────────────────────────────────────────────┘
```

---

## ✅ Cumplimiento de los 12 Indicadores de la Rúbrica EFT (Encargo)

| # | Indicador EFT | Ponderación | Implementación Verificada |
| :-: | :--- | :-: | :--- |
| 1 | Backend completo y sin errores | 11% | `mini-pedidos` Java 21 + Spring Boot 4.1.1, compila y pasa `mvn test` (4/4 tests OK) |
| 2 | Frontend completo, modular y sin errores | 9% | `frontend/` React 18 + Vite modularizado (`services/` + `components/`), `npm run build` OK |
| 3 | Integración Frontend con IDaaS (Login) | 6% | `authService.js` + `LoginView.jsx` con AWS Cognito (`us-east-1_4Rgib1wIK`, OAuth 2.0 / OIDC) |
| 4 | Integración Backend con IDaaS (JWT) | 6% | `SecurityConfig.java` OAuth2 Resource Server validando JWT en `/api/pedidos/**` (401/200) |
| 5 | Integración Backend con Base de Datos Cloud | 6% | `PedidoEntity` + `PedidoRepository` (JPA CRUD) configurado para AWS RDS PostgreSQL (`DB_URL`) |
| 6 | Clúster RabbitMQ en Docker Compose | 8% | `docker-compose.yml` y `docker-compose-rabbitmq.yml` con 2 nodos (`rabbitmq1`, `rabbitmq2`) |
| 7 | Microservicios producen/consumen colas RabbitMQ | 12% | `PedidoProducer` + 3 consumidores (`pedidos`, `notificaciones`, `reportes`) + exchanges `direct` y `topic` |
| 8 | Integración DLQ con logging de mensajes no entregados | 6% | 3 DLQs (`pedidos.dlq`, `notificaciones.dlq`, `reportes.dlq`) + `DlqLoggerConsumer` registrando en logs |
| 9 | Microservicio administrador RabbitMQ | 6% | `rabbit-admin` (:8081): `POST`/`DELETE` de `/queues`, `/exchanges` y `/bindings` |
| 10 | Docker Compose Kafka: **3 Nodos Zookeeper + 3 Brokers** | 15% | `docker-compose.yml` y `docker-compose-kafka.yml`: `zookeeper1..3` + `kafka1..3` + `kafka-ui` |
| 11 | Microservicios producen/consumen tópicos Kafka | 10% | `PedidoKafkaProducer` + 4 Consumer Groups (`pedidos.eventos`, `pedidos.metricas`, `pedidos.eventos.DLT`) |
| 12 | Microservicio administrador Kafka (CRUD + Configs) | 5% | `KafkaTopicAdminController`: `GET`, `POST`, `PUT /{name}/config`, `PUT /{name}/partitions`, `DELETE` |

---

## 📁 Estructura del Repositorio

- `docker-compose.yml` — Orquestación unificada de toda la infraestructura (11 contenedores).
- `docker-compose-rabbitmq.yml` — Clúster RabbitMQ de 2 nodos.
- `docker-compose-kafka.yml` — Ensemble Zookeeper de 3 nodos + 3 Brokers Kafka.
- `docker-compose-kafka-ui.yml` — Servidor Kafka-UI para administración de brokers y tópicos.
- `api-manager/aws-api-gateway-openapi.yaml` — Especificación OpenAPI 3.0 de Amazon API Gateway + JWT Authorizer Cognito.
- `mini-pedidos/` — Backend unificado (Spring Boot + JWT + JPA + RabbitMQ + Kafka + SQS).
- `rabbit-admin/` — Microservicio administrador unificado de RabbitMQ y Apache Kafka.
- `frontend/` — Aplicación SPA modular en React + Vite + AWS Cognito.
- `scripts/iniciar-eft.ps1` — Script automatizado de despliegue y formación del clúster.
- `capturas/` — Evidencias visuales de la plataforma operativa.

---

## 🚀 Puesta en Marcha Rápida

### 1. Levantar Infraestructura Docker (3 Zookeeper + 3 Kafka + Kafka-UI + 2 RabbitMQ + PostgreSQL + SQS)
```powershell
.\scripts\iniciar-eft.ps1
```

### 2. Ejecutar Pruebas y Microservicios Backend
```powershell
# Compilar y correr tests unitarios/seguridad JWT/JPA
cd mini-pedidos
.\mvnw.cmd test
.\mvnw.cmd spring-boot:run

# En otra terminal: Microservicio Administrador (RabbitMQ + Kafka)
cd rabbit-admin
.\mvnw.cmd spring-boot:run
```

### 3. Levantar Frontend React Modular
```powershell
cd frontend
npm install
npm run dev
```
