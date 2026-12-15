import React, { useEffect, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { LayoutDashboard, House, Wallet, UserRound, Users, LogOut, Database, Settings, Menu, X, ChevronDown } from 'lucide-react';
import Brand from './Brand';

interface LayoutProps {
  children: React.ReactNode;
}

const Layout: React.FC<LayoutProps> = ({ children }) => {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [menuOpen, setMenuOpen] = useState(false);
  const [adminOpen, setAdminOpen] = useState(['/configuracoes', '/usuarios', '/servicos', '/financeiro'].includes(location.pathname));

  useEffect(() => {
    setMenuOpen(false);
  }, [location.pathname]);

  useEffect(() => {
    if (!menuOpen) return;
    const closeOnEscape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setMenuOpen(false);
    };
    window.addEventListener('keydown', closeOnEscape);
    return () => window.removeEventListener('keydown', closeOnEscape);
  }, [menuOpen]);

  if (!user) return <>{children}</>;

  const menuItems = [
    { label: 'Início', path: '/inicio', icon: <House size={20} />, roles: ['DENTISTA', 'OPERADOR', 'GESTOR', 'ADMIN'] },
    {
      label: user.role === 'OPERADOR' ? 'Minha fila' : user.role === 'DENTISTA' ? 'Painel de serviços' : 'Fila de serviços',
      path: '/dashboard',
      icon: <LayoutDashboard size={20} />,
      roles: ['DENTISTA', 'OPERADOR', 'GESTOR', 'ADMIN'],
    },
    {label:'Histórico',path:'/historico',icon:<Database size={20}/>,roles:['DENTISTA']},
    {
      label: 'Financeiro',
      path: '/financeiro',
      icon: <Wallet size={20} />,
      roles: ['DENTISTA'],
    },
    {
      label: 'Meu perfil',
      path: '/perfil',
      icon: <UserRound size={20} />,
      roles: ['DENTISTA', 'OPERADOR', 'GESTOR', 'ADMIN'],
    },

  ];

  const filteredMenu = menuItems.filter(
    (item) => item.roles.includes(user.role || '')
  );

  return (
    <div className="app-container">
      <header className="mobile-app-header">
        <Brand compact />
        <button
          type="button"
          className="mobile-menu-toggle"
          aria-label={menuOpen ? 'Fechar menu' : 'Abrir menu'}
          aria-expanded={menuOpen}
          aria-controls="app-navigation"
          onClick={() => setMenuOpen(!menuOpen)}
        >
          {menuOpen ? <X size={22} /> : <Menu size={22} />}
        </button>
      </header>
      {menuOpen && <button type="button" className="sidebar-scrim" aria-label="Fechar menu" onClick={() => setMenuOpen(false)} />}
      <aside id="app-navigation" className={`sidebar ${menuOpen ? 'sidebar-open' : ''}`}>
        <div className="sidebar-main">
          <Brand compact className="sidebar-logo" />

          <nav>
            <ul className="sidebar-menu">
              {filteredMenu.map((item) => {
                const isActive = location.pathname === item.path || (item.path === '/dashboard' && location.pathname.startsWith('/pedidos/'));
                return (
                  <li key={item.path}>
                    <button
                      onClick={() => { setMenuOpen(false); navigate(item.path); }}
                      className={`sidebar-link ${isActive ? 'active' : ''}`}
                      aria-current={isActive ? 'page' : undefined}
                      style={{
                        background: 'transparent',
                        border: 'none',
                        width: '100%',
                        textAlign: 'left',
                      }}
                    >
                      {item.icon}
                      <span>{item.label}</span>
                    </button>
                  </li>
                );
              })}
              {['GESTOR', 'ADMIN'].includes(user.role) && <li className="admin-menu">
                <button className="sidebar-link" aria-expanded={adminOpen} aria-controls="admin-navigation" onClick={() => setAdminOpen(!adminOpen)}><Settings size={20} /><span>Administração</span><ChevronDown size={15} className={adminOpen ? 'rotated' : ''} /></button>
                {adminOpen && <ul id="admin-navigation" className="sidebar-menu admin-submenu">{[
                  { path: '/configuracoes', label: 'Configurações', icon: <Settings size={17} /> },
                  { path: '/usuarios', label: 'Usuários', icon: <Users size={17} /> },
                  { path: '/servicos', label: 'Serviços e valores', icon: <Database size={17} /> },
                  { path: '/financeiro', label: 'Financeiro geral', icon: <Wallet size={17} /> },
                ].map(item => <li key={item.path}><button className={`sidebar-link ${location.pathname === item.path ? 'active' : ''}`} aria-current={location.pathname === item.path ? 'page' : undefined} onClick={() => navigate(item.path)}>{item.icon}<span>{item.label}</span></button></li>)}</ul>}
              </li>}
            </ul>
          </nav>
        </div>

        <div className="sidebar-footer">
          <div className="user-profile-summary">
            <div className="user-avatar">
              {user.first_name ? user.first_name[0].toUpperCase() : user.username[0].toUpperCase()}
            </div>
            <div className="user-info">
              <span className="user-name">{user.first_name || user.username}</span>
              <span className="user-role">
                {user.role ? (user.role.charAt(0) + user.role.slice(1).toLowerCase()) : 'Usuário'}
              </span>
            </div>
          </div>

          <button
            onClick={() => {
              logout();
              navigate('/login');
            }}
            className="sidebar-link"
            style={{
              background: 'transparent',
              border: 'none',
              width: '100%',
              textAlign: 'left',
              color: 'var(--status-rework)',
            }}
          >
            <LogOut size={20} />
            <span>Sair</span>
          </button>
        </div>
      </aside>

      <main className="main-content">
        <div className="page-content animate-fade-in">{children}</div>
      </main>
    </div>
  );
};

export default Layout;
