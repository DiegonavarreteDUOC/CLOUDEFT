# ==============================================================================
# SCRIPT DE ORQUESTACION COMPLETA - CLOUDEFT (DSY1107 Duoc UC)
# Levanta: 3 Zookeeper + 3 Kafka Brokers + Kafka-UI + 2 RabbitMQ + PostgreSQL + ElasticMQ
# ==============================================================================

Write-Host "=================================================================="
Write-Host " INICIANDO INFRAESTRUCTURA COMPLETA CLOUDEFT (11 CONTENEDORES)"
Write-Host "=================================================================="

# Limpiar contenedores previos si existen
docker rm -f zookeeper zookeeper1 zookeeper2 zookeeper3 kafka1 kafka2 kafka3 kafka-ui rabbitmq rabbitmq1 rabbitmq2 postgres-cloud elasticmq 2>$null

# 1. Levantar todos los servicios
docker compose up -d

Write-Host "`nEsperando 25 segundos para convergencia de Zookeeper (3 nodos), Kafka (3 brokers) y RabbitMQ..."
Start-Sleep -Seconds 25

# 2. Formar cluster RabbitMQ (2 nodos HA)
Write-Host "`nSincronizando Cluster RabbitMQ (rabbit@rabbitmq2 -> rabbit@rabbitmq1)..."
docker exec rabbitmq2 rabbitmqctl stop_app
docker exec rabbitmq2 rabbitmqctl reset
docker exec rabbitmq2 rabbitmqctl join_cluster rabbit@rabbitmq1
docker exec rabbitmq2 rabbitmqctl start_app

Write-Host "`nVerificando estado del Cluster RabbitMQ:"
docker exec rabbitmq1 rabbitmqctl cluster_status

Write-Host "`nVerificando estado de todos los contenedores:"
docker compose ps

Write-Host "`n[OK] Infraestructura EFT lista:"
Write-Host "  * Zookeeper Ensemble (3 Nodos): localhost:2181, 2182, 2183"
Write-Host "  * Apache Kafka (3 Brokers):     localhost:9092, 9093, 9094"
Write-Host "  * Kafka-UI:                     http://localhost:8085"
Write-Host "  * RabbitMQ Nodo 1:              http://localhost:15672 (guest/guest)"
Write-Host "  * RabbitMQ Nodo 2:              http://localhost:15673 (guest/guest)"
Write-Host "  * PostgreSQL (Cloud DB local):  localhost:5432 (pedidosdb)"
Write-Host "  * ElasticMQ (AWS SQS):          http://localhost:9324"
