import React from 'react';

/**
 * Barra lateral de navegacion modular.
 */
export default function Sidebar({ email, vista, setVista, onLogout }) {
  return (
    <div
      className="bg-dark text-white d-flex flex-column p-3"
      style={{ width: '250px', minHeight: '100vh' }}
    >
      <h5 className="fw-bold mb-1 mt-2">📦 Pedidos360 EFT</h5>
      <p className="text-info small mb-2" style={{ fontSize: '11px' }}>
        🔐 {email}
      </p>
      <span className="badge bg-success mb-3" style={{ width: 'fit-content', fontSize: '10px' }}>
        JWT Cognito Activo
      </span>
      <hr className="border-secondary" />

      <button
        className={`btn text-start mb-2 ${vista === 'dashboard' ? 'btn-primary' : 'btn-outline-light'}`}
        onClick={() => setVista('dashboard')}
      >
        📊 Dashboard Pedidos
      </button>

      <button
        className={`btn text-start mb-2 ${vista === 'crear' ? 'btn-primary' : 'btn-outline-light'}`}
        onClick={() => setVista('crear')}
      >
        ➕ Nuevo Pedido
      </button>

      <button
        className={`btn text-start mb-2 ${vista === 'arquitectura' ? 'btn-primary' : 'btn-outline-light'}`}
        onClick={() => setVista('arquitectura')}
      >
        🌐 Observabilidad Cloud
      </button>

      <div className="mt-auto">
        <hr className="border-secondary" />
        <button className="btn btn-outline-danger w-100 btn-sm" onClick={onLogout}>
          🚪 Cerrar Sesión
        </button>
      </div>
    </div>
  );
}
