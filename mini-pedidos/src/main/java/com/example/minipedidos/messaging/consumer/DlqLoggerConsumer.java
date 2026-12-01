package com.example.minipedidos.messaging.consumer;

import com.example.minipedidos.model.Pedido;
import com.rabbitmq.client.Channel;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.amqp.core.Message;
import org.springframework.amqp.rabbit.annotation.RabbitListener;
import org.springframework.amqp.support.AmqpHeaders;
import org.springframework.messaging.handler.annotation.Header;
import org.springframework.stereotype.Component;

import java.io.IOException;
import java.time.Instant;
import java.util.*;
import java.util.concurrent.CopyOnWriteArrayList;

/**
 * Consumidor dedicado de Dead Letter Queues (DLQ) en RabbitMQ (Indicador EFT 6%).
 * Escucha las 3 colas de cartas muertas (pedidos.dlq, notificaciones.dlq, reportes.dlq),
 * registra detalladamente en logs cada mensaje no entregado y almacena trazabilidad consultable.
 */
@Component
public class DlqLoggerConsumer {

    private static final Logger log = LoggerFactory.getLogger(DlqLoggerConsumer.class);

    private final List<Map<String, Object>> historialDlq = new CopyOnWriteArrayList<>();

    @RabbitListener(queues = "${rabbitmq.queues.pedidos-dlq:pedidos.dlq}")
    public void registrarMensajePedidosDlq(Pedido pedido, Message message, Channel channel,
                                           @Header(AmqpHeaders.DELIVERY_TAG) long tag) throws IOException {
        procesarYLogear("pedidos.dlq", pedido, message, channel, tag);
    }

    @RabbitListener(queues = "${rabbitmq.queues.notificaciones-dlq:notificaciones.dlq}")
    public void registrarMensajeNotificacionesDlq(Pedido pedido, Message message, Channel channel,
                                                  @Header(AmqpHeaders.DELIVERY_TAG) long tag) throws IOException {
        procesarYLogear("notificaciones.dlq", pedido, message, channel, tag);
    }

    @RabbitListener(queues = "${rabbitmq.queues.reportes-dlq:reportes.dlq}")
    public void registrarMensajeReportesDlq(Pedido pedido, Message message, Channel channel,
                                            @Header(AmqpHeaders.DELIVERY_TAG) long tag) throws IOException {
        procesarYLogear("reportes.dlq", pedido, message, channel, tag);
    }

    private void procesarYLogear(String colaDlq, Pedido pedido, Message message, Channel channel, long tag) throws IOException {
        Object xDeath = message.getMessageProperties().getHeaders().get("x-death");
        String timestamp = Instant.now().toString();

        log.error("==================================================================");
        log.error("[RABBITMQ-DLQ-LOGGER] MENSAJE NO ENTREGADO REGISTRADO DESDE '{}'", colaDlq);
        log.error("  Timestamp: {}", timestamp);
        log.error("  Payload:   {}", pedido);
        log.error("  x-death:   {}", xDeath != null ? xDeath : "NACK manual (requeue=false)");
        log.error("==================================================================");

        Map<String, Object> registro = new LinkedHashMap<>();
        registro.put("timestamp", timestamp);
        registro.put("colaDlq", colaDlq);
        registro.put("pedidoId", pedido != null ? pedido.getId() : null);
        registro.put("producto", pedido != null ? pedido.getProducto() : "desconocido");
        registro.put("cantidad", pedido != null ? pedido.getCantidad() : null);
        registro.put("cliente", pedido != null ? pedido.getCliente() : "desconocido");
        registro.put("motivo", "Mensaje rechazado via NACK -> enrutado por DLX hacia " + colaDlq);
        historialDlq.add(registro);

        // Confirmar lectura en DLQ tras auditar y logear
        channel.basicAck(tag, false);
    }

    public List<Map<String, Object>> obtenerHistorialDlq() {
        return Collections.unmodifiableList(historialDlq);
    }
}
