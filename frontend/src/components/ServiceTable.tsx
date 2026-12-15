import { rowOpens } from '../services/tableNavigation';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowDown, ArrowUp, ChevronsUpDown } from 'lucide-react';
import { dateLabel, deadline, statusLabels, type Order } from '../services/orders';

export default function ServiceTable({
  orders,
  sort,
  onSort,
  internal = false,
  selected = [],
  onSelect,
  onSelectPage,
  history = false,
}: {
  orders: Order[];
  sort: string;
  onSort: (sort: string) => void;
  history?: boolean;
  internal?: boolean;
  selected?: number[];
  onSelect?: (id: number) => void;
  onSelectPage?: () => void;
}) {
  const navigate = useNavigate();
  const heading = (field: string, label: string) => {
    const active = sort.startsWith(field + '_');
    const asc = sort.endsWith('_asc');
    return (
      <th aria-sort={active ? (asc ? 'ascending' : 'descending') : 'none'}>
        <button
          className="column-sort"
          onClick={() => onSort(`${field}_${active && asc ? 'desc' : 'asc'}`)}
        >
          {label}
          {active ? (
            asc ? (
              <ArrowUp size={12} />
            ) : (
              <ArrowDown size={12} />
            )
          ) : (
            <ChevronsUpDown size={12} />
          )}
        </button>
      </th>
    );
  };
  return (
    <table className="queue-table service-table compact-table">
      <thead>
        <tr>
          {onSelect && (
            <th>
              <input
                type="checkbox"
                aria-label="Selecionar até 100 pendentes carregados"
                checked={
                  orders.some((o) => o.status === 'PENDENTE') &&
                  orders
                    .filter((o) => o.status === 'PENDENTE')
                    .slice(0, 100)
                    .every((o) => selected.includes(o.id))
                }
                onChange={onSelectPage}
              />
            </th>
          )}
          {heading('os', 'ID')}
          <th>Cliente</th>
          <th>Doutor</th>
          <th>Paciente</th>
          {heading('situacao', 'Situação')}
          {heading('prioridade', 'Prioridade')}
          {heading(history ? 'conclusao' : 'entrega', history ? 'Conclusão' : 'Entrega')}
          {!internal && heading('valor', 'Valor')}
          {internal && <th>Processador</th>}
        </tr>
      </thead>
      <tbody>
        {orders.map((o) => (
          <tr
            key={o.id}
            onClick={(e) => {
              if (rowOpens(e)) navigate(`/pedidos/${o.id}`);
            }}
            className={o.status === 'RETRABALHO_CLIENTE' ? 'row-needs-response' : ''}
          >
            {onSelect && (
              <td data-label="Selecionar">
                <input
                  type="checkbox"
                  aria-label={`Selecionar ID ${o.codigo || o.id}`}
                  checked={selected.includes(o.id)}
                  disabled={
                    o.status !== 'PENDENTE' || (selected.length >= 100 && !selected.includes(o.id))
                  }
                  onChange={() => onSelect(o.id)}
                />
              </td>
            )}
            <td data-label="ID">
              <Link
                className="service-id"
                to={`/pedidos/${o.id}`}
                title={o.os_cliente ? `OS Cliente: ${o.os_cliente}` : undefined}
              >
                #{o.codigo || o.id}
              </Link>
            </td>
            <td data-label="Cliente" className="compact-name" title={o.dentista_nome}>
              {o.dentista_nome}
            </td>
            <td data-label="Doutor" className="compact-name" title={o.nome_doutor}>
              {o.nome_doutor || '—'}
            </td>
            <td data-label="Paciente" className="compact-name" title={o.nome_paciente}>
              {o.nome_paciente}
            </td>
            <td data-label="Situação">
              <span className={`dentist-status dentist-status-${o.status.toLowerCase()}`}>
                {statusLabels[o.status] || o.status}
              </span>
            </td>
            <td data-label="Prioridade">
              {o.urgente ? (
                <span className="priority-urgent">Urgente</span>
              ) : (
                <span className="muted">Normal</span>
              )}
            </td>
            <td data-label="Entrega">
              {history
                ? o.data_conclusao
                  ? dateLabel(o.data_conclusao)
                  : '—'
                : o.status === 'FINALIZADO'
                  ? dateLabel(o.data_conclusao)
                  : o.status === 'CANCELADO'
                    ? '—'
                    : dateLabel(deadline(o))}
            </td>
            {!internal && (
              <td data-label="Valor">
                {o.valor_total == null
                  ? 'A conferir'
                  : Number(o.valor_total).toLocaleString('pt-BR', {
                      style: 'currency',
                      currency: 'BRL',
                    })}
              </td>
            )}
            {internal && (
              <td data-label="Processador">
                {o.operador_nome || <span className="muted">Não atribuído</span>}
              </td>
            )}
          </tr>
        ))}
      </tbody>
    </table>
  );
}
