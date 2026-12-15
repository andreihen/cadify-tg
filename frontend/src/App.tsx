import DentistPanel from './views/DentistPanel';
import React from 'react';
import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom';
import { useAuth } from './context/AuthContext';
import Layout from './components/Layout';

// Views
import Login from './views/Login';
import Dashboard from './views/Dashboard';
import NovoPedido from './views/NovoPedido';
import DetalhesPedido from './views/DetalhesPedido';
import Usuarios from './views/Usuarios';
import Servicos from './views/Servicos';
import Configuracoes from './views/Configuracoes';
import Welcome from './views/Welcome';
import Perfil from './views/Perfil';
import Financeiro from './views/Financeiro';

// Protected Route Guard
const ProtectedRoute: React.FC<{ children: React.ReactNode; roles?: string[] }> = ({ children, roles }) => {
  const { isAuthenticated, loading, user } = useAuth();

  if (loading) {
    return (
      <div style={{
        display: 'flex',
        minHeight: '100vh',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: 'var(--bg-base)',
        color: 'var(--text-muted)'
      }}>
        Iniciando sessão segura...
      </div>
    );
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  if (roles && user && !roles.includes(user.role)) {
    return <Navigate to="/inicio" replace />;
  }

  return <Layout>{children}</Layout>;
};

// Login Route Guard (redirects logged-in users back to dashboard)
const LoginRoute: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { isAuthenticated, loading } = useAuth();

  if (loading) return null;

  if (isAuthenticated) {
    return <Navigate to="/inicio" replace />;
  }

  return <>{children}</>;
};

function App() {
  return (
    <Router>
      <Routes>
        {/* Public auth route */}
        <Route
          path="/login"
          element={
            <LoginRoute>
              <Login />
            </LoginRoute>
          }
        />

        {/* Protected app routes */}
        <Route path="/inicio" element={<ProtectedRoute><Welcome /></ProtectedRoute>} />
        <Route path="/historico" element={<ProtectedRoute roles={['DENTISTA']}><DentistPanel history /></ProtectedRoute>} />
        <Route path="/perfil" element={<ProtectedRoute><Perfil /></ProtectedRoute>} />
        <Route path="/financeiro" element={<ProtectedRoute roles={['DENTISTA', 'GESTOR', 'ADMIN']}><Financeiro /></ProtectedRoute>} />
        <Route
          path="/dashboard"
          element={
            <ProtectedRoute>
              <Dashboard />
            </ProtectedRoute>
          }
        />

        <Route
          path="/pedidos/novo"
          element={
            <ProtectedRoute roles={['DENTISTA']}>
              <NovoPedido />
            </ProtectedRoute>
          }
        />

        <Route
          path="/pedidos/:id/editar"
          element={
            <ProtectedRoute roles={['DENTISTA', 'GESTOR', 'ADMIN']}>
              <NovoPedido />
            </ProtectedRoute>
          }
        />


        <Route
          path="/pedidos/:id"
          element={
            <ProtectedRoute>
              <DetalhesPedido />
            </ProtectedRoute>
          }
        />

        <Route
          path="/usuarios"
          element={
            <ProtectedRoute roles={['GESTOR', 'ADMIN']}>
              <Usuarios />
            </ProtectedRoute>
          }
        />

        <Route
          path="/servicos"
          element={
            <ProtectedRoute roles={['GESTOR', 'ADMIN']}>
              <Servicos />
            </ProtectedRoute>
          }
        />

        <Route
          path="/casos"
          element={<Navigate to="/dashboard" replace />}
        />

        <Route
          path="/configuracoes"
          element={
            <ProtectedRoute roles={['GESTOR', 'ADMIN']}>
              <Configuracoes />
            </ProtectedRoute>
          }
        />

        {/* Fallback redirects */}
        <Route path="/" element={<Navigate to="/inicio" replace />} />
        <Route path="*" element={<Navigate to="/inicio" replace />} />
      </Routes>
    </Router>
  );
}

export default App;
