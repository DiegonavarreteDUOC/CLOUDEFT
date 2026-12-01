/**
 * Cliente HTTP del Frontend hacia el API Manager (AWS API Gateway / Backend Cloud).
 * Adjunta automaticamente el encabezado Authorization: Bearer <JWT> en cada llamada protegida.
 */
export const API_MANAGER_URL = import.meta.env.VITE_API_MANAGER_URL || 'http://localhost:8080';

function authHeaders(jwt) {
  return {
    'Content-Type': 'application/json',
    Authorization: `Bearer ${jwt}`,
  };
}

export async function listarPedidos(jwt) {
  const res = await fetch(`${API_MANAGER_URL}/api/pedidos`, {
    method: 'GET',
    headers: authHeaders(jwt),
  });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}: Error consultando pedidos via API Manager`);
  }
  return res.json();
}

export async function crearPedidoApi(jwt, pedido) {
  const res = await fetch(`${API_MANAGER_URL}/api/pedidos`, {
    method: 'POST',
    headers: authHeaders(jwt),
    body: JSON.stringify(pedido),
  });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}: Error creando pedido via API Manager`);
  }
  return res.json();
}

export async function actualizarEstadoPedidoApi(jwt, id, estado) {
  const res = await fetch(`${API_MANAGER_URL}/api/pedidos/${id}/estado`, {
    method: 'PUT',
    headers: authHeaders(jwt),
    body: JSON.stringify({ estado }),
  });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}: Error actualizando estado`);
  }
  return res.json();
}

export async function eliminarPedidoApi(jwt, id) {
  const res = await fetch(`${API_MANAGER_URL}/api/pedidos/${id}`, {
    method: 'DELETE',
    headers: authHeaders(jwt),
  });
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}: Error eliminando pedido`);
  }
  return res.json();
}

export async function obtenerObservabilidad() {
  const res = await fetch(`${API_MANAGER_URL}/api/public/observabilidad`);
  if (!res.ok) {
    throw new Error(`HTTP ${res.status}`);
  }
  return res.json();
}
