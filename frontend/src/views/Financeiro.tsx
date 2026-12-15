import { rowOpens } from '../services/tableNavigation';
import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { Download, Printer } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import PageHeader from '../components/PageHeader';
import api from '../services/api';
import { apiError, dateLabel, localDateKey } from '../services/orders';

interface FinancialOrder {
  codigo?: string;
  id: number;
  nome_paciente: string;
  nome_doutor?: string;
  dentista_nome: string;
  dentista: number;
  tipo_servico: string;
  data_conclusao: string;
  valor_total: string | null;
}
interface Report {
  mes: string;
  total: string;
  quantidade: number;
  sem_valor: number;
  pedidos: FinancialOrder[];
}
const currency = (value: string | number) =>
  Number(value).toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
const csvCell = (value: unknown) =>
  `"${String(value ?? '')
    .replace(/^[=+@\-\t\r]/, "'$&")
    .replaceAll('"', '""')}"`;

export default function Financeiro() {
  const { user } = useAuth();
  const navigate = useNavigate();
  const [params, setParams] = useSearchParams();
  const month = params.get('mes') || localDateKey().slice(0, 7);
  const dentist = params.get('cliente') || '';
  const setMonth = (value: string) => setParams({ mes: value });
  const setDentist = (value: string) =>
    setParams((previous) => {
      const next = new URLSearchParams(previous);
      if (value) next.set('cliente', value);
      else next.delete('cliente');
      return next;
    });
  const [report, setReport] = useState<Report | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [retry, setRetry] = useState(0);
  const manager = ['GESTOR', 'ADMIN'].includes(user?.role || '');
  useEffect(() => {
    let active = true;
    setLoading(true);
    setError('');
    setReport(null);
    api
      .get<Report>('/pedidos/financeiro/', { params: { mes: month } })
      .then((r) => {
        if (active) setReport(r.data);
      })
      .catch((err) => {
        if (active) setError(apiError(err, 'Não foi possível gerar o relatório.'));
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [month, retry]);
  const orders = (report?.pedidos || []).filter((o) => !dentist || String(o.dentista) === dentist);
  const totalCents = orders.reduce(
    (sum, o) => sum + (o.valor_total === null ? 0 : Math.round(Number(o.valor_total) * 100)),
    0
  );
  const missing = orders.filter((o) => o.valor_total === null).length;
  const dentists = [
    ...new Map((report?.pedidos || []).map((o) => [o.dentista, o.dentista_nome])).entries(),
  ];
  const download = () => {
    const rows = [
      [
        'Mês de conclusão',
        'OS',
        'Paciente',
        'Solicitante',
        'Serviços',
        'Conclusão',
        'Valor (R$)',
        'Conferência',
      ],
      ...orders.map((o) => [
        month,
        o.codigo || o.id,
        o.nome_paciente,
        o.dentista_nome,
        o.tipo_servico,
        dateLabel(o.data_conclusao),
        o.valor_total?.replace('.', ',') ?? '',
        o.valor_total === null ? 'Valor não registrado' : 'Valor registrado',
      ]),
      [
        '',
        '',
        '',
        '',
        '',
        'Total conhecido',
        (totalCents / 100).toFixed(2).replace('.', ','),
        `${missing} pedido(s) sem valor`,
      ],
    ];
    const url = URL.createObjectURL(
      new Blob(['\uFEFF' + rows.map((row) => row.map(csvCell).join(';')).join('\r\n')], {
        type: 'text/csv;charset=utf-8;',
      })
    );
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = `cadify-pagamentos-${month}.csv`;
    document.body.appendChild(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  };
  return (
    <div className="workspace-page financial-page">
      <PageHeader
        eyebrow={manager ? 'Administração' : 'Área do dentista'}
        title={manager ? 'Financeiro geral' : 'Financeiro'}
        description="Relatório mensal de pedidos finalizados para conferência de pagamentos."
        actions={
          <>
            <button
              className="btn btn-secondary"
              disabled={loading || !report}
              onClick={() => window.print()}
            >
              <Printer size={17} /> Imprimir
            </button>
            <button className="btn btn-primary" disabled={loading || !report} onClick={download}>
              <Download size={17} /> Exportar relatório CSV
            </button>
          </>
        }
      />
      <section className="workspace-card financial-filters">
        <label>
          Mês de conclusão
          <input
            type="month"
            required
            className="form-control"
            value={month}
            onChange={(e) => {
              if (e.target.value) setMonth(e.target.value);
            }}
          />
        </label>
        {manager && (
          <label>
            Solicitante
            <select
              className="form-control"
              value={dentist}
              onChange={(e) => setDentist(e.target.value)}
            >
              <option value="">Todos os dentistas</option>
              {dentists.map(([id, name]) => (
                <option value={id} key={id}>
                  {name}
                </option>
              ))}
            </select>
          </label>
        )}
        <p className="muted">
          Valores registrados na solicitação. Cancelados e pedidos em produção não compõem o
          relatório.
        </p>
      </section>
      {error && (
        <p className="notice error" role="alert">
          {error}{' '}
          <button className="text-button" onClick={() => setRetry(retry + 1)}>
            Tentar novamente
          </button>
        </p>
      )}
      <div className="metric-grid financial-metrics">
        <div className="metric-card">
          <span>Total conhecido do mês</span>
          <strong>{loading || !report ? '—' : currency(totalCents / 100)}</strong>
          <small>
            {missing > 0
              ? 'Total parcial: existem valores a conferir'
              : 'Para conferência de pagamento'}
          </small>
        </div>
        <div className="metric-card">
          <span>Pedidos finalizados</span>
          <strong>{loading || !report ? '—' : orders.length}</strong>
        </div>
        <div className="metric-card">
          <span>Valores a conferir</span>
          <strong>{loading || !report ? '—' : missing}</strong>
          <small>Pedidos sem valor registrado</small>
        </div>
      </div>
      {missing > 0 && (
        <p className="notice" role="status">
          Há {missing} pedido(s) sem preço registrado. Eles aparecem no relatório e precisam de
          conferência antes do pagamento.
        </p>
      )}
      <section className="workspace-card">
        <div className="section-line">
          <h2>Pedidos para pagamento</h2>
          <span className="muted">{month}</span>
        </div>
        {loading ? (
          <p className="empty-state">Gerando relatório...</p>
        ) : error ? (
          <p className="empty-state">Relatório indisponível.</p>
        ) : orders.length === 0 ? (
          <p className="empty-state">Nenhum pedido finalizado neste período.</p>
        ) : (
          <div className="queue-table-wrap">
            <table className="queue-table financial-table compact-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Cliente</th>
                  <th>Doutor</th>
                  <th>Paciente</th>
                  <th>Conclusão</th>
                  <th>Valor</th>
                </tr>
              </thead>
              <tbody>
                {orders.map((o) => (
                  <tr
                    key={o.id}
                    onClick={(e) => {
                      if (rowOpens(e)) navigate(`/pedidos/${o.id}`);
                    }}
                  >
                    <td data-label="ID">
                      <button className="case-link" onClick={() => navigate(`/pedidos/${o.id}`)}>
                        #{o.codigo || o.id}
                      </button>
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
                    <td data-label="Conclusão">{dateLabel(o.data_conclusao)}</td>
                    <td data-label="Valor">
                      {o.valor_total === null ? (
                        <span className="deadline-late">A conferir</span>
                      ) : (
                        currency(o.valor_total)
                      )}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>
    </div>
  );
}
