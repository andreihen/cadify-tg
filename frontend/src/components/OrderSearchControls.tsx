import { statusLabels } from '../services/orders';
import type { DentistOption, SearchFilters } from '../services/orderSearch';

interface Props {
  filters: SearchFilters;
  onChange: (field: string, value: string) => void;
  onClear: () => void;
  dentists: DentistOption[];
  history?: boolean;
}
const filterLabels: Record<string, string> = {
  busca: 'Busca',
  situacao: 'Situação',
  urgente: 'Urgência',
  retrabalho: 'Em retrabalho',
  aguardando_cliente: 'Retrabalho pendente',
  os: 'OS',
  os_cliente: 'OS Cliente',
  paciente: 'Paciente',
  dentista: 'Cliente',
  doutor: 'Doutor',
  solicitado_de: 'Solicitado desde',
  solicitado_ate: 'Solicitado até',
  concluido_de: 'Concluído desde',
  concluido_ate: 'Concluído até',
  entrega_de: 'Entrega desde',
  entrega_ate: 'Entrega até',
};
export default function OrderSearchControls({ filters, onChange, onClear, dentists }: Props) {
  const active = Object.entries(filters).filter(
    ([key, value]) =>
      ![
        'ordenacao',
        'acervo',
        'operador',
        'sem_operador',
        'urgente',
        'retrabalho',
        'situacao',
      ].includes(key) &&
      value &&
      !(key === 'situacao' && value === 'TODOS')
  );
  const select = (field: string, title: string, options: [string, string][]) => (
    <label>
      {title}
      <select
        className="form-control"
        value={filters[field] || ''}
        onChange={(e) => onChange(field, e.target.value)}
      >
        {options.map(([value, text]) => (
          <option key={value} value={value}>
            {text}
          </option>
        ))}
      </select>
    </label>
  );

  return (
    <div className="order-search-controls">
      <div className="quick-filters" aria-label="Filtros rápidos">
        <button
          type="button"
          className={filters.urgente === 'true' ? 'filter-toggle active' : 'filter-toggle'}
          aria-pressed={filters.urgente === 'true'}
          onClick={() => onChange('urgente', filters.urgente === 'true' ? '' : 'true')}
        >
          Urgentes
        </button>
        <button
          type="button"
          className={filters.retrabalho === 'true' ? 'filter-toggle active' : 'filter-toggle'}
          aria-pressed={filters.retrabalho === 'true'}
          onClick={() => onChange('retrabalho', filters.retrabalho === 'true' ? '' : 'true')}
        >
          Retrabalho
        </button>
        <span className="filter-divider" />
        {[
          ['TODOS', 'Todas'],
          ['PENDENTE', 'Pendente'],
          ['INICIADO', 'Em produção'],
          ['RETRABALHO_CLIENTE', 'Aguardando cliente'],
          ['RETRABALHO_OPERADOR', 'Ajuste interno'],
          ['EM_APROVACAO', 'Aprovação'],
        ].map(([value, label]) => (
          <button
            type="button"
            key={value}
            className={
              (filters.situacao || 'TODOS') === value ? 'status-filter active' : 'status-filter'
            }
            aria-pressed={(filters.situacao || 'TODOS') === value}
            onClick={() => onChange('situacao', value)}
          >
            {label}
          </button>
        ))}
        <button type="button" className="text-button" onClick={onClear}>
          Limpar
        </button>
      </div>
      <details className="advanced-order-filters">
        <summary>
          Filtros avançados{active.length > 0 ? ` · ${active.length} ativo(s)` : ''}
        </summary>
        <div className="advanced-filter-grid">
          <label>
            OS
            <input
              className="form-control"
              type="text"
              maxLength={40}
              placeholder="92302 ou 92302-1"
              value={filters.os || ''}
              onChange={(e) => onChange('os', e.target.value)}
            />
          </label>
          <label>
            OS Cliente
            <input
              className="form-control"
              maxLength={100}
              value={filters.os_cliente || ''}
              onChange={(e) => onChange('os_cliente', e.target.value)}
            />
          </label>
          <label>
            Paciente
            <input
              className="form-control"
              maxLength={100}
              value={filters.paciente || ''}
              onChange={(e) => onChange('paciente', e.target.value)}
            />
          </label>
          {select('dentista', 'Cliente', [
            ['', 'Todos autorizados'],
            ...dentists.map(
              (d) =>
                [String(d.dentista_id), d.dentista__first_name || d.dentista__username] as [
                  string,
                  string,
                ]
            ),
          ])}
          <label>
            Doutor
            <input
              className="form-control"
              maxLength={150}
              value={filters.doutor || ''}
              onChange={(e) => onChange('doutor', e.target.value)}
            />
          </label>
          {(
            [
              ['solicitado', 'Solicitação'],
              ['concluido', 'Conclusão'],
            ] as const
          ).map(([prefix, name]) => (
            <fieldset key={prefix} className="filter-date-period">
              <legend>{name}</legend>
              <label>
                Data inicial
                <input
                  className="form-control"
                  type="date"
                  aria-label={`${name}: data inicial`}
                  value={filters[`${prefix}_de`] || ''}
                  onChange={(e) => onChange(`${prefix}_de`, e.target.value)}
                />
              </label>
              <label>
                Data final
                <input
                  className="form-control"
                  type="date"
                  aria-label={`${name}: data final`}
                  value={filters[`${prefix}_ate`] || ''}
                  onChange={(e) => onChange(`${prefix}_ate`, e.target.value)}
                />
              </label>
            </fieldset>
          ))}
        </div>
      </details>
      {active.length > 0 && (
        <div className="active-order-filters" aria-label="Filtros aplicados">
          {active.map(([key, value]) => {
            const display =
              key === 'situacao'
                ? statusLabels[value] || value
                : value === 'true'
                  ? 'Sim'
                  : value === 'false'
                    ? 'Não'
                    : key === 'dentista'
                      ? dentists.find((d) => String(d.dentista_id) === value)
                          ?.dentista__first_name || value
                      : value;
            return (
              <button
                type="button"
                key={key}
                onClick={() => onChange(key, key === 'situacao' ? 'TODOS' : '')}
                aria-label={`Remover filtro ${filterLabels[key] || key}`}
              >
                <span>
                  {filterLabels[key] || key}: {display}
                </span>
                <span aria-hidden="true">×</span>
              </button>
            );
          })}
        </div>
      )}
    </div>
  );
}
