import React, { useState } from 'react';
import { COGNITO_CONFIG } from '../services/authService';

/**
 * Vista de inicio de sesion segura mediante IDaaS (AWS Cognito OAuth 2.0 / OIDC).
 */
export default function LoginView({ onLogin, loading, errorMsg }) {
  const [email, setEmail] = useState('admin@pedidos.com');
  const [password, setPassword] = useState('');

  const handleSubmit = (e) => {
    e.preventDefault();
    onLogin(email, password);
  };

  return (
    <div
      style={{ background: 'linear-gradient(135deg, #0d1117 60%, #161b22 100%)', minHeight: '100vh' }}
      className="d-flex align-items-center justify-content-center p-3"
    >
      <div className="card shadow-lg border-0" style={{ width: '430px', borderRadius: '16px' }}>
        <div className="card-body p-5">
          <div className="text-center mb-3">
            <span className="badge bg-primary mb-2">DSY1107 • Cloud Native EFT</span>
            <h3 className="fw-bold mb-1">Pedidos360 Cloud</h3>
            <p className="text-muted small mb-0">
              Autenticación IDaaS con AWS Cognito (OAuth 2.0 / OIDC)
            </p>
          </div>

          {errorMsg && (
            <div className="alert alert-danger py-2 small" role="alert">
              {errorMsg}
            </div>
          )}

          <form onSubmit={handleSubmit}>
            <div className="mb-3">
              <label className="form-label fw-semibold">Correo Electrónico</label>
              <input
                type="email"
                className="form-control"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="admin@pedidos.com"
                required
              />
            </div>

            <div className="mb-4">
              <label className="form-label fw-semibold">Contraseña</label>
              <input
                type="password"
                className="form-control"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                placeholder="••••••••"
                required
              />
            </div>

            <button
              type="submit"
              disabled={loading}
              className="btn btn-dark w-100 fw-bold py-2"
            >
              {loading ? 'Validando con AWS Cognito...' : '🔐 Iniciar Sesión con Cognito'}
            </button>
          </form>

          <hr className="my-4" />
          <div className="text-muted" style={{ fontSize: '11px' }}>
            <div><strong>Tenant User Pool:</strong> <code>{COGNITO_CONFIG.UserPoolId}</code></div>
            <div><strong>Región AWS:</strong> <code>{COGNITO_CONFIG.Region}</code></div>
          </div>
        </div>
      </div>
    </div>
  );
}
