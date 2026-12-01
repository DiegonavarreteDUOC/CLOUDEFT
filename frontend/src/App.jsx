import React, { useState } from 'react';
import 'bootstrap/dist/css/bootstrap.min.css';
import { loginWithCognito, logoutFromCognito } from './services/authService';
import {
  listarPedidos,
  crearPedidoApi,
  actualizarEstadoPedidoApi,
  eliminarPedidoApi,
} from './services/pedidoApiService';
import LoginView from './components/LoginView';
import Sidebar from './components/Sidebar';
import DashboardView from './components/DashboardView';
import CreateOrderView from './components/CreateOrderView';
import ArchitectureView from './components/ArchitectureView';

const PEDIDOS_RESPALDO = [
  { id: 1, codigo: 'PED-1001', producto: 'Laptop AWS Cloud', cantidad: 1, total: 1200.5, cliente: 'Diego Navarrete', estado: 'Entregado', despacho: '2026-11-25', entrega: '2026-11-29' },
  { id: 2, codigo: 'PED-1002', producto: 'Teclado Mecánico Keychron', cantidad: 2, total: 170.0, cliente: 'Constanza López', estado: 'En Tránsito', despacho: '2026-11-29', entrega: '2026-12-03' },
  { id: 3, codigo: 'PED-1003', producto: 'Monitor 4K UltraWide', cantidad: 1, total: 450.0, cliente: 'Empresa Cloud SpA', estado: 'Pendiente', despacho: '2026-12-01', entrega: '2026-12-05' },
];

export default function App() {
  const [email, setEmail] = useState('');
  const [token, setToken] = useState(null);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');
  const [vista, setVista] = useState('dashboard');
  const [pedidos, setPedidos] = useState(PEDIDOS_RESPALDO);
  const [backendOk, setBackendOk] = useState(false);

  const handleLogin = async (userEmail, password) => {
    setLoading(true);
    setErrorMsg('');
    try {
      const { idToken } = await loginWithCognito(userEmail, password);
      setEmail(userEmail);
      setToken(idToken);

      try {
        const data = await listarPedidos(idToken);
        if (Array.isArray(data)) {
          setPedidos(data);
          setBackendOk(true);
        }
      } catch {
        setBackendOk(false);
      }
    } catch (err) {
      setErrorMsg(err?.message || 'Error de autenticación en AWS Cognito');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    logoutFromCognito();
    setToken(null);
    setEmail('');
    setVista('dashboard');
  };

  const handleCrearPedido = async (nuevoData) => {
    if (token && backendOk) {
      try {
        const creado = await crearPedidoApi(token, nuevoData);
        setPedidos((prev) => [...prev, creado]);
        setVista('dashboard');
        return;
      } catch {
        // fallback local si backend no esta accesible
      }
    }
    const hoy = new Date();
    const desp = new Date(hoy); desp.setDate(hoy.getDate() + 1);
    const entr = new Date(hoy); entr.setDate(hoy.getDate() + 5);
    setPedidos((prev) => [
      ...prev,
      {
        id: Date.now(),
        codigo: 'PED-' + Math.random().toString(36).slice(2, 6).toUpperCase(),
        ...nuevoData,
        estado: 'Pendiente',
        despacho: desp.toISOString().slice(0, 10),
        entrega: entr.toISOString().slice(0, 10),
      },
    ]);
    setVista('dashboard');
  };

  const handleCambiarEstado = async (id, nuevoEstado) => {
    if (token && backendOk) {
      try {
        const actualizado = await actualizarEstadoPedidoApi(token, id, nuevoEstado);
        setPedidos((prev) => prev.map((p) => (p.id === id ? actualizado : p)));
        return;
      } catch {
        // fallback
      }
    }
    setPedidos((prev) => prev.map((p) => (p.id === id ? { ...p, estado: nuevoEstado } : p)));
  };

  const handleEliminar = async (id) => {
    if (token && backendOk) {
      try {
        await eliminarPedidoApi(token, id);
      } catch {
        // fallback
      }
    }
    setPedidos((prev) => prev.filter((p) => p.id !== id));
  };

  if (!token) {
    return <LoginView onLogin={handleLogin} loading={loading} errorMsg={errorMsg} />;
  }

  return (
    <div className="d-flex bg-light" style={{ minHeight: '100vh' }}>
      <Sidebar email={email} vista={vista} setVista={setVista} onLogout={handleLogout} />
      <main className="flex-grow-1 p-4">
        {vista === 'dashboard' && (
          <DashboardView
            pedidos={pedidos}
            backendOk={backendOk}
            onCambiarEstado={handleCambiarEstado}
            onEliminar={handleEliminar}
            onNuevoPedido={() => setVista('crear')}
          />
        )}
        {vista === 'crear' && (
          <CreateOrderView
            onSubmitOrder={handleCrearPedido}
            onCancel={() => setVista('dashboard')}
          />
        )}
        {vista === 'arquitectura' && <ArchitectureView jwt={token} />}
      </main>
    </div>
  );
}
