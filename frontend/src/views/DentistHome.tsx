import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, CalendarDays, FilePlus, Search } from 'lucide-react';
import PageHeader from '../components/PageHeader';

interface DentistOrder {
  id: number;
  nome_paciente: string;
  tipo_servico: string;
  status: string;
  urgente: boolean;
  data_criacao: string;
  prazo_original: string | null;
  prazo_ajustado: string | null;
}

interface DentistHomeProps {
  pedidos: DentistOrder[];
  loading: boolean;
}

const statusLabels: Record<string, string> = {
  PENDENTE: 'Pendente',
  INICIADO: 'Em produção',
  RETRABALHO_OPERADOR: 'Em ajuste',
  RETRABALHO_CLIENTE: 'Aguardando você',
  EM_APROVACAO: 'Aguardando gestor',
  FINALIZADO: 'Finalizado',
  CANCELADO: 'Cancelado',
};

const needsResponse = (status: string) =>
  status === 'RETRABALHO_CLIENTE';

const formatDate = (date: string | null) => {
  if (!date) return 'Sem prazo definido';
  const parsed = new Date(`${date.slice(0, 10)}T12:00:00`);
  return Number.isNaN(parsed.getTime()) ? 'Sem prazo definido' : parsed.toLocaleDateString('pt-BR');
};

function OrderCard({ pedido, attention = false }: { pedido: DentistOrder; attention?: boolean }) {
  const navigate = useNavigate();
  const actionLabel = pedido.status === 'EM_APROVACAO'
    ? 'Acompanhar pedido'
    : pedido.status === 'RETRABALHO_CLIENTE'
      ? 'Responder solicitação'
      : 'Ver pedido';

  return (
    <article className={`dentist-order-card ${attention ? 'dentist-order-card-attention' : ''}`}>
      <div className="dentist-order-main">
        <div className="dentist-order-topline">
          <span className="dentist-order-number">OS #{pedido.id}</span>
          <span className={`dentist-status dentist-status-${pedido.status.toLowerCase()}`}>
            {statusLabels[pedido.status] || pedido.status}
          </span>
          {pedido.urgente && <span className="dentist-urgent">Urgente</span>}
        </div>
        <h3>{pedido.nome_paciente}</h3>
        <p title={pedido.tipo_servico}>{pedido.tipo_servico}</p>
      </div>
      <div className="dentist-order-end">
        <span className="dentist-order-deadline">
          <CalendarDays size={15} aria-hidden="true" />
          Prazo: {formatDate(pedido.prazo_ajustado || pedido.prazo_original)}
        </span>
        <button type="button" className={`btn ${attention ? 'btn-primary' : 'btn-secondary'}`} onClick={() => navigate(`/pedidos/${pedido.id}`)}>
          {actionLabel}
          <ArrowRight size={16} aria-hidden="true" />
        </button>
      </div>
    </article>
  );
}

export default function DentistHome({ pedidos, loading }: DentistHomeProps) {
  const navigate = useNavigate();
  const [showAll, setShowAll] = useState(false);
  const [search, setSearch] = useState('');

  const sortedOrders = [...pedidos].sort(
    (a, b) => new Date(b.data_criacao).getTime() - new Date(a.data_criacao).getTime()
  );
  const attentionOrders = sortedOrders.filter((pedido) => needsResponse(pedido.status));
  const recentOrders = sortedOrders.filter((pedido) => !needsResponse(pedido.status) && pedido.status !== 'CANCELADO');
  const searchTerm = search.trim().toLocaleLowerCase('pt-BR');
  const listedOrders = showAll
    ? sortedOrders.filter((pedido) =>
        pedido.nome_paciente.toLocaleLowerCase('pt-BR').includes(searchTerm) ||
        pedido.tipo_servico.toLocaleLowerCase('pt-BR').includes(searchTerm) ||
        String(pedido.id).includes(searchTerm)
      )
    : recentOrders.slice(0, 5);
  const inProgress = pedidos.filter((pedido) =>
    pedido.status === 'PENDENTE' ||
    pedido.status === 'INICIADO' ||
    pedido.status === 'RETRABALHO_OPERADOR'
  ).length;
  const completed = pedidos.filter((pedido) => pedido.status === 'FINALIZADO').length;

  return (
    <div className="dentist-home">
      <PageHeader
        eyebrow="Área do dentista"
        title="Pedidos da clínica"
        description="Crie solicitações e acompanhe o andamento dos seus casos."
      />

      <section className="dentist-create-card" aria-labelledby="dentist-create-title">
        <div>
          <span className="dentist-section-kicker">Nova solicitação</span>
          <h2 id="dentist-create-title">Comece um novo pedido</h2>
          <p>Informe o paciente, selecione o serviço e anexe o escaneamento.</p>
        </div>
        <button type="button" className="btn btn-primary dentist-create-button" onClick={() => navigate('/pedidos/novo')}>
          <FilePlus size={19} aria-hidden="true" />
          Criar pedido
          <ArrowRight size={17} aria-hidden="true" />
        </button>
      </section>

      <section className="dentist-section" aria-labelledby="dentist-attention-title">
        <div className="dentist-section-heading">
          <div>
            <span className="dentist-section-kicker">Prioridade</span>
            <h2 id="dentist-attention-title">Precisa da sua resposta</h2>
          </div>
          <span className="dentist-count">{attentionOrders.length}</span>
        </div>
        {loading ? (
          <p className="dentist-empty">Carregando seus pedidos...</p>
        ) : attentionOrders.length === 0 ? (
          <p className="dentist-empty">Nenhum pedido aguardando sua resposta.</p>
        ) : (
          <div className="dentist-order-list">
            {attentionOrders.map((pedido) => <OrderCard key={pedido.id} pedido={pedido} attention />)}
          </div>
        )}
      </section>

      <section className="dentist-summary" aria-label="Resumo dos pedidos">
        <div><strong>{attentionOrders.length}</strong><span>Aguardando você</span></div>
        <div><strong>{inProgress}</strong><span>Em andamento</span></div>
        <div><strong>{completed}</strong><span>Finalizados</span></div>
      </section>

      <section className="dentist-section" aria-labelledby="dentist-recent-title">
        <div className="dentist-section-heading">
          <div>
            <span className="dentist-section-kicker">Acompanhamento</span>
            <h2 id="dentist-recent-title">{showAll ? 'Todos os pedidos' : 'Outros pedidos recentes'}</h2>
          </div>
          <button type="button" className="btn btn-secondary" onClick={() => { setShowAll(!showAll); setSearch(''); }}>
            {showAll ? 'Ver recentes' : 'Ver todos'}
          </button>
        </div>
        {showAll && (
          <label className="dentist-search">
            <Search size={17} aria-hidden="true" />
            <span className="sr-only">Buscar pedidos</span>
            <input
              className="form-control"
              type="search"
              placeholder="Buscar por paciente, OS ou serviço"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
            />
          </label>
        )}
        {loading ? (
          <p className="dentist-empty">Carregando seus pedidos...</p>
        ) : listedOrders.length === 0 ? (
          <p className="dentist-empty">
            {showAll && search ? 'Nenhum pedido corresponde à busca.' : pedidos.length === 0 ? 'Você ainda não criou pedidos.' : 'Não há outros pedidos ativos recentes.'}
          </p>
        ) : (
          <div className="dentist-order-list">
            {listedOrders.map((pedido) => <OrderCard key={pedido.id} pedido={pedido} />)}
          </div>
        )}
      </section>
    </div>
  );
}
