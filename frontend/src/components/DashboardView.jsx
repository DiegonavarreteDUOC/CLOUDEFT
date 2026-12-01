import React from 'react';
import { API_MANAGER_URL } from '../services/pedidoApiService';

/**
 * Vista principal Dashboard: KPIs + Tabla de pedidos consumidos via API Manager con JWT.
 */
export default function DashboardView({ pedidos, backendOk, onCambiarEstado, onEliminar, onNuevoPedido }) {
  const entregados = pedidos.filter((p) => p.estado === 'Entregado').length;
  const enTransito = pedidos.filter((p) => p.estado === 'En Transito' || p.estado === 'En Tránsito').length;
  const pendientes = pedidos.filter((p) => p.estado === 'Pendiente').length;

  const getBadge = (estado) => {
    if (estado === 'Entregado') return 'bg-success';
    if (estado === 'En Transito' || estado === 'En Tránsito') return 'bg-warning text-dark';
    return 'bg-primary';
  };

  return (
    <div>
      <div className="d-flex justify-content-between align-items-center mb-4">
        <div>
          <h3 className="fw-bold mb-0">Panel de Gestión de Pedidos</h3>
          <small className="text-muted">
            API Manager: <code>{API_MANAGER_URL}/api/pedidos</code> •{' '}
            {backendOk ? (
              <span className="text-success fw-semibold">Conectado (JWT Validado)</span>
            ) : (
              <span className="text-warning fw-semibold">Modo Respaldo Local</span>
            )}
          </small>
        </div>
        <button className="btn btn-primary fw-semibold" onClick={onNuevoPedido}>
          ➕ Crear Pedido
        </button>
      </div>

      {/* KPIs */}
      <div className="row g-3 mb-4">
        <div className="col-md-3">
          <div className="card border-0 shadow-sm p-3">
            <span className="text-muted small">Total Pedidos</span>
            <h2 className="fw-bold mb-0">{pedidos.length}</h2>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card border-0 shadow-sm p-3">
            <span className="text-muted small">Entregados</span>
            <h2 className="fw-bold text-success mb-0">{entregados}</h2>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card border-0 shadow-sm p-3">
            <span className="text-muted small">En Tránsito</span>
            <h2 className="fw-bold text-warning mb-0">{enTransito}</h2>
          </div>
        </div>
        <div className="col-md-3">
          <div className="card border-0 shadow-sm p-3">
            <span className="text-muted small">Pendientes</span>
            <h2 className="fw-bold text-primary mb-0">{pendientes}</h2>
          </div>
        </div>
      </div>

      {/* Tabla */}
      <div className="card border-0 shadow-sm">
        <div className="card-header bg-white fw-bold py-3">
          📦 Registro de Pedidos (BD Cloud + RabbitMQ + Kafka)
        </div>
        <div className="table-responsive">
          <table className="table table-hover align-middle mb-0">
            <thead className="table-light">
              <tr>
                <th>Código</th>
                <th>Producto</th>
                <th>Cliente</th>
                <th>Cant.</th>
                <th>Total</th>
                <th>Despacho</th>
                <th>Entrega</th>
                <th>Estado</th>
                <th>Acciones</th>
              </tr>
            </thead>
            <tbody>
              {pedidos.map((p) => (
                <tr key={p.id || p.codigo}>
                  <td><code>{p.codigo || p.id}</code></td>
                  <td className="fw-semibold">{p.producto}</td>
                  <td>{p.cliente || 'Cliente Cloud'}</td>
                  <td>{p.cantidad || 1}</td>
                  <td>${Number(p.total || 0).toFixed(2)}</td>
                  <td>{p.despacho || '-'}</td>
                  <td>{p.entrega || '-'}</td>
                  <td>
                    <span className={`badge ${getBadge(p.estado)}`}>{p.estado}</span>
                  </td>
                  <td>
                    <button
                      className="btn btn-sm btn-outline-success me-1"
                      title="Marcar Entregado"
                      onClick={() => onCambiarEstado(p.id, 'Entregado')}
                    >
                      ✔
                    </button>
                    <button
                      className="btn btn-sm btn-outline-danger"
                      title="Eliminar"
                      onClick={() => onEliminar(p.id)}
                    >
                      🗑
                    </button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
