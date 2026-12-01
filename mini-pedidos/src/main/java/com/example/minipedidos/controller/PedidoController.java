package com.example.minipedidos.controller;

import com.example.minipedidos.messaging.consumer.AnaliticaKafkaConsumer;
import com.example.minipedidos.messaging.consumer.AuditoriaKafkaConsumer;
import com.example.minipedidos.messaging.consumer.DlqLoggerConsumer;
import com.example.minipedidos.model.Pedido;
import com.example.minipedidos.model.PedidoEvent;
import com.example.minipedidos.service.PedidoService;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.HashMap;
import java.util.Map;

/**
 * Controlador de pruebas directas de mensajeria hibrida (RabbitMQ + SQS + Kafka).
 * Permite probar tambien mensajes invalidos (cantidad <= 0) para verificar NACK -> DLQ
 * y mensajes POISON_PILL para verificar Kafka DLT.
 */
@RestController
@RequestMapping("/pedidos")
public class PedidoController {

    private final PedidoService pedidoService;
    private final AnaliticaKafkaConsumer analiticaKafkaConsumer;
    private final AuditoriaKafkaConsumer auditoriaKafkaConsumer;
    private final DlqLoggerConsumer dlqLoggerConsumer;

    public PedidoController(PedidoService pedidoService,
                            AnaliticaKafkaConsumer analiticaKafkaConsumer,
                            AuditoriaKafkaConsumer auditoriaKafkaConsumer,
                            DlqLoggerConsumer dlqLoggerConsumer) {
        this.pedidoService = pedidoService;
        this.analiticaKafkaConsumer = analiticaKafkaConsumer;
        this.auditoriaKafkaConsumer = auditoriaKafkaConsumer;
        this.dlqLoggerConsumer = dlqLoggerConsumer;
    }

    @PostMapping
    public ResponseEntity<Map<String, Object>> crearPedido(@RequestBody Pedido pedido) {
        System.out.println("[API-MENSAJERIA] Pedido recibido para distribucion hibrida: " + pedido);
        PedidoEvent eventoKafka = pedidoService.distribuirEnMensajeria(pedido);

        Map<String, Object> response = new HashMap<>();
        response.put("status", "SUCCESS");
        response.put("mensaje", "Pedido procesado en RabbitMQ, AWS SQS y Apache Kafka Streaming");
        response.put("pedidoId", pedido.getId());
        response.put("kafkaEventId", eventoKafka.getEventId());
        return ResponseEntity.ok(response);
    }

    @GetMapping("/analitica-en-vivo")
    public ResponseEntity<Map<String, Object>> obtenerAnaliticaEnVivo() {
        Map<String, Object> stats = new HashMap<>();
        stats.put("totalPedidosProcesadosAnalitica", analiticaKafkaConsumer.getTotalPedidosProcesados());
        stats.put("totalUnidadesVendidas", analiticaKafkaConsumer.getTotalUnidadesVendidas());
        stats.put("totalEventosAuditados", auditoriaKafkaConsumer.getTotalAuditados());
        stats.put("totalMensajesDlqLogeados", dlqLoggerConsumer.obtenerHistorialDlq().size());
        return ResponseEntity.ok(stats);
    }
}
