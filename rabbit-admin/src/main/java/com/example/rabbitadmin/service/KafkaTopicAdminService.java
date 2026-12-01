package com.example.rabbitadmin.service;

import org.apache.kafka.clients.admin.*;
import org.apache.kafka.common.config.ConfigResource;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.kafka.core.KafkaAdmin;
import org.springframework.stereotype.Service;

import java.util.*;
import java.util.concurrent.TimeUnit;

/**
 * Servicio Administrador de Apache Kafka (EFT DSY1107).
 * Permite la creacion, consulta, modificacion de configuraciones/particiones y eliminacion de topicos.
 */
@Service
public class KafkaTopicAdminService {

    private static final Logger log = LoggerFactory.getLogger(KafkaTopicAdminService.class);

    private final KafkaAdmin kafkaAdmin;

    public KafkaTopicAdminService(KafkaAdmin kafkaAdmin) {
        this.kafkaAdmin = kafkaAdmin;
    }

    private AdminClient getAdminClient() {
        return AdminClient.create(kafkaAdmin.getConfigurationProperties());
    }

    public void createTopic(String name, int partitions, short replicationFactor) {
        try (AdminClient client = getAdminClient()) {
            NewTopic newTopic = new NewTopic(name, partitions, replicationFactor);
            client.createTopics(Collections.singletonList(newTopic)).all().get(10, TimeUnit.SECONDS);
            log.info("[KAFKA-ADMIN] Topico '{}' creado exitosamente con {} particiones y {} replicas",
                    name, partitions, replicationFactor);
        } catch (Exception e) {
            log.error("[KAFKA-ADMIN] Error al crear topico '{}': {}", name, e.getMessage());
            throw new RuntimeException("Error al crear topico en Kafka: " + e.getMessage(), e);
        }
    }

    public List<Map<String, Object>> listTopics() {
        try (AdminClient client = getAdminClient()) {
            Set<String> names = client.listTopics().names().get(10, TimeUnit.SECONDS);
            DescribeTopicsResult describeResult = client.describeTopics(names);
            Map<String, TopicDescription> descriptions = describeResult.allTopicNames().get(10, TimeUnit.SECONDS);

            List<Map<String, Object>> result = new ArrayList<>();
            for (Map.Entry<String, TopicDescription> entry : descriptions.entrySet()) {
                TopicDescription desc = entry.getValue();
                Map<String, Object> topicInfo = new LinkedHashMap<>();
                topicInfo.put("name", desc.name());
                topicInfo.put("partitionsCount", desc.partitions().size());
                topicInfo.put("isInternal", desc.isInternal());
                int replicaCount = desc.partitions().isEmpty() ? 0 : desc.partitions().get(0).replicas().size();
                topicInfo.put("replicationFactor", replicaCount);
                result.add(topicInfo);
            }
            return result;
        } catch (Exception e) {
            log.error("[KAFKA-ADMIN] Error al listar topicos: {}", e.getMessage());
            throw new RuntimeException("Error al listar topicos de Kafka: " + e.getMessage(), e);
        }
    }

    public Map<String, String> getTopicConfigs(String name) {
        try (AdminClient client = getAdminClient()) {
            ConfigResource resource = new ConfigResource(ConfigResource.Type.TOPIC, name);
            DescribeConfigsResult describeConfigsResult = client.describeConfigs(Collections.singletonList(resource));
            Config config = describeConfigsResult.all().get(10, TimeUnit.SECONDS).get(resource);

            Map<String, String> result = new TreeMap<>();
            if (config != null) {
                for (ConfigEntry entry : config.entries()) {
                    if (!entry.isDefault() || entry.name().equals("retention.ms")
                            || entry.name().equals("cleanup.policy")
                            || entry.name().equals("min.insync.replicas")) {
                        result.put(entry.name(), entry.value());
                    }
                }
            }
            return result;
        } catch (Exception e) {
            log.error("[KAFKA-ADMIN] Error al consultar configuracion del topico '{}': {}", name, e.getMessage());
            throw new RuntimeException("Error al consultar configuracion de Kafka: " + e.getMessage(), e);
        }
    }

    public void updateTopicConfigs(String name, Map<String, String> newConfigs) {
        try (AdminClient client = getAdminClient()) {
            ConfigResource resource = new ConfigResource(ConfigResource.Type.TOPIC, name);
            Collection<AlterConfigOp> ops = new ArrayList<>();
            for (Map.Entry<String, String> entry : newConfigs.entrySet()) {
                ops.add(new AlterConfigOp(new ConfigEntry(entry.getKey(), entry.getValue()), AlterConfigOp.OpType.SET));
            }
            client.incrementalAlterConfigs(Collections.singletonMap(resource, ops)).all().get(10, TimeUnit.SECONDS);
            log.info("[KAFKA-ADMIN] Configuracion del topico '{}' actualizada: {}", name, newConfigs);
        } catch (Exception e) {
            log.error("[KAFKA-ADMIN] Error al modificar configuracion del topico '{}': {}", name, e.getMessage());
            throw new RuntimeException("Error al modificar configuracion del topico en Kafka: " + e.getMessage(), e);
        }
    }

    public void increasePartitions(String name, int totalPartitions) {
        try (AdminClient client = getAdminClient()) {
            Map<String, NewPartitions> newPartitionsMap = Collections.singletonMap(
                    name, NewPartitions.increaseTo(totalPartitions)
            );
            client.createPartitions(newPartitionsMap).all().get(10, TimeUnit.SECONDS);
            log.info("[KAFKA-ADMIN] Particiones del topico '{}' aumentadas a {}", name, totalPartitions);
        } catch (Exception e) {
            log.error("[KAFKA-ADMIN] Error al aumentar particiones del topico '{}': {}", name, e.getMessage());
            throw new RuntimeException("Error al aumentar particiones en Kafka: " + e.getMessage(), e);
        }
    }

    public void deleteTopic(String name) {
        try (AdminClient client = getAdminClient()) {
            client.deleteTopics(Collections.singletonList(name)).all().get(10, TimeUnit.SECONDS);
            log.info("[KAFKA-ADMIN] Topico '{}' eliminado", name);
        } catch (Exception e) {
            log.error("[KAFKA-ADMIN] Error al eliminar topico '{}': {}", name, e.getMessage());
            throw new RuntimeException("Error al eliminar topico de Kafka: " + e.getMessage(), e);
        }
    }
}
