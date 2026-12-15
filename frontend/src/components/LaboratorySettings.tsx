import { useEffect, useState, type FormEvent } from 'react';
import api from '../services/api';
import { apiError } from '../services/orders';

interface Settings {
  inicio_expediente: string;
  fim_expediente: string;
}
export default function LaboratorySettings() {
  const [settings, setSettings] = useState<Settings | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const load = () => {
    setError('');
    api
      .get<Settings>('/pedidos/configuracao/')
      .then((r) => setSettings(r.data))
      .catch(() => setError('Não foi possível carregar o expediente.'));
  };
  useEffect(load, []);
  const save = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true);
    setError('');
    setSuccess('');
    try {
      setSettings((await api.post<Settings>('/pedidos/configuracao/', settings)).data);
      setSuccess('Expediente salvo. Será aplicado aos próximos cálculos de prazo.');
    } catch (err) {
      setError(apiError(err, 'Não foi possível salvar o expediente.'));
    } finally {
      setBusy(false);
    }
  };
  return (
    <form className="workspace-card profile-form" onSubmit={save}>
      <h2>Expediente e prazos</h2>
      {error && (
        <p className="notice error" role="alert">
          {error}{' '}
          <button type="button" className="text-button" onClick={load}>
            Tentar novamente
          </button>
        </p>
      )}
      {success && (
        <p className="notice success" role="status">
          {success}
        </p>
      )}
      {settings && (
        <>
          <div className="responsive-two-column">
            <label className="form-group">
              <span className="form-label">Início do expediente</span>
              <input
                className="form-control"
                type="time"
                required
                value={settings.inicio_expediente.slice(0, 5)}
                onChange={(e) => setSettings({ ...settings, inicio_expediente: e.target.value })}
              />
            </label>
            <label className="form-group">
              <span className="form-label">Fim do expediente</span>
              <input
                className="form-control"
                type="time"
                required
                value={settings.fim_expediente.slice(0, 5)}
                onChange={(e) => setSettings({ ...settings, fim_expediente: e.target.value })}
              />
            </label>
          </div>

          <div>
            <button className="btn btn-primary" disabled={busy}>
              {busy ? 'Salvando...' : 'Salvar expediente'}
            </button>
          </div>
        </>
      )}
    </form>
  );
}
