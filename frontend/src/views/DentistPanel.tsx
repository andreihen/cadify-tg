import { useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import { Archive, FilePlus, RefreshCw, Search } from 'lucide-react';
import PageHeader from '../components/PageHeader';
import ServiceTable from '../components/ServiceTable';
import OrderSearchControls from '../components/OrderSearchControls';
import { useOrderSearch, type SearchFilters } from '../services/orderSearch';

export default function DentistPanel({ history = false }: { history?: boolean }) {
  const [params, setParams] = useSearchParams();
  const [page, setPage] = useState(1);
  const filters: SearchFilters = Object.fromEntries(params.entries());
  filters.situacao ||= 'TODOS';
  filters.ordenacao ||= 'os_desc';
  const query = useOrderSearch(history ? 'todos' : 'acompanhamento', filters, page);
  const change = (key: string, value: string) => {
    setPage(1);
    setParams((previous) => {
      const next = new URLSearchParams(previous);
      if (value) next.set(key, value);
      else next.delete(key);
      return next;
    });
  };
  const clear = () => {
    setPage(1);
    setParams({});
  };
  const count = query.data?.count || 0;
  const summary = query.data?.resumo;
  return (
    <div className="workspace-page services-workspace">
      <PageHeader
        eyebrow="Área do cliente"
        title={history ? 'Histórico de serviços' : 'Painel de serviços'}
        description={
          history
            ? 'Pesquise todas as IDs, inclusive finalizadas e canceladas.'
            : 'Seus pedidos recentes, prazos e pendências.'
        }
        actions={
          <>
            <Link className="btn btn-secondary" to={history ? '/dashboard' : '/historico'}>
              <Archive size={16} />
              {history ? 'Serviços recentes' : 'Histórico'}
            </Link>
            <Link className="btn btn-primary" to="/pedidos/novo">
              <FilePlus size={16} />
              Solicitar serviço
            </Link>
          </>
        }
      />
      {!history && summary && (
        <div className="service-summary-strip">
          <span>
            <strong>{summary.acompanhamento}</strong> recentes
          </span>
          <button
            className={summary.aguardando_cliente ? 'pending-summary' : ''}
            onClick={() => {
              setPage(1);
              setParams({ situacao: 'RETRABALHO_CLIENTE' });
            }}
          >
            <strong>{summary.aguardando_cliente}</strong> retrabalhos pendentes{' '}
            <small>Precisam da sua resposta</small>
          </button>
          <span>
            <strong>{summary.em_aprovacao}</strong> aguardando o gestor
          </span>
        </div>
      )}
      <section className="workspace-card service-list-card">
        <div className="service-search-bar">
          <label className="search-field">
            <Search size={16} />
            <span className="sr-only">Pesquisar serviços</span>
            <input
              type="search"
              className="form-control"
              placeholder="ID, OS Cliente, paciente ou doutor"
              value={filters.busca || ''}
              onChange={(e) => change('busca', e.target.value)}
              maxLength={200}
            />
          </label>
          <button
            className="btn btn-secondary"
            disabled={query.loading}
            onClick={() => query.refresh()}
          >
            <RefreshCw size={15} />
            Atualizar fila
          </button>
        </div>
        <OrderSearchControls
          filters={filters}
          onChange={change}
          onClear={clear}
          dentists={query.data?.dentistas || []}
          history={history}
        />
        {query.error && (
          <p role="alert" className="notice error">
            {query.error}
          </p>
        )}
        <div className="list-caption">
          <span>{query.loading ? 'Consultando…' : `${count} serviço(s)`}</span>
          <span>Clique ou toque na linha para abrir a ID</span>
        </div>
        <div className="queue-table-wrap">
          {query.loading ? (
            <p className="empty-state">Carregando serviços…</p>
          ) : !query.error && query.data?.results.length ? (
            <ServiceTable
              history={history}
              orders={query.data.results}
              sort={filters.ordenacao}
              onSort={(value) => change('ordenacao', value)}
            />
          ) : (
            !query.error && (
              <div className="empty-state">
                <p>Nenhum serviço encontrado.</p>
                {!history && <Link to="/historico">Pesquisar no histórico</Link>}
                <button className="text-button" onClick={clear}>
                  Limpar filtros
                </button>
              </div>
            )
          )}
        </div>
        <div className="queue-pagination">
          <span>
            Página {page} de {Math.max(1, Math.ceil(count / 20))}
          </span>
          <div>
            <button
              className="btn btn-secondary"
              disabled={page === 1 || query.loading}
              onClick={() => setPage((p) => p - 1)}
            >
              Anterior
            </button>
            <button
              className="btn btn-secondary"
              disabled={page * 20 >= count || query.loading}
              onClick={() => setPage((p) => p + 1)}
            >
              Próxima
            </button>
          </div>
        </div>
      </section>
    </div>
  );
}
