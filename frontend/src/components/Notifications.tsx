import { useCallback, useEffect, useRef, useState } from 'react';
import { useNavigate, useLocation } from 'react-router-dom';
import { Bell, Check, ChevronLeft, ChevronRight, RefreshCw, Settings, X } from 'lucide-react';
import api from '../services/api';
import { apiError } from '../services/orders';

type Notice = {
  id: number;
  pedido: number;
  codigo: string;
  mensagem: string;
  criado_em: string;
  lido_em: string | null;
  acesso?: boolean;
};
export default function Notifications() {
  const navigate = useNavigate();
  const location = useLocation();
  const [open, setOpen] = useState(false);
  const wrapper = useRef<HTMLDivElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const [page, setPage] = useState(1);
  const [data, setData] = useState<{
    nao_lidas: number;
    resultados: Notice[];
    mais: boolean;
  } | null>(null);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState<number | null>(null);
  const [loading, setLoading] = useState(false);
  const refresh = useCallback(async () => {
    setLoading(true);
    try {
      const r = await api.get('/pedidos/notificacoes/', { params: { pagina: page } });
      setData(r.data);
      setError('');
    } catch (e) {
      setError(apiError(e, 'Não foi possível carregar os avisos.'));
    } finally {
      setLoading(false);
    }
  }, [page]);
  useEffect(() => {
    void refresh();
    const onVisible = () => {
      if (!document.hidden) void refresh();
    };
    const timer = setInterval(onVisible, 30000);
    document.addEventListener('visibilitychange', onVisible);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', onVisible);
    };
  }, [refresh]);
  useEffect(() => {
    setOpen(false);
  }, [location.pathname]);
  useEffect(() => {
    if (!open) return;
    const outside = (event: PointerEvent) => {
      if (!wrapper.current?.contains(event.target as Node)) setOpen(false);
    };
    const escape = (event: KeyboardEvent) => {
      if (event.key === 'Escape') {
        setOpen(false);
        trigger.current?.focus();
      }
    };
    document.addEventListener('pointerdown', outside);
    document.addEventListener('keydown', escape);
    return () => {
      document.removeEventListener('pointerdown', outside);
      document.removeEventListener('keydown', escape);
    };
  }, [open]);
  const read = async (n: Notice, go: boolean) => {
    setBusy(n.id);
    try {
      const r = await api.post(
        '/pedidos/notificacoes/',
        { id: n.id },
        { params: { pagina: page } }
      );
      setData(r.data);
      if (go) {
        setOpen(false);
        navigate(`/pedidos/${n.pedido}`);
      }
    } catch (e) {
      setError(apiError(e, 'Não foi possível atualizar o aviso.'));
    } finally {
      setBusy(null);
    }
  };
  const count = data?.nao_lidas || 0;
  return (
    <div className="notification-button-wrap" ref={wrapper}>
      <button
        ref={trigger}
        type="button"
        className={`notification-trigger ${open ? 'is-open' : ''}`}
        aria-label={`Notificações${count ? `, ${count} não lidas` : ''}`}
        title="Notificações"
        aria-expanded={open}
        aria-controls="notification-popover"
        onClick={() => {
          setOpen((v) => !v);
          if (!open) void refresh();
        }}
      >
        <Bell size={20} aria-hidden="true" />
        {count > 0 && (
          <span className="notification-badge" aria-hidden="true">
            {count > 99 ? '99+' : count}
          </span>
        )}
        {error && !count && <span className="notification-error-dot" />}
      </button>
      {open && (
        <section
          id="notification-popover"
          className="notification-popover"
          aria-label="Central de notificações"
        >
          <header className="notification-popover-header">
            <div>
              <h2>Notificações</h2>
              <p>{count ? `${count} não lida(s)` : 'Você está em dia'}</p>
            </div>
            <button
              type="button"
              className="notification-icon-button"
              aria-label="Fechar notificações"
              onClick={() => {
                setOpen(false);
                trigger.current?.focus();
              }}
            >
              <X size={18} />
            </button>
          </header>
          {error && (
            <p className="notice error" role="alert">
              {error}
            </p>
          )}
          <div className="notification-scroll" aria-busy={loading}>
            {!data && (
              <p className="notification-empty">
                {error ? 'Tente atualizar os avisos.' : 'Carregando avisos...'}
              </p>
            )}
            {data && !data.resultados.length && (
              <p className="notification-empty">Nenhuma notificação por aqui.</p>
            )}
            {data?.resultados.map((n) => (
              <article key={n.id} className={`notification-item ${n.lido_em ? 'read' : 'unread'}`}>
                <div className="notification-item-heading">
                  <strong>OS {n.codigo}</strong>
                  <time dateTime={n.criado_em}>
                    {new Date(n.criado_em).toLocaleString('pt-BR', {
                      day: '2-digit',
                      month: '2-digit',
                      hour: '2-digit',
                      minute: '2-digit',
                    })}
                  </time>
                </div>
                <p>{n.mensagem}</p>
                <div className="notification-item-actions">
                  <button
                    type="button"
                    disabled={busy !== null || n.acesso === false}
                    onClick={() => void read(n, true)}
                  >
                    Ver pedido
                  </button>
                  {!n.lido_em && (
                    <button
                      type="button"
                      disabled={busy !== null}
                      onClick={() => void read(n, false)}
                    >
                      <Check size={13} /> Marcar como lida
                    </button>
                  )}
                </div>
              </article>
            ))}
          </div>
          {(page > 1 || data?.mais) && (
            <nav className="notification-pagination" aria-label="Páginas de notificações">
              <button
                type="button"
                className="notification-icon-button"
                aria-label="Avisos mais recentes"
                disabled={page === 1 || loading}
                onClick={() => setPage((p) => p - 1)}
              >
                <ChevronLeft size={16} />
              </button>
              <span>Página {page}</span>
              <button
                type="button"
                className="notification-icon-button"
                aria-label="Avisos anteriores"
                disabled={!data?.mais || loading}
                onClick={() => setPage((p) => p + 1)}
              >
                <ChevronRight size={16} />
              </button>
            </nav>
          )}
          {count > 0 && (
            <button
              type="button"
              className="mark-all-notices"
              disabled={busy !== null}
              onClick={async () => {
                setBusy(-1);
                try {
                  const r = await api.post(
                    '/pedidos/notificacoes/',
                    { todas: true },
                    { params: { pagina: page } }
                  );
                  setData(r.data);
                } catch (e) {
                  setError(apiError(e, 'Não foi possível marcar todas.'));
                } finally {
                  setBusy(null);
                }
              }}
            >
              <Check size={14} />
              Marcar todas como lidas
            </button>
          )}
          <footer className="notification-popover-footer">
            <button type="button" disabled={loading} onClick={() => void refresh()}>
              <RefreshCw size={14} />
              Atualizar
            </button>
            <button
              type="button"
              onClick={() => {
                setOpen(false);
                navigate('/perfil');
              }}
            >
              <Settings size={14} />
              Preferências
            </button>
          </footer>
        </section>
      )}
    </div>
  );
}

type PreferenceData = { eventos: Record<string, string>; rotulos: Record<string, string> };
export function NotificationPreferences() {
  const [prefs, setPrefs] = useState<PreferenceData | null>(null);
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  useEffect(() => {
    api
      .get('/pedidos/preferencias_notificacoes/')
      .then((r) => setPrefs(r.data))
      .catch(() => setMessage('Não foi possível carregar as preferências.'));
  }, []);
  return (
    <section className="workspace-card workspace-stack">
      <h2>Preferências de notificações</h2>
      <p className="muted">
        Escolha quais eventos deste perfil devem gerar avisos. As opções valem para novos eventos.
      </p>
      {message && <p role="status">{message}</p>}
      {prefs && (
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            setBusy(true);
            try {
              const r = await api.patch('/pedidos/preferencias_notificacoes/', {
                eventos: prefs.eventos,
              });
              setPrefs(r.data);
              setMessage('Preferências salvas.');
            } catch (e) {
              setMessage(apiError(e, 'Não foi possível salvar.'));
            } finally {
              setBusy(false);
            }
          }}
        >
          <div className="notification-preferences">
            {Object.entries(prefs.rotulos).map(([key, label]) => (
              <label key={key}>
                <span>{label}</span>
                <select
                  className="form-control"
                  value={prefs.eventos[key]}
                  onChange={(e) =>
                    setPrefs({ ...prefs, eventos: { ...prefs.eventos, [key]: e.target.value } })
                  }
                >
                  <option value="NENHUMA">Nenhuma</option>
                  <option value="TODAS">Todas as IDs</option>
                  <option value="URGENTES">Apenas urgentes</option>
                </select>
              </label>
            ))}
          </div>
          <button className="btn btn-primary" disabled={busy}>
            Salvar preferências
          </button>
        </form>
      )}
    </section>
  );
}
