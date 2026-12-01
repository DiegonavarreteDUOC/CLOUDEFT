import React, { useEffect, useState } from 'react';
import { obtenerObservabilidad, API_MANAGER_URL } from '../services/pedidoApiService';
import { COGNITO_CONFIG } from '../services/authService';

/**
 * Vista de Observabilidad de la Arquitectura Cloud Native (EFT).
 */
export default function ArchitectureView({ jwt }) {
  const [stats, setStats] = useState(null);

  useEffect(() => {
    obtenerObservabilidad()
      .then(setStats)
      .catch(() => setStats(null));
  }, []);

  return (
    <div>
      <h3 className="fw-bold mb-1">🌐 Observabilidad de Arquitectura Cloud Native</h3>
      <p className="text-muted small mb-4">
        Estado consolidado de los componentes evaluados en la EFT (DSY1107)
      </p>

      <div className="row g-3 mb-4">
        <div className="col-md-4">
          <div className="card border-0 shadow-sm p-3 h-100">
            <h6 className="fw-bold text-primary">🔐 Seguridad IDaaS & API Manager</h6>
            <ul className="small mb-0 ps-3">
              <li>Tenant: <code>{COGNITO_CONFIG.UserPoolId}</code></li>
              <li>API Manager: <code>{API_MANAGER_URL}</code></li>
              <li>JWT activo: <code>{jwt ? `${jwt.slice(0, 24)}...` : 'N/A'}</code></li>
            </ul>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card border-0 shadow-sm p-3 h-100">
            <h6 className="fw-bold text-warning">🐇 Clúster RabbitMQ (2 Nodos HA)</h6>
            <ul className="small mb-0 ps-3">
              <li>Nodos: <code>rabbit@rabbitmq1</code> + <code>rabbit@rabbitmq2</code></li>
              <li>Exchanges: <code>pedidos.direct</code> & <code>pedidos.topic</code></li>
              <li>Colas + DLQ: 3 principales + 3 DLQs con logger</li>
              <li>DLQ Logs capturados: <strong>{stats?.rabbitmqDlqLogsRegistrados ?? 0}</strong></li>
            </ul>
          </div>
        </div>

        <div className="col-md-4">
          <div className="card border-0 shadow-sm p-3 h-100">
            <h6 className="fw-bold text-success">⚡ Apache Kafka (3 ZK + 3 Brokers)</h6>
            <ul className="small mb-0 ps-3">
              <li>Tópicos (3p/3r): <code>pedidos.eventos</code>, <code>pedidos.metricas</code></li>
              <li>Analítica procesada: <strong>{stats?.kafkaPedidosAnalitica ?? 0}</strong> pedidos</li>
              <li>Auditoría procesada: <strong>{stats?.kafkaEventosAuditados ?? 0}</strong> eventos</li>
              <li>DLT fallos aislados: <strong>{stats?.kafkaDltFallosRegistrados ?? 0}</strong></li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
