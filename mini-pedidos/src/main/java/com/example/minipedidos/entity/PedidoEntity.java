package com.example.minipedidos.entity;

import jakarta.persistence.*;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.time.LocalDateTime;

/**
 * Entidad JPA persistida en Base de Datos Cloud (PostgreSQL RDS / Cloud DB).
 * Mapea el dominio Pedidos con trazabilidad de despacho, entrega y usuario autenticado (JWT).
 */
@Entity
@Table(name = "pedidos")
public class PedidoEntity {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false, unique = true, length = 30)
    private String codigo;

    @NotBlank(message = "El producto no puede estar vacio")
    @Column(nullable = false, length = 150)
    private String producto;

    @NotNull(message = "La cantidad es obligatoria")
    @Min(value = 1, message = "La cantidad debe ser mayor que cero")
    @Column(nullable = false)
    private Integer cantidad = 1;

    @Column(nullable = false, precision = 12, scale = 2)
    private BigDecimal total = BigDecimal.ZERO;

    @NotBlank(message = "El cliente no puede estar vacio")
    @Column(nullable = false, length = 120)
    private String cliente;

    @Column(nullable = false, length = 40)
    private String estado = "Pendiente";

    @Column(name = "fecha_despacho")
    private LocalDate despacho;

    @Column(name = "fecha_entrega")
    private LocalDate entrega;

    @Column(name = "creado_por", length = 120)
    private String creadoPor;

    @Column(name = "fecha_creacion", nullable = false)
    private LocalDateTime fechaCreacion;

    public PedidoEntity() {
        this.fechaCreacion = LocalDateTime.now();
    }

    public PedidoEntity(String codigo, String producto, Integer cantidad, BigDecimal total,
                        String cliente, String estado, LocalDate despacho, LocalDate entrega, String creadoPor) {
        this.codigo = codigo;
        this.producto = producto;
        this.cantidad = cantidad;
        this.total = total;
        this.cliente = cliente;
        this.estado = estado;
        this.despacho = despacho;
        this.entrega = entrega;
        this.creadoPor = creadoPor;
        this.fechaCreacion = LocalDateTime.now();
    }

    public Long getId() { return id; }
    public void setId(Long id) { this.id = id; }

    public String getCodigo() { return codigo; }
    public void setCodigo(String codigo) { this.codigo = codigo; }

    public String getProducto() { return producto; }
    public void setProducto(String producto) { this.producto = producto; }

    public Integer getCantidad() { return cantidad; }
    public void setCantidad(Integer cantidad) { this.cantidad = cantidad; }

    public BigDecimal getTotal() { return total; }
    public void setTotal(BigDecimal total) { this.total = total; }

    public String getCliente() { return cliente; }
    public void setCliente(String cliente) { this.cliente = cliente; }

    public String getEstado() { return estado; }
    public void setEstado(String estado) { this.estado = estado; }

    public LocalDate getDespacho() { return despacho; }
    public void setDespacho(LocalDate despacho) { this.despacho = despacho; }

    public LocalDate getEntrega() { return entrega; }
    public void setEntrega(LocalDate entrega) { this.entrega = entrega; }

    public String getCreadoPor() { return creadoPor; }
    public void setCreadoPor(String creadoPor) { this.creadoPor = creadoPor; }

    public LocalDateTime getFechaCreacion() { return fechaCreacion; }
    public void setFechaCreacion(LocalDateTime fechaCreacion) { this.fechaCreacion = fechaCreacion; }
}
