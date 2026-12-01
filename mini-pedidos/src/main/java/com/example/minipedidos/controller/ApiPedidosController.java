package com.example.minipedidos.controller;

import com.example.minipedidos.entity.PedidoEntity;
import com.example.minipedidos.messaging.consumer.AnaliticaKafkaConsumer;
import com.example.minipedidos.messaging.consumer.AuditoriaKafkaConsumer;
import com.example.minipedidos.messaging.consumer.DlqLoggerConsumer;
import com.example.minipedidos.messaging.consumer.DltKafkaConsumer;
import com.example.minipedidos.service.PedidoService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.*;

import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/**
 * Controlador REST Empresarial protegido con JWT (AWS Cognito IDaaS).
 * Expuesto a traves del API Manager (AWS API Gateway) para el Frontend React.
 * Provee CRUD completo sobre Base de Datos Cloud (JPA/PostgreSQL) y mensajeria hibrida.
 */
@RestController
@RequestMapping("/api")
public class ApiPedidosController {

    private final PedidoService pedidoService;
    private final AnaliticaKafkaConsumer analiticaKafkaConsumer;
    private final AuditoriaKafkaConsumer auditoriaKafkaConsumer;
    private final DlqLoggerConsumer dlqLoggerConsumer;
    private final DltKafkaConsumer dltKafkaConsumer;

    public ApiPedidosController(PedidoService pedidoService,
                                AnaliticaKafkaConsumer analiticaKafkaConsumer,
                                AuditoriaKafkaConsumer auditoriaKafkaConsumer,
                                DlqLoggerConsumer dlqLoggerConsumer,
                                DltKafkaConsumer dltKafkaConsumer) {
        this.pedidoService = pedidoService;
        this.analiticaKafkaConsumer = analiticaKafkaConsumer;
        this.auditoriaKafkaConsumer = auditoriaKafkaConsumer;
        this.dlqLoggerConsumer = dlqLoggerConsumer;
        this.dltKafkaConsumer = dltKafkaConsumer;
    }

    // =========================================================================
    // ENDPOINTS PROTEGIDOS CON JWT (AWS COGNITO OAUTH2 / OPENID CONNECT)
    // =========================================================================

    @GetMapping("/pedidos")
    public ResponseEntity<List<PedidoEntity>> listarPedidos(@AuthenticationPrincipal Jwt jwt) {
        return ResponseEntity.ok(pedidoService.listarTodos());
    }

    @GetMapping("/pedidos/{id}")
    public ResponseEntity<PedidoEntity> obtenerPedido(@PathVariable Long id, @AuthenticationPrincipal Jwt jwt) {
        return pedidoService.obtenerPorId(id)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @PostMapping("/pedidos")
    public ResponseEntity<PedidoEntity> crearPedido(@Valid @RequestBody PedidoEntity pedido,
                                                    @AuthenticationPrincipal Jwt jwt) {
        String usuario = jwt != null
                ? (jwt.getClaimAsString("email") != null ? jwt.getClaimAsString("email") : jwt.getSubject())
                : "usuario-jwt";
        PedidoEntity creado = pedidoService.crearYDistribuirPedido(pedido, usuario);
        return ResponseEntity.status(HttpStatus.CREATED).body(creado);
    }

    @PutMapping("/pedidos/{id}/estado")
    public ResponseEntity<PedidoEntity> actualizarEstado(@PathVariable Long id,
                                                         @RequestBody Map<String, String> body,
                                                         @AuthenticationPrincipal Jwt jwt) {
        String estado = body.getOrDefault("estado", "En Transito");
        return pedidoService.actualizarEstado(id, estado)
                .map(ResponseEntity::ok)
                .orElse(ResponseEntity.notFound().build());
    }

    @DeleteMapping("/pedidos/{id}")
    public ResponseEntity<Map<String, Object>> eliminarPedido(@PathVariable Long id,
                                                              @AuthenticationPrincipal Jwt jwt) {
        boolean eliminado = pedidoService.eliminarPedido(id);
        if (!eliminado) {
            return ResponseEntity.notFound().build();
        }
        return ResponseEntity.ok(Map.of("status", "DELETED", "id", id));
    }

    // =========================================================================
    // ENDPOINTS PUBLICOS DE OBSERVABILIDAD Y SALUD DEL SISTEMA
    // =========================================================================

    @GetMapping("/public/health")
    public ResponseEntity<Map<String, Object>> health() {
        Map<String, Object> info = new LinkedHashMap<>();
        info.put("status", "UP");
        info.put("servicio", "mini-pedidos-eft");
        info.put("arquitectura", "Cloud Native EFT (AWS Cognito JWT + Cloud DB + RabbitMQ Cluster + Kafka 3 ZK / 3 Brokers)");
        info.put("totalPedidosBD", pedidoService.listarTodos().size());
        return ResponseEntity.ok(info);
    }

    @GetMapping("/public/observabilidad")
    public ResponseEntity<Map<String, Object>> observabilidad() {
        Map<String, Object> stats = new LinkedHashMap<>();
        stats.put("totalPedidosEnBD", pedidoService.listarTodos().size());
        stats.put("kafkaPedidosAnalitica", analiticaKafkaConsumer.getTotalPedidosProcesados());
        stats.put("kafkaUnidadesVendidas", analiticaKafkaConsumer.getTotalUnidadesVendidas());
        stats.put("kafkaEventosAuditados", auditoriaKafkaConsumer.getTotalAuditados());
        stats.put("kafkaDltFallosRegistrados", dltKafkaConsumer.getFallosRegistrados());
        stats.put("rabbitmqDlqLogsRegistrados", dlqLoggerConsumer.obtenerHistorialDlq().size());
        stats.put("rabbitmqDlqDetalle", dlqLoggerConsumer.obtenerHistorialDlq());
        return ResponseEntity.ok(stats);
    }
}
