import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Clock, FilePlus } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import PageHeader from '../components/PageHeader';
import ServiceCalendar from '../components/ServiceCalendar';
import { dateLabel, deadline, isActive, statusLabels, useOrders } from '../services/orders';

export default function Welcome() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const { orders, loading, error, refresh } = useOrders();
  const [now, setNow] = useState(new Date());
  useEffect(() => {
    const timer = setInterval(() => setNow(new Date()), 1000);
    return () => clearInterval(timer);
  }, []);
  const dentist = user?.role === 'DENTISTA';
  const active = orders.filter((o) => isActive(o) && (dentist || o.status !== 'EM_APROVACAO'));
  const count = (status: string) => orders.filter((o) => o.status === status).length;
  const attention = orders.filter((o) =>
    dentist
      ? ['RETRABALHO_CLIENTE'].includes(o.status)
      : ['RETRABALHO_OPERADOR', 'PENDENTE'].includes(o.status)
  );
  attention.sort(
    (a, b) =>
      Number(b.urgente) - Number(a.urgente) ||
      new Date(deadline(a) || '9999').getTime() - new Date(deadline(b) || '9999').getTime()
  );
  const metrics = dentist
    ? [
        ['Serviços solicitados', orders.length, 'TODOS'],
        ['Em andamento', active.length, 'ATIVOS'],
        ['Correções para responder', count('RETRABALHO_CLIENTE'), 'RETRABALHO_CLIENTE'],
        ['Aguardando gestor', count('EM_APROVACAO'), 'EM_APROVACAO'],
      ]
    : [
        ['Serviços na fila', active.length, 'ATIVOS'],
        ['Em produção', count('INICIADO'), 'INICIADO'],
        ['Retrabalhos a realizar', count('RETRABALHO_OPERADOR'), 'RETRABALHO_OPERADOR'],
        ['Retrabalho pendente', count('RETRABALHO_CLIENTE'), 'RETRABALHO_CLIENTE'],
      ];
  return (
    <div className="workspace-page">
      <PageHeader
        eyebrow={
          dentist
            ? 'Área do dentista'
            : user?.role === 'OPERADOR'
              ? 'Bancada de produção'
              : 'Visão do laboratório'
        }
        title={`Bem-vindo, ${user?.first_name || user?.username}`}
        description="Seu dia e seus serviços em um só lugar."
        actions={
          <button
            className="btn btn-primary"
            onClick={() => navigate(dentist ? '/pedidos/novo' : '/dashboard')}
          >
            {dentist ? <FilePlus size={18} /> : <ArrowRight size={18} />}
            {dentist ? 'Solicitar serviço' : 'Abrir fila de serviços'}
          </button>
        }
      />
      <div className="welcome-date">
        <span>
          {now.toLocaleDateString('pt-BR', {
            weekday: 'long',
            day: 'numeric',
            month: 'long',
            year: 'numeric',
          })}
        </span>
        <span>
          <Clock size={16} /> <time>{now.toLocaleTimeString('pt-BR')}</time>
        </span>
      </div>
      {error && (
        <p className="notice error" role="alert">
          {error}{' '}
          <button className="text-button" onClick={refresh}>
            Tentar novamente
          </button>
        </p>
      )}
      <div className="metric-grid" aria-busy={loading}>
        {metrics.map(([label, total, filter]) => (
          <button
            className="metric-card"
            key={label}
            onClick={() =>
              navigate(
                `${dentist && ['TODOS', 'FINALIZADO', 'CANCELADO'].includes(String(filter)) ? '/historico' : '/dashboard'}?situacao=${filter}`
              )
            }
          >
            <span>{label}</span>
            <strong>{loading || error ? '—' : total}</strong>
            <small>
              Ver serviços <ArrowRight size={13} />
            </small>
          </button>
        ))}
      </div>
      <div className="welcome-grid">
        <div className="workspace-stack">
          <section className="workspace-card">
            <div className="section-line">
              <h2>Fluxo dos serviços</h2>
              <span className="muted">Situação atual</span>
            </div>
            <div className="flow-overview">
              {['PENDENTE', 'INICIADO', 'EM_APROVACAO', 'FINALIZADO'].map((s, i) => (
                <button
                  key={s}
                  onClick={() =>
                    navigate(
                      `${dentist && s === 'FINALIZADO' ? '/historico' : '/dashboard'}?situacao=${s}`
                    )
                  }
                >
                  <small>0{i + 1}</small>
                  <strong>{loading || error ? '—' : count(s)}</strong>
                  <span>{statusLabels[s]}</span>
                </button>
              ))}
            </div>
            <div className="flow-footnote">
              <span>{count('RETRABALHO_OPERADOR')} ajustes no laboratório</span>
              <span>{count('RETRABALHO_CLIENTE')} correções com o cliente</span>
            </div>
          </section>
          <section className="workspace-card">
            <div className="section-line">
              <h2>{dentist ? 'Precisa da sua atenção' : 'Prioridades da fila'}</h2>
              <button className="text-button" onClick={() => navigate('/dashboard')}>
                Ver painel <ArrowRight size={15} />
              </button>
            </div>
            {loading ? (
              <p className="empty-state">Carregando serviços...</p>
            ) : error ? (
              <p className="empty-state">Não foi possível consultar as prioridades.</p>
            ) : attention.length === 0 ? (
              <p className="empty-state">Nenhuma pendência por aqui.</p>
            ) : (
              <div className="compact-orders">
                {attention.slice(0, 5).map((o) => (
                  <button
                    className="compact-order"
                    key={o.id}
                    onClick={() => navigate(`/pedidos/${o.id}`)}
                  >
                    <span>
                      <small>
                        OS #{o.codigo || o.id} {o.urgente ? '· Urgente' : ''}
                      </small>
                      <strong>{o.nome_paciente}</strong>
                      <small>Prazo: {dateLabel(deadline(o))}</small>
                    </span>
                    <span className={`dentist-status dentist-status-${o.status.toLowerCase()}`}>
                      {statusLabels[o.status]}
                    </span>
                    <ArrowRight size={16} />
                  </button>
                ))}
              </div>
            )}
          </section>
        </div>
        {!['GESTOR', 'ADMIN'].includes(user?.role || '') && !user?.is_superuser && (
          <ServiceCalendar orders={orders} />
        )}
      </div>
    </div>
  );
}
