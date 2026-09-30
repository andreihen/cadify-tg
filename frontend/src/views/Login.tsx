import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import { Lock, User, AlertCircle } from 'lucide-react';
import Brand from '../components/Brand';

const Login: React.FC = () => {
  const { login } = useAuth();
  const navigate = useNavigate();

  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setLoading(true);

    try {
      await login(username, password);
      navigate('/dashboard');
    } catch (err: any) {
      console.error(err);
      setError(
        err.response?.data?.detail ||
          'Erro ao autenticar. Verifique seu usuário e senha.'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-intro animate-fade-in">
        <Brand />
        <div className="login-intro-copy">
          <span className="eyebrow">Plataforma laboratorial</span>
          <h1>Do pedido clínico à entrega, sem ruído.</h1>
          <p>Acompanhe casos, prazos e aprovações em um fluxo único entre clínica e laboratório.</p>
        </div>
        <span className="login-signature">Precisão em cada etapa.</span>
      </div>

      <div className="login-panel animate-fade-in">
        <div className="login-card">
          <div className="login-heading">
            <span className="eyebrow">Área restrita</span>
            <h2>Entre na sua conta</h2>
            <p>Use suas credenciais para acessar seus casos.</p>
          </div>

        {error && (
          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '10px',
              background: 'rgba(231, 76, 60, 0.1)',
              border: '1px solid var(--status-rework)',
              borderRadius: 'var(--radius-sm)',
              padding: '12px 16px',
              color: 'var(--status-rework)',
              fontSize: '0.9rem',
            }}
          >
            <AlertCircle size={18} style={{ flexShrink: 0 }} />
            <span>{error}</span>
          </div>
        )}

        <form onSubmit={handleSubmit} className="login-form">
          <div className="form-group">
            <label className="form-label">Usuário</label>
            <div style={{ position: 'relative' }}>
              <User
                size={18}
                style={{
                  position: 'absolute',
                  left: '14px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  color: 'var(--text-muted)',
                }}
              />
              <input
                type="text"
                required
                className="form-control"
                style={{ paddingLeft: '44px' }}
                placeholder="Seu usuário"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
              />
            </div>
          </div>

          <div className="form-group">
            <label className="form-label">Senha</label>
            <div style={{ position: 'relative' }}>
              <Lock
                size={18}
                style={{
                  position: 'absolute',
                  left: '14px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  color: 'var(--text-muted)',
                }}
              />
              <input
                type="password"
                required
                className="form-control"
                style={{ paddingLeft: '44px' }}
                placeholder="Digite sua senha"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
              />
            </div>
          </div>

          <button
            type="submit"
            className="btn btn-primary"
            disabled={loading}
            style={{
              width: '100%',
              padding: '14px',
              fontSize: '1rem',
              marginTop: '4px',
            }}
          >
            {loading ? 'Entrando...' : 'Entrar'}
          </button>
        </form>
        </div>
      </div>
    </div>
  );
};

export default Login;
