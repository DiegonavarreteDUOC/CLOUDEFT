import React, { useState } from 'react';

/**
 * Vista modular para crear un nuevo pedido y distribuirlo en BD Cloud, RabbitMQ y Kafka.
 */
export default function CreateOrderView({ onSubmitOrder, onCancel }) {
  const [producto, setProducto] = useState('');
  const [cantidad, setCantidad] = useState(1);
  const [total, setTotal] = useState('');
  const [cliente, setCliente] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    onSubmitOrder({
      producto,
      cantidad: parseInt(cantidad, 10) || 1,
      total: parseFloat(total) || 0,
      cliente: cliente || 'Cliente Web',
    });
    setProducto('');
    setCantidad(1);
    setTotal('');
    setCliente('');
  };

  return (
    <div className="card border-0 shadow-sm" style={{ maxWidth: '620px' }}>
      <div className="card-header bg-white fw-bold py-3">
        ➕ Registrar Nuevo Pedido en Arquitectura Cloud Native
      </div>
      <div className="card-body p-4">
        <p className="text-muted small mb-4">
          Al confirmar, el pedido se persiste en la Base de Datos Cloud (JPA) y dispara eventos
          asíncronos hacia el clúster RabbitMQ, AWS SQS y Apache Kafka.
        </p>

        <form onSubmit={handleSubmit}>
          <div className="mb-3">
            <label className="form-label fw-semibold">Producto</label>
            <input
              type="text"
              className="form-control"
              value={producto}
              onChange={(e) => setProducto(e.target.value)}
              placeholder="Ej: Servidor Rack Dell PowerEdge"
              required
            />
          </div>

          <div className="row g-3 mb-3">
            <div className="col-md-6">
              <label className="form-label fw-semibold">Cantidad</label>
              <input
                type="number"
                min="1"
                className="form-control"
                value={cantidad}
                onChange={(e) => setCantidad(e.target.value)}
                required
              />
            </div>
            <div className="col-md-6">
              <label className="form-label fw-semibold">Total (USD)</label>
              <input
                type="number"
                step="0.01"
                min="1"
                className="form-control"
                value={total}
                onChange={(e) => setTotal(e.target.value)}
                placeholder="450.00"
                required
              />
            </div>
          </div>

          <div className="mb-4">
            <label className="form-label fw-semibold">Cliente</label>
            <input
              type="text"
              className="form-control"
              value={cliente}
              onChange={(e) => setCliente(e.target.value)}
              placeholder="Ej: Diego Navarrete"
              required
            />
          </div>

          <div className="d-flex gap-2">
            <button type="submit" className="btn btn-primary fw-semibold px-4">
              💾 Guardar y Publicar Eventos
            </button>
            <button type="button" className="btn btn-outline-secondary" onClick={onCancel}>
              Cancelar
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
