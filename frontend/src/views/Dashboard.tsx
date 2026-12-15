import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { RefreshCw, Search } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import PageHeader from '../components/PageHeader';
import DentistPanel from './DentistPanel';
import ServiceTable from '../components/ServiceTable';
import OrderSearchControls from '../components/OrderSearchControls';
import api from '../services/api';
import { apiError, type Order } from '../services/orders';
import { useOrderSearch, type SearchFilters } from '../services/orderSearch';

type Processor = { id: number; first_name: string; username: string; role: string };
function ProductionQueue() {
  const { user } = useAuth();
  const manager = ['ADMIN', 'GESTOR'].includes(user?.role || '') || !!user?.is_superuser;
  const [params, setParams] = useSearchParams();
  const [page, setPage] = useState(1);
  const [rows, setRows] = useState<Order[]>([]);
  const [selected, setSelected] = useState<number[]>([]);
  const [processors, setProcessors] = useState<Processor[]>([]);
  const [target, setTarget] = useState('');
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState('');
  const filters: SearchFilters = Object.fromEntries(params.entries());
  filters.situacao ||= 'TODOS';
  filters.ordenacao ||= 'prioridade_desc';
  const archive =
    filters.acervo === 'todos' || ['FINALIZADO', 'CANCELADO'].includes(filters.situacao);
  const extended = archive || ['EM_APROVACAO', 'RETRABALHO_CLIENTE'].includes(filters.situacao);
  const requestFilters = { ...filters };
  delete requestFilters.acervo;
  const query = useOrderSearch(extended ? 'todos' : 'producao', requestFilters, page);
  const key = JSON.stringify(filters);
  const requestKey = JSON.stringify(requestFilters);
  useEffect(() => {
    setRows([]);
    setSelected([]);
    setPage(1);
  }, [key]);
  useEffect(() => {
    if (
      query.data &&
      query.data.pageLoaded === page &&
      query.data.filterLoaded === requestKey &&
      query.data.scopeLoaded === (extended ? 'todos' : 'producao')
    )
      setRows((previous) =>
        page === 1
          ? query.data!.results
          : [
              ...previous,
              ...query.data!.results.filter((o) => !previous.some((p) => p.id === o.id)),
            ]
      );
  }, [query.data, page, extended, requestKey]);
  useEffect(() => {
    if (manager)
      api
        .get('/pedidos/processadores/')
        .then((r) => setProcessors(r.data))
        .catch(() => setMessage('Não foi possível carregar os processadores.'));
  }, [manager]);
  const change = (field: string, value: string) => {
    setParams((previous) => {
      const next = new URLSearchParams(previous);
      if (value) next.set(field, value);
      else next.delete(field);
      return next;
    });
  };
  const refresh = () => {
    setSelected([]);
    setRows([]);
    setPage(1);
    query.refresh();
  };
  const autoRefresh = query.refresh;
  useEffect(() => {
    const update = () => {
      if (!document.hidden && page === 1 && !selected.length && !busy) autoRefresh();
    };
    const timer = setInterval(update, 30000);
    document.addEventListener('visibilitychange', update);
    return () => {
      clearInterval(timer);
      document.removeEventListener('visibilitychange', update);
    };
  }, [autoRefresh, page, selected.length, busy]);
  const assign = async () => {
    setBusy(true);
    setMessage('');
    try {
      const pedidos = rows
        .filter((o) => selected.includes(o.id))
        .map((o) => ({ id: o.id, updated_at: o.updated_at }));
      const r = await api.post('/pedidos/atribuir_lote/', { operador_id: Number(target), pedidos });
      setMessage(`${r.data.quantidade} pedido(s) atribuídos.`);
      refresh();
    } catch (e) {
      setMessage(apiError(e, 'Não foi possível atribuir.'));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="workspace-page services-workspace production-workspace">
      <PageHeader
        eyebrow={manager ? 'Gestão da produção' : 'Produção'}
        title={manager ? 'Fila de produção' : 'Minha fila'}
        description="Filtre, distribua e acompanhe os casos em um só lugar."
        actions={
          <button className="btn btn-secondary" disabled={query.loading} onClick={refresh}>
            <RefreshCw size={16} />
            Atualizar fila
          </button>
        }
      />
      <section className="workspace-card service-list-card">
        <div className="service-search-bar">
          <label className="search-field">
            <Search size={16} />
            <span className="sr-only">Pesquisar fila</span>
            <input
              className="form-control"
              type="search"
              placeholder="ID, paciente, cliente ou doutor"
              maxLength={200}
              value={filters.busca || ''}
              onChange={(e) => change('busca', e.target.value)}
            />
          </label>
          {manager && (
            <label className="processor-filter">
              Processador
              <select
                className="form-control"
                value={filters.operador || ''}
                onChange={(e) => {
                  setParams((previous) => {
                    const next = new URLSearchParams(previous);
                    next.delete('sem_operador');
                    next.delete('operador');
                    if (e.target.value) next.set('operador', e.target.value);
                    return next;
                  });
                }}
              >
                <option value="">Todos os processadores</option>

                {processors.map((p) => (
                  <option key={p.id} value={p.id}>
                    {p.first_name || p.username}
                  </option>
                ))}
              </select>
            </label>
          )}
          {manager && (
            <div className="processor-presence" aria-label="Vínculo de processador">
              {[
                ['false', 'Com processador'],
                ['true', 'Sem processador'],
              ].map(([value, label]) => (
                <button
                  type="button"
                  key={value}
                  className={
                    filters.sem_operador === value ? 'filter-toggle active' : 'filter-toggle'
                  }
                  aria-pressed={filters.sem_operador === value}
                  onClick={() =>
                    setParams((previous) => {
                      const next = new URLSearchParams(previous);
                      next.delete('operador');
                      if (next.get('sem_operador') === value) next.delete('sem_operador');
                      else next.set('sem_operador', value);
                      return next;
                    })
                  }
                >
                  {label}
                </button>
              ))}
            </div>
          )}
          <button
            className={archive ? 'filter-toggle active' : 'filter-toggle'}
            aria-pressed={archive}
            onClick={() =>
              setParams((previous) => {
                const next = new URLSearchParams(previous);
                if (archive) next.delete('acervo');
                else next.set('acervo', 'todos');
                next.set('situacao', 'TODOS');
                return next;
              })
            }
          >
            Pesquisar antigos
          </button>
        </div>
        <OrderSearchControls
          filters={filters}
          onChange={change}
          onClear={() => setParams({})}
          dentists={query.data?.dentistas || []}
          history
        />
        {manager && (
          <div className="assignment-bar">
            <span>
              {selected.length
                ? `${selected.length} selecionado(s)`
                : 'Selecione até 100 pendentes por lote'}
            </span>
            <select
              className="form-control"
              aria-label="Atribuir ao processador"
              value={target}
              onChange={(e) => setTarget(e.target.value)}
            >
              <option value="">Escolher processador</option>
              {processors.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.first_name || p.username}
                </option>
              ))}
            </select>
            <button
              className="btn btn-primary"
              disabled={!target || !selected.length || busy || query.loading}
              onClick={() => void assign()}
            >
              Atribuir selecionados
            </button>
            {selected.length > 0 && (
              <button className="text-button" onClick={() => setSelected([])}>
                Limpar seleção
              </button>
            )}
          </div>
        )}
        {message && (
          <p className="notice" role="status">
            {message}
          </p>
        )}
        {query.error && (
          <p role="alert" className="notice error">
            {query.error}
          </p>
        )}
        <div className="queue-counts">
          <button className="text-button" onClick={() => setParams({})}>
            {query.data?.resumo.producao || 0} em produção
          </button>
          <button
            className="text-button"
            onClick={() => setParams({ situacao: 'RETRABALHO_CLIENTE' })}
          >
            {query.data?.resumo.aguardando_cliente || 0} aguardando resposta do cliente
          </button>
        </div>
        <div className="list-caption">
          <span>
            {query.data?.count || 0} serviços ·{' '}
            {archive
              ? 'Casos antigos e atuais'
              : filters.situacao === 'RETRABALHO_CLIENTE'
                ? 'Aguardando resposta do cliente'
                : filters.situacao === 'EM_APROVACAO'
                  ? 'Aguardando aprovação'
                  : 'Produção ativa'}
          </span>
          <span>Clique ou toque na linha para abrir a ID</span>
        </div>
        <div
          className="production-table-scroll"
          onScroll={(e) => {
            const el = e.currentTarget;
            if (
              el.scrollHeight - el.scrollTop - el.clientHeight < 120 &&
              !query.loading &&
              !query.error &&
              query.data?.pageLoaded === page &&
              rows.length > 0 &&
              rows.length < (query.data?.count || 0)
            )
              setPage((p) => p + 1);
          }}
        >
          <ServiceTable
            orders={rows}
            sort={filters.ordenacao}
            onSort={(value) => change('ordenacao', value)}
            internal
            selected={selected}
            onSelect={
              manager
                ? (id) =>
                    setSelected((previous) =>
                      previous.includes(id)
                        ? previous.filter((p) => p !== id)
                        : previous.length < 100
                          ? [...previous, id]
                          : previous
                    )
                : undefined
            }
            onSelectPage={() => {
              const ids = rows
                .filter((o) => o.status === 'PENDENTE')
                .map((o) => o.id)
                .slice(0, 100);
              setSelected(ids.every((id) => selected.includes(id)) ? [] : ids);
            }}
          />
          {!rows.length && !query.loading && !query.error && (
            <p className="empty-state">Nenhum caso nesta consulta.</p>
          )}
          {query.loading && <p className="empty-state">Carregando fila…</p>}
        </div>
        {rows.length < (query.data?.count || 0) && (
          <button
            className="load-more"
            disabled={query.loading || query.data?.pageLoaded !== page}
            onClick={() => setPage((p) => p + 1)}
          >
            Carregar mais serviços
          </button>
        )}
      </section>
    </div>
  );
}
export default function Dashboard() {
  const { user } = useAuth();
  return user?.role === 'DENTISTA' ? <DentistPanel /> : <ProductionQueue />;
}
