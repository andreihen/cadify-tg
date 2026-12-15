import { ArrowRight } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { dateLabel, deadline, statusLabels, type Order } from '../services/orders';

interface Props {
  orders: Order[];
  loading: boolean;
  error: string;
  emptyMessage: string;
  page: number;
  setPage: (page: number) => void;
  onClear: () => void;
  label: string;
  total?: number;
  serverPaginated?: boolean;
}

export default function DentistOrderList({
  orders,
  loading,
  error,
  emptyMessage,
  page,
  setPage,
  onClear,
  label,
  total = orders.length,
  serverPaginated = false,
}: Props) {
  const navigate = useNavigate();
  const pages = Math.max(1, Math.ceil(total / 20));
  const currentPage = Math.min(page, pages);
  const visible = serverPaginated ? orders : orders.slice((currentPage - 1) * 20, currentPage * 20);
  if (loading)
    return (
      <p className="empty-state" role="status">
        Carregando seus serviços...
      </p>
    );
  if (error)
    return <p className="empty-state">A lista está indisponível. Tente atualizar os serviços.</p>;
  if (!orders.length)
    return (
      <div className="empty-state">
        <p>{emptyMessage}</p>
        <button className="text-button" onClick={onClear}>
          Limpar filtros
        </button>
      </div>
    );

  return (
    <>
      <div className="queue-table-wrap">
        <table className="queue-table dentist-service-table" aria-label={label}>
          <thead>
            <tr>
              <th>OS / Paciente</th>
              <th>Serviço solicitado</th>
              <th>Situação</th>
              <th>Datas</th>
              <th>Valor</th>
              <th>
                <span className="sr-only">Ações</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {visible.map((order) => {
              const response = order.status === 'RETRABALHO_CLIENTE';
              const finalized = order.status === 'FINALIZADO';
              const canceled = order.status === 'CANCELADO';
              const amount = order.valor_total;
              const knownAmount =
                amount !== null &&
                amount !== undefined &&
                amount !== '' &&
                Number.isFinite(Number(amount));
              const action = response
                ? 'Atender solicitação'
                : order.status === 'EM_APROVACAO'
                  ? 'Acompanhar pedido'
                  : 'Ver pedido';
              return (
                <tr key={order.id} className={response ? 'dentist-row-response' : ''}>
                  <td className="dentist-case-cell" data-label="Pedido">
                    <button className="case-link" onClick={() => navigate(`/pedidos/${order.id}`)}>
                      <small>
                        OS #{order.codigo || order.id}
                        {order.urgente && <span className="urgency-label">Urgente</span>}
                      </small>
                      <strong>{order.nome_paciente}</strong>
                      {order.os_cliente && (
                        <span className="dentist-client-reference">
                          OS Cliente: {order.os_cliente}
                        </span>
                      )}
                    </button>
                  </td>
                  <td className="dentist-service-cell" data-label="Serviço">
                    <span className="dentist-service-text" title={order.tipo_servico}>
                      {order.tipo_servico}
                    </span>
                  </td>
                  <td className="dentist-state-cell" data-label="Situação">
                    <span className={`dentist-status dentist-status-${order.status.toLowerCase()}`}>
                      {response
                        ? 'Aguardando sua resposta'
                        : statusLabels[order.status] || order.status}
                    </span>
                  </td>
                  <td className="dentist-dates-cell">
                    <dl className="dentist-order-dates">
                      <dt>Solicitado em</dt>
                      <dd>{dateLabel(order.data_criacao)}</dd>
                      <dt>{finalized ? 'Concluído em' : 'Entrega prevista'}</dt>
                      <dd>
                        {canceled
                          ? '—'
                          : finalized
                            ? order.data_conclusao
                              ? dateLabel(order.data_conclusao)
                              : 'Não registrada'
                            : dateLabel(deadline(order))}
                      </dd>
                    </dl>
                  </td>
                  <td className="dentist-value-cell" data-label="Valor">
                    <span className={knownAmount ? 'dentist-order-value' : 'muted'}>
                      {knownAmount
                        ? Number(amount).toLocaleString('pt-BR', {
                            style: 'currency',
                            currency: 'BRL',
                          })
                        : 'A conferir'}
                    </span>
                  </td>
                  <td className="dentist-action-cell">
                    <button
                      className={`btn ${response ? 'btn-primary' : 'btn-secondary'}`}
                      aria-label={`${action} OS ${order.id}`}
                      onClick={() =>
                        navigate(`/pedidos/${order.id}${response ? '?acao=responder' : ''}`)
                      }
                    >
                      {action}
                      <ArrowRight size={14} aria-hidden="true" />
                    </button>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <div className="queue-pagination">
        <span className="muted">
          {total} serviço(s) · Página {currentPage} de {pages}
        </span>
        <div>
          <button
            className="btn btn-secondary"
            disabled={currentPage === 1}
            onClick={() => setPage(currentPage - 1)}
          >
            Anterior
          </button>
          <button
            className="btn btn-secondary"
            disabled={currentPage === pages}
            onClick={() => setPage(currentPage + 1)}
          >
            Próxima
          </button>
        </div>
      </div>
    </>
  );
}
