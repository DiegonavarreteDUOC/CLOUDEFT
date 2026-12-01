package com.example.rabbitadmin.controller;

import com.example.rabbitadmin.dto.KafkaTopicConfigUpdateRequest;
import com.example.rabbitadmin.dto.KafkaTopicRequest;
import com.example.rabbitadmin.service.KafkaTopicAdminService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;
import java.util.Map;

/**
 * Controlador REST de Administracion Integral de Apache Kafka (EFT DSY1107).
 * Soporta creacion, listado, consulta de configuraciones, modificacion de configuraciones/particiones y eliminacion.
 */
@RestController
@RequestMapping("/admin/kafka/topics")
public class KafkaTopicAdminController {

    private final KafkaTopicAdminService kafkaTopicAdminService;

    public KafkaTopicAdminController(KafkaTopicAdminService kafkaTopicAdminService) {
        this.kafkaTopicAdminService = kafkaTopicAdminService;
    }

    @PostMapping
    public ResponseEntity<String> createTopic(@Valid @RequestBody KafkaTopicRequest request) {
        kafkaTopicAdminService.createTopic(
                request.getName(),
                request.getPartitions(),
                request.getReplicationFactor()
        );
        return ResponseEntity.status(HttpStatus.CREATED)
                .body("Topico '" + request.getName() + "' creado exitosamente en Kafka ("
                        + request.getPartitions() + " particiones, "
                        + request.getReplicationFactor() + " replicas)");
    }

    @GetMapping
    public ResponseEntity<List<Map<String, Object>>> listTopics() {
        return ResponseEntity.ok(kafkaTopicAdminService.listTopics());
    }

    @GetMapping("/{name}/config")
    public ResponseEntity<Map<String, String>> getTopicConfig(@PathVariable String name) {
        return ResponseEntity.ok(kafkaTopicAdminService.getTopicConfigs(name));
    }

    @PutMapping("/{name}/config")
    public ResponseEntity<Map<String, Object>> updateTopicConfig(
            @PathVariable String name,
            @Valid @RequestBody KafkaTopicConfigUpdateRequest request) {
        kafkaTopicAdminService.updateTopicConfigs(name, request.getConfigs());
        return ResponseEntity.ok(Map.of(
                "status", "UPDATED",
                "topic", name,
                "appliedConfigs", request.getConfigs()
        ));
    }

    @PutMapping("/{name}/partitions")
    public ResponseEntity<String> increasePartitions(
            @PathVariable String name,
            @RequestParam int totalPartitions) {
        if (totalPartitions < 1 || totalPartitions > 50) {
            return ResponseEntity.badRequest().body("totalPartitions debe estar entre 1 y 50");
        }
        kafkaTopicAdminService.increasePartitions(name, totalPartitions);
        return ResponseEntity.ok("Particiones del topico '" + name + "' actualizadas a " + totalPartitions);
    }

    @DeleteMapping("/{name}")
    public ResponseEntity<String> deleteTopic(@PathVariable String name) {
        kafkaTopicAdminService.deleteTopic(name);
        return ResponseEntity.ok("Topico '" + name + "' eliminado exitosamente");
    }
}
