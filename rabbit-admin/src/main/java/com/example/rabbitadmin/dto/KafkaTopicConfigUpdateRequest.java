package com.example.rabbitadmin.dto;

import jakarta.validation.constraints.NotEmpty;

import java.util.Map;

/**
 * DTO para modificacion dinamica de configuraciones de un topico Kafka
 * (ej: retention.ms, cleanup.policy, min.insync.replicas).
 */
public class KafkaTopicConfigUpdateRequest {

    @NotEmpty(message = "Debe especificar al menos una propiedad de configuracion a modificar")
    private Map<String, String> configs;

    public KafkaTopicConfigUpdateRequest() {
    }

    public KafkaTopicConfigUpdateRequest(Map<String, String> configs) {
        this.configs = configs;
    }

    public Map<String, String> getConfigs() {
        return configs;
    }

    public void setConfigs(Map<String, String> configs) {
        this.configs = configs;
    }
}
