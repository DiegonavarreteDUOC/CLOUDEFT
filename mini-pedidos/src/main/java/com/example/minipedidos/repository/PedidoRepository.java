package com.example.minipedidos.repository;

import com.example.minipedidos.entity.PedidoEntity;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import java.util.List;
import java.util.Optional;

/**
 * Repositorio Spring Data JPA para operaciones CRUD sobre la Base de Datos Cloud.
 */
@Repository
public interface PedidoRepository extends JpaRepository<PedidoEntity, Long> {

    Optional<PedidoEntity> findByCodigo(String codigo);

    List<PedidoEntity> findByEstado(String estado);

    List<PedidoEntity> findByClienteContainingIgnoreCase(String cliente);
}
