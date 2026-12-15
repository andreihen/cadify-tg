import { NotificationPreferences } from '../components/Notifications';
import { useEffect, useState, type FormEvent } from 'react';
import { Save, UserRound } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import PageHeader from '../components/PageHeader';
import api from '../services/api';
import { apiError } from '../services/orders';

export default function Perfil() {
  const { user, updateUser } = useAuth();
  const [name, setName] = useState(user?.first_name || '');
  const [email, setEmail] = useState(user?.email || '');
  const [phone, setPhone] = useState(user?.telefone || '');
  const [cro, setCro] = useState(user?.cro || '');
  const [password, setPassword] = useState('');
  const [confirmation, setConfirmation] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [dirty, setDirty] = useState(false);
  useEffect(() => {
    if (dirty || !user) return;
    setName(user.first_name || '');
    setEmail(user.email || '');
    setPhone(user.telefone || '');
    setCro(user.cro || '');
  }, [user, dirty]);
  const save = async (event: FormEvent) => {
    event.preventDefault();
    setError('');
    setSuccess('');
    if (password !== confirmation) {
      setError('As senhas não coincidem.');
      return;
    }
    setBusy(true);
    try {
      const response = await api.patch(`/usuarios/${user!.id}/`, {
        first_name: name.trim(),
        email,
        telefone: phone,
        ...(user?.role === 'DENTISTA' ? { cro: cro.trim() } : {}),
        ...(password ? { password } : {}),
      });
      updateUser(response.data);
      setDirty(false);
      setPassword('');
      setConfirmation('');
      setSuccess('Seu perfil foi atualizado.');
    } catch (err) {
      setError(apiError(err, 'Não foi possível salvar seu perfil.'));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="workspace-page profile-page">
      <PageHeader
        eyebrow="Sua conta"
        title="Meu perfil"
        description="Dados pessoais, registro profissional e segurança da sua conta."
      />
      <section className="workspace-card profile-summary">
        <div className="profile-avatar">
          <UserRound size={26} />
        </div>
        <div>
          <h2>{user?.first_name || user?.username}</h2>
          <p className="muted">
            {user?.role === 'ADMIN'
              ? 'Administrador geral'
              : user?.role === 'DENTISTA'
                ? 'Cliente / laboratório'
                : user?.role === 'GESTOR'
                  ? 'Gestor'
                  : 'Operador'}{' '}
            · @{user?.username}
          </p>
        </div>
        <span className="dentist-status dentist-status-finalizado">
          {user?.cadastro_confirmado ? 'Cadastro confirmado' : 'Cadastro em análise'}
        </span>
      </section>
      {error && (
        <p className="notice error" role="alert">
          {error}
        </p>
      )}
      {success && (
        <p className="notice success" role="status">
          {success}
        </p>
      )}
      <NotificationPreferences />
      <form onSubmit={save} onChange={() => setDirty(true)} className="workspace-card profile-form">
        <h2>Informações pessoais</h2>
        <div className="responsive-two-column">
          <label className="form-group">
            <span className="form-label">Nome</span>
            <input
              className="form-control"
              autoComplete="name"
              maxLength={150}
              value={name}
              onChange={(e) => setName(e.target.value)}
            />
          </label>
          <label className="form-group">
            <span className="form-label">E-mail</span>
            <input
              type="email"
              className="form-control"
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label className="form-group">
            <span className="form-label">Telefone</span>
            <input
              type="tel"
              className="form-control"
              autoComplete="tel"
              maxLength={20}
              value={phone}
              onChange={(e) => setPhone(e.target.value)}
            />
          </label>
          {user?.role === 'DENTISTA' && (
            <label className="form-group">
              <span className="form-label">Registro profissional (CRO)</span>
              <input
                required
                className="form-control"
                maxLength={20}
                value={cro}
                onChange={(e) => setCro(e.target.value)}
              />
            </label>
          )}
        </div>
        <h2>Segurança da conta</h2>
        <p className="muted">Para alterar a senha, preencha os dois campos abaixo.</p>
        <div className="responsive-two-column">
          <label className="form-group">
            <span className="form-label">Nova senha</span>
            <input
              type="password"
              autoComplete="new-password"
              className="form-control"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <label className="form-group">
            <span className="form-label">Confirmar nova senha</span>
            <input
              type="password"
              autoComplete="new-password"
              className="form-control"
              value={confirmation}
              onChange={(e) => setConfirmation(e.target.value)}
            />
          </label>
        </div>
        <div>
          <button className="btn btn-primary" disabled={busy}>
            <Save size={17} />
            {busy ? 'Salvando...' : 'Salvar perfil'}
          </button>
        </div>
      </form>
    </div>
  );
}
