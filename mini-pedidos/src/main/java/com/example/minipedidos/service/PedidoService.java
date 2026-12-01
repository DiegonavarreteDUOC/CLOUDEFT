package com.example.minipedidos.service;

import com.example.minipedidos.entity.PedidoEntity;
import com.example.minipedidos.messaging.producer.PedidoKafkaProducer;
import com.example.minipedidos.messaging.producer.PedidoProducer;
import com.example.minipedidos.model.MetricaEvent;
import com.example.minipedidos.model.Pedido;
import com.example.minipedidos.model.PedidoEvent;
import com.example.minipedidos.repository.PedidoRepository;
import jakarta.annotation.PostConstruct;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

/**
 * Servicio de negocio unificado EFT.
 * Coordina persistencia CRUD en Base de Datos Cloud (JPA/PostgreSQL)
 * y publicacion asincrona en la arquitectura hibrida: RabbitMQ + SQS + Apache Kafka.
 */
@Service
public class PedidoService {

    private static final Logger log = LoggerFactory.getLogger(PedidoService.class);

    private final PedidoRepository pedidoRepository;
    private final PedidoProducer pedidoProducer;
    private final PedidoSqsProducer pedidoSqsProducer;
    private final PedidoKafkaProducer pedidoKafkaProducer;

    public PedidoService(PedidoRepository pedidoRepository,
                         PedidoProducer pedidoProducer,
                         PedidoSqsProducer pedidoSqsProducer,
                         PedidoKafkaProducer pedidoKafkaProducer) {
        this.pedidoRepository = pedidoRepository;
        this.pedidoProducer = pedidoProducer;
        this.pedidoSqsProducer = pedidoSqsProducer;
        this.pedidoKafkaProducer = pedidoKafkaProducer;
    }

    @PostConstruct
    public void inicializarDatosBase() {
        try {
            if (pedidoRepository.count() == 0) {
                pedidoRepository.save(new PedidoEntity(
                        "PED-1001", "Laptop AWS Cloud", 1, new BigDecimal("1200.50"),
                        "Diego Navarrete", "Entregado",
                        LocalDate.now().minusDays(5), LocalDate.now().minusDays(1), "admin@pedidos.com"
                ));
                pedidoRepository.save(new PedidoEntity(
                        "PED-1002", "Teclado Mecanico Keychron", 2, new BigDecimal("170.00"),
                        "Constanza Lopez", "En Transito",
                        LocalDate.now().minusDays(1), LocalDate.now().plusDays(3), "admin@pedidos.com"
                ));
                pedidoRepository.save(new PedidoEntity(
                        "PED-1003", "Monitor 4K UltraWide", 1, new BigDecimal("450.00"),
                        "Empresa Cloud SpA", "Pendiente",
                        LocalDate.now().plusDays(1), LocalDate.now().plusDays(5), "admin@pedidos.com"
                ));
                log.info("[DB-CLOUD] Datos iniciales de pedidos sembrados correctamente en la base de datos.");
            }
        } catch (Exception e) {
            log.warn("[DB-CLOUD] No se pudieron sembrar datos iniciales: {}", e.getMessage());
        }
    }

    public List<PedidoEntity> listarTodos() {
        return pedidoRepository.findAll();
    }

    public Optional<PedidoEntity> obtenerPorId(Long id) {
        return pedidoRepository.findById(id);
    }

    @Transactional
    public PedidoEntity crearYDistribuirPedido(PedidoEntity entidad, String usuarioAutenticado) {
        if (entidad.getCodigo() == null || entidad.getCodigo().isBlank()) {
            entidad.setCodigo("PED-" + UUID.randomUUID().toString().substring(0, 4).toUpperCase());
        }
        if (entidad.getCantidad() == null || entidad.getCantidad() < 1) {
            entidad.setCantidad(1);
        }
        if (entidad.getTotal() == null) {
            entidad.setTotal(BigDecimal.valueOf(entidad.getCantidad() * 99.90));
        }
        if (entidad.getCliente() == null || entidad.getCliente().isBlank()) {
            entidad.setCliente(usuarioAutenticado != null ? usuarioAutenticado : "Cliente Cloud");
        }
        if (entidad.getEstado() == null || entidad.getEstado().isBlank()) {
            entidad.setEstado("Pendiente");
        }
        if (entidad.getDespacho() == null) {
            entidad.setDespacho(LocalDate.now().plusDays(1));
        }
        if (entidad.getEntrega() == null) {
            entidad.setEntrega(LocalDate.now().plusDays(5));
        }
        entidad.setCreadoPor(usuarioAutenticado != null ? usuarioAutenticado : "sistema");

        // 1. Persistir en Base de Datos Cloud (JPA)
        PedidoEntity guardado = pedidoRepository.save(entidad);
        log.info("[DB-CLOUD] Pedido persistido: id={}, codigo={}, producto={}",
                guardado.getId(), guardado.getCodigo(), guardado.getProducto());

        // 2. Publicar en arquitectura hibrida de mensajeria (RabbitMQ + SQS + Kafka)
        Pedido dto = new Pedido(guardado.getId(), guardado.getProducto(), guardado.getCantidad(), guardado.getCliente());
        distribuirEnMensajeria(dto);

        return guardado;
    }

    @Transactional
    public Optional<PedidoEntity> actualizarEstado(Long id, String nuevoEstado) {
        return pedidoRepository.findById(id).map(existing -> {
            existing.setEstado(nuevoEstado);
            PedidoEntity actualizado = pedidoRepository.save(existing);

            // Publicar evento de cambio de estado en Kafka
            try {
                PedidoEvent evento = new PedidoEvent(
                        actualizado.getId(), actualizado.getProducto(),
                        actualizado.getCantidad(), actualizado.getCliente(),
                        "PEDIDO_" + nuevoEstado.toUpperCase().replace(" ", "_")
                );
                pedidoKafkaProducer.enviarEventoPedido(evento);
            } catch (Exception e) {
                log.warn("[KAFKA] Error enviando evento de actualizacion: {}", e.getMessage());
            }
            return actualizado;
        });
    }

    @Transactional
    public boolean eliminarPedido(Long id) {
        if (pedidoRepository.existsById(id)) {
            pedidoRepository.deleteById(id);
            log.info("[DB-CLOUD] Pedido id={} eliminado de la base de datos.", id);
            return true;
        }
        return false;
    }

    public PedidoEvent distribuirEnMensajeria(Pedido pedido) {
        long inicio = System.currentTimeMillis();

        // RabbitMQ: colas transaccionales (pedidos, notificaciones, reportes)
        try {
            pedidoProducer.enviarPedido(pedido);
            pedidoProducer.enviarNotificacion(pedido);
            pedidoProducer.enviarReporte(pedido);
        } catch (Exception e) {
            log.warn("[RABBITMQ] No se pudo publicar en RabbitMQ: {}", e.getMessage());
        }

        // AWS SQS (ElasticMQ)
        try {
            pedidoSqsProducer.enviarPedido(pedido);
        } catch (Exception e) {
            log.warn("[SQS] No se pudo publicar en ElasticMQ SQS: {}", e.getMessage());
        }

        // Apache Kafka: Streaming de eventos y telemetria
        PedidoEvent eventoKafka = new PedidoEvent(
                pedido.getId(),
                pedido.getProducto(),
                pedido.getCantidad(),
                pedido.getCliente(),
                "PEDIDO_CREADO"
        );
        try {
            pedidoKafkaProducer.enviarEventoPedido(eventoKafka);
            double latencia = Math.max(5.0, (double) (System.currentTimeMillis() - inicio) + (Math.random() * 10.0));
            MetricaEvent metrica = new MetricaEvent(
                    "TIEMPO_RESPUESTA_ORDEN",
                    Math.round(latencia * 100.0) / 100.0,
                    "ms"
            );
            pedidoKafkaProducer.enviarMetrica(metrica);
        } catch (Exception e) {
            log.warn("[KAFKA] No se pudo publicar en Kafka: {}", e.getMessage());
        }

        return eventoKafka;
    }
}
