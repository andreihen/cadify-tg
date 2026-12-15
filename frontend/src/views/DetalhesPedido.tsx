import { useCallback, useEffect, useState } from 'react';
import { Link, useParams, useSearchParams } from 'react-router-dom';
import {
  ArrowLeft,
  Check,
  FileCheck,
  MessageSquare,
  Play,
  RotateCcw,
  Upload,
  UserRound,
  X,
} from 'lucide-react';
import api from '../services/api';
import { useAuth } from '../context/AuthContext';
import { apiError, dateLabel, deadline, statusLabels, type Order } from '../services/orders';
import PageHeader from '../components/PageHeader';
import Cancellation, { type CancellationData } from '../components/Cancellation';
import CaseFiles, { type CaseFile } from '../components/CaseFiles';

type Case = Omit<Order, 'anexos'> & {
  anexos: CaseFile[];
  idade_paciente: number | null;
  componentes_implante: string | null;
  dentes_sem_implante: number[];
  itens: { servico: string; abrangencia: string; alvos: string[]; quantidade: number }[];
  cancelamentos: CancellationData[];
  limite_arquivo: number;
};
type Audit = {
  id: number;
  usuario_nome: string;
  status_anterior: string;
  status_novo: string;
  motivo_retrabalho: string | null;
  detalhes_alteracao: string | null;
  data_transicao: string;
};
type Processor = { id: number; first_name: string; username: string };
type Action =
  | 'NONE'
  | 'RESPONDER'
  | 'REMOVER'
  | 'AJUSTE'
  | 'RETRABALHO'
  | 'ATRIBUIR'
  | 'FINALIZAR'
  | 'APROVAR'
  | 'COMENTAR'
  | 'CANCELAR';
export default function DetalhesPedido() {
  const { id } = useParams();
  const [params] = useSearchParams();
  const { user } = useAuth();
  const manager = !!user?.is_superuser || ['GESTOR', 'ADMIN'].includes(user?.role || '');
  const internal = manager || user?.role === 'OPERADOR';
  const [pedido, setPedido] = useState<Case | null>(null);
  const [audit, setAudit] = useState<Audit[]>([]);
  const [processors, setProcessors] = useState<Processor[]>([]);
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [action, setAction] = useState<Action>('NONE');
  const [text, setText] = useState('');
  const [target, setTarget] = useState('');
  const [tab, setTab] = useState('arquivos');
  const [delivery, setDelivery] = useState<number[]>([]);
  const fetchData = useCallback(async () => {
    try {
      const [p, h] = await Promise.all([
        api.get<Case>(`/pedidos/${id}/`),
        internal ? api.get<Audit[]>(`/pedidos/${id}/historico/`) : Promise.resolve({ data: [] }),
      ]);
      setPedido(p.data);
      setAudit(h.data);
      setDelivery((previous) =>
        previous.filter((i) => p.data.anexos.some((f) => f.id === i && !f.retirado_em))
      );
    } catch (e) {
      setError(apiError(e, 'Não foi possível carregar a ID.'));
    } finally {
      setLoading(false);
    }
  }, [id, internal]);
  useEffect(() => {
    setPedido(null);
    setLoading(true);
    setAction('NONE');
    setText('');
    setError('');
    setSuccess('');
    setDelivery([]);
    void fetchData();
  }, [fetchData]);
  useEffect(() => {
    if (manager)
      api
        .get('/pedidos/processadores/')
        .then((r) => setProcessors(r.data))
        .catch(() => setError('Não foi possível carregar os processadores.'));
  }, [manager]);
  useEffect(() => {
    if (params.get('acao') === 'responder' && pedido?.status === 'RETRABALHO_CLIENTE')
      setAction('RESPONDER');
  }, [params, pedido?.status]);
  const choose = (next: Action) => {
    setAction(action === next ? 'NONE' : next);
    setText('');
    setSuccess('');
    if (next === 'FINALIZAR') setTab('arquivos');
  };
  const perform = async (endpoint: string, payload: Record<string, unknown> = {}) => {
    if (!pedido || busy) return;
    setBusy(true);
    setError('');
    setSuccess('');
    try {
      let version = pedido.updated_at;
      if (endpoint === 'iniciar_producao' && manager && !pedido.operador) {
        const assigned = await api.post(`/pedidos/${id}/atribuir_operador/`, {
          operador_id: user!.id,
          updated_at: version,
        });
        version = assigned.data.updated_at;
      }
      await api.post(`/pedidos/${id}/${endpoint}/`, { ...payload, updated_at: version });
      setSuccess('Ação registrada.');
      setAction('NONE');
      setText('');
      await fetchData();
    } catch (e) {
      setError(apiError(e, 'Não foi possível concluir a ação.'));
      if ((e as any).response?.status === 409) await fetchData();
    } finally {
      setBusy(false);
    }
  };
  if (loading) return <p className="empty-state">Carregando pedido…</p>;
  if (!pedido)
    return (
      <div className="workspace-page">
        <p className="notice error" role="alert">
          {error || 'Pedido indisponível.'}
        </p>
        <Link to="/dashboard">Voltar ao painel</Link>
      </div>
    );
  const terminal = ['FINALIZADO', 'CANCELADO'].includes(pedido.status);
  const editable = internal
    ? !terminal
    : ['PENDENTE', 'RETRABALHO_CLIENTE'].includes(pedido.status);
  const assigned = pedido.operador === user?.id;
  const canProduce = manager || assigned;
  const button = (label: string, next: Action, icon: React.ReactNode) => (
    <button
      className={`btn ${action === next ? 'btn-primary' : 'btn-secondary'}`}
      disabled={busy}
      aria-pressed={action === next}
      onClick={() => choose(next)}
    >
      {icon}
      {label}
    </button>
  );
  const reasonForm = (title: string, endpoint: string, field: string) => (
    <form
      className="notice workspace-stack"
      onSubmit={(e) => {
        e.preventDefault();
        void perform(endpoint, { [field]: text });
      }}
    >
      <h3>{title}</h3>
      {action === 'RESPONDER' && (
        <p>{pedido.pendencia_cliente || 'Informe o que o laboratório solicitou.'}</p>
      )}
      <label>
        {action === 'COMENTAR'
          ? 'Comentário interno'
          : action === 'RESPONDER'
            ? 'Informação para o laboratório'
            : 'Motivo / instruções'}
        <textarea
          className="form-control"
          value={text}
          required
          maxLength={4000}
          rows={3}
          onChange={(e) => setText(e.target.value)}
        />
      </label>
      <div className="page-header-actions">
        <button className="btn btn-primary" disabled={busy || !text.trim()}>
          Confirmar
        </button>
        <button type="button" className="btn btn-secondary" onClick={() => setAction('NONE')}>
          Voltar
        </button>
      </div>
    </form>
  );
  return (
    <div className="workspace-page case-workspace">
      <PageHeader
        eyebrow={internal ? 'Produção · Detalhes da ID' : 'Meus serviços'}
        title={`ID ${pedido.codigo || pedido.id} · ${pedido.nome_paciente}`}
        leading={
          <Link className="icon-action" to="/dashboard" aria-label="Voltar ao painel">
            <ArrowLeft size={20} />
          </Link>
        }
        actions={
          <span className={`dentist-status dentist-status-${pedido.status.toLowerCase()}`}>
            {statusLabels[pedido.status]}
          </span>
        }
      />
      {error && (
        <p role="alert" className="notice error">
          {error}
        </p>
      )}
      {success && (
        <p role="status" className="notice success">
          {success}
        </p>
      )}
      <section className="workspace-card case-data">
        <div className="case-data-grid">
          <div>
            <span>Cliente</span>
            <strong>{pedido.dentista_nome}</strong>
          </div>
          <div>
            <span>Doutor</span>
            <strong>{pedido.nome_doutor || 'Não informado'}</strong>
          </div>
          <div>
            <span>Paciente</span>
            <strong>
              {pedido.nome_paciente}
              {pedido.idade_paciente != null ? ` · ${pedido.idade_paciente} anos` : ''}
            </strong>
          </div>
          <div>
            <span>OS Cliente</span>
            <strong>{pedido.os_cliente || 'Não informada'}</strong>
          </div>
          <div>
            <span>Solicitação</span>
            <strong>{dateLabel(pedido.data_criacao)}</strong>
          </div>
          <div>
            <span>{pedido.status === 'FINALIZADO' ? 'Entrega liberada' : 'Entrega prevista'}</span>
            <strong>
              {pedido.status === 'CANCELADO'
                ? 'Pedido cancelado'
                : dateLabel(
                    pedido.status === 'FINALIZADO' ? pedido.data_conclusao : deadline(pedido)
                  )}
            </strong>
          </div>
          <div>
            <span>Início da produção</span>
            <strong>{pedido.data_inicio ? dateLabel(pedido.data_inicio) : 'Não iniciada'}</strong>
          </div>
          <div>
            <span>Finalização da produção</span>
            <strong>
              {pedido.data_finalizacao ? dateLabel(pedido.data_finalizacao) : 'Não finalizada'}
            </strong>
          </div>
          <div>
            <span>Valor</span>
            <strong>
              {pedido.valor_total == null
                ? 'A conferir'
                : Number(pedido.valor_total).toLocaleString('pt-BR', {
                    style: 'currency',
                    currency: 'BRL',
                  })}
              {pedido.urgente ? ' · Urgente' : ''}
            </strong>
          </div>
          {internal && (
            <div>
              <span>Processador</span>
              <strong>{pedido.operador_nome || 'Sem responsável'}</strong>
            </div>
          )}
        </div>
        <div className="case-clinical">
          <h2>Dados clínicos</h2>
          {pedido.itens.length ? (
            <ul>
              {pedido.itens.map((item, index) => (
                <li key={index}>
                  <strong>{item.servico}</strong> ·{' '}
                  {item.abrangencia === 'BOCA'
                    ? 'Boca toda'
                    : item.abrangencia === 'ARCADA'
                      ? item.alvos
                          .map((a) => (a === 'SUPERIOR' ? 'Arcada Superior' : 'Arcada Inferior'))
                          .join(' · ')
                      : `Elementos ${item.alvos.join(', ')}`}{' '}
                  · {item.quantidade} unidade(s)
                </li>
              ))}
            </ul>
          ) : (
            <p>
              {pedido.tipo_servico} · {pedido.dentes || 'Abrangência não registrada'}
            </p>
          )}
          <p className="clinical-note">{pedido.observacoes || 'Sem observações clínicas.'}</p>
          {pedido.componentes_implante && (
            <details>
              <summary>Componentes de implante</summary>
              <div className="clinical-note">
                {(() => {
                  try {
                    return (
                      JSON.parse(pedido.componentes_implante!) as {
                        dentes: number[];
                        marcaModelo: string;
                      }[]
                    ).map((c, i) => (
                      <p key={i}>
                        Elementos {c.dentes.join(', ')} · {c.marcaModelo}
                      </p>
                    ));
                  } catch {
                    return <p>Informações anteriores disponíveis para conferência.</p>;
                  }
                })()}
                {pedido.dentes_sem_implante?.length > 0 && (
                  <p>Sem implante: {pedido.dentes_sem_implante.join(', ')}</p>
                )}
              </div>
            </details>
          )}
        </div>
      </section>
      {pedido.status === 'RETRABALHO_CLIENTE' && (
        <section className="case-pending">
          <MessageSquare size={18} />
          <div>
            <strong>Retrabalho pendente · aguardando informação do cliente</strong>
            <p>{pedido.pendencia_cliente}</p>
          </div>
        </section>
      )}
      <section className="case-actions" aria-label="Ações do pedido">
        {canProduce && ['PENDENTE', 'RETRABALHO_OPERADOR'].includes(pedido.status) && (
          <button
            className="btn btn-primary"
            disabled={busy}
            onClick={() => void perform('iniciar_producao')}
          >
            <Play size={15} />
            Iniciar Produção
          </button>
        )}
        {manager &&
          pedido.status === 'INICIADO' &&
          button('Remover início', 'REMOVER', <RotateCcw size={15} />)}
        {canProduce &&
          ['INICIADO', 'RETRABALHO_OPERADOR'].includes(pedido.status) &&
          button('Finalizar Produção', 'FINALIZAR', <FileCheck size={15} />)}
        {internal && button('Adicionar Comentário', 'COMENTAR', <MessageSquare size={15} />)}
        {canProduce &&
          ['PENDENTE', 'INICIADO', 'RETRABALHO_OPERADOR'].includes(pedido.status) &&
          button('Ajuste Cliente', 'AJUSTE', <RotateCcw size={15} />)}
        {((manager && ['EM_APROVACAO', 'FINALIZADO'].includes(pedido.status)) ||
          (!internal && pedido.status === 'FINALIZADO')) &&
          button('Retrabalho Operador', 'RETRABALHO', <RotateCcw size={15} />)}
        {manager && !terminal && button('Reatribuir Operador', 'ATRIBUIR', <UserRound size={15} />)}
        {manager &&
          pedido.status === 'EM_APROVACAO' &&
          button('Aprovar e liberar entrega', 'APROVAR', <Check size={15} />)}
        {!internal &&
          pedido.status === 'RETRABALHO_CLIENTE' &&
          button('Atender solicitação', 'RESPONDER', <Check size={15} />)}
        {!internal && editable && (
          <Link className="btn btn-secondary" to={`/pedidos/${id}/editar`}>
            Editar dados / anexos
          </Link>
        )}
        {(manager || !internal) &&
          !terminal &&
          button(manager ? 'Cancelar ID' : 'Solicitar cancelamento', 'CANCELAR', <X size={15} />)}
      </section>
      {action === 'RESPONDER' &&
        reasonForm('Atender solicitação', 'satisfazer_solicitacao', 'resposta')}
      {action === 'REMOVER' &&
        reasonForm('Remover início sem apagar dados', 'remover_inicio', 'motivo')}
      {action === 'AJUSTE' &&
        reasonForm(
          'Solicitar ajuste ao cliente',
          'solicitar_retrabalho_cliente',
          'motivo_retrabalho'
        )}
      {action === 'RETRABALHO' &&
        reasonForm('Solicitar retrabalho ao operador', 'solicitar_retrabalho', 'motivo_retrabalho')}
      {action === 'COMENTAR' && reasonForm('Adicionar comentário interno', 'comentar', 'texto')}
      {action === 'ATRIBUIR' && (
        <form
          className="notice workspace-stack"
          onSubmit={(e) => {
            e.preventDefault();
            void perform('atribuir_operador', { operador_id: Number(target) });
          }}
        >
          <label>
            Processador
            <select
              className="form-control"
              value={target}
              required
              onChange={(e) => setTarget(e.target.value)}
            >
              <option value="">Selecione</option>
              {processors.map((p) => (
                <option key={p.id} value={p.id}>
                  {p.first_name || p.username}
                </option>
              ))}
            </select>
          </label>
          <button className="btn btn-primary" disabled={!target || busy}>
            Confirmar atribuição
          </button>
        </form>
      )}
      {action === 'APROVAR' && (
        <section className="notice workspace-stack">
          <h3>Liberar entrega ao cliente?</h3>
          <p>Os arquivos selecionados na finalização ficarão disponíveis para download.</p>
          <button
            className="btn btn-primary"
            disabled={busy}
            onClick={() => void perform('aprovar_caso')}
          >
            Confirmar aprovação e liberação
          </button>
        </section>
      )}
      {(action === 'CANCELAR' || pedido.cancelamentos.some((r) => r.estado === 'PENDENTE')) && (
        <Cancellation
          id={pedido.id}
          version={pedido.updated_at}
          requests={pedido.cancelamentos}
          manager={manager}
          terminal={terminal}
          onClose={() => setAction('NONE')}
          onDone={async () => {
            setAction('NONE');
            await fetchData();
          }}
        />
      )}
      <section className="workspace-card case-resources">
        <div
          className="resource-tabs"
          role="tablist"
          aria-label="Recursos do pedido"
          onKeyDown={(e) => {
            if (['ArrowLeft', 'ArrowRight', 'Home', 'End'].includes(e.key)) {
              const tabs = Array.from(
                e.currentTarget.querySelectorAll<HTMLButtonElement>('[role="tab"]')
              );
              const current = tabs.indexOf(document.activeElement as HTMLButtonElement);
              const index =
                e.key === 'Home'
                  ? 0
                  : e.key === 'End'
                    ? tabs.length - 1
                    : (current + (e.key === 'ArrowRight' ? 1 : -1) + tabs.length) % tabs.length;
              e.preventDefault();
              tabs[index]?.focus();
              tabs[index]?.click();
            }
          }}
        >
          <button
            role="tab"
            aria-selected={tab === 'arquivos'}
            tabIndex={tab === 'arquivos' ? 0 : -1}
            onClick={() => setTab('arquivos')}
            id="files-tab"
            aria-controls="files-panel"
          >
            Arquivos <span>{pedido.anexos.filter((a) => !a.retirado_em).length}</span>
          </button>
          {internal && (
            <button
              role="tab"
              aria-selected={tab === 'historico'}
              tabIndex={tab === 'historico' ? 0 : -1}
              onClick={() => setTab('historico')}
              id="audit-tab"
              aria-controls="audit-panel"
            >
              Histórico <span>{audit.length}</span>
            </button>
          )}
        </div>
        {tab === 'arquivos' ? (
          <div role="tabpanel" id="files-panel" aria-labelledby="files-tab">
            {action === 'FINALIZAR' && (
              <section className="notice workspace-stack">
                <h3>Finalizar produção</h3>
                <p>
                  Envie os arquivos da equipe e marque os que compõem a entrega. O gestor deverá
                  aprovar antes da liberação ao cliente.
                </p>
                <button
                  className="btn btn-primary"
                  disabled={busy || !delivery.length}
                  onClick={() => void perform('finalizar_caso', { arquivos_entrega: delivery })}
                >
                  <Upload size={15} />
                  Finalizar com {delivery.length} arquivo(s)
                </button>
              </section>
            )}
            <CaseFiles
              id={pedido.id}
              version={pedido.updated_at}
              files={pedido.anexos}
              internal={internal}
              editable={editable}
              onDone={fetchData}
              delivery={delivery}
              onDelivery={action === 'FINALIZAR' ? setDelivery : undefined}
              maxBytes={pedido.limite_arquivo}
            />
          </div>
        ) : (
          <div role="tabpanel" id="audit-panel" aria-labelledby="audit-tab" className="audit-list">
            {audit.map((h) => (
              <article key={h.id}>
                <div>
                  <strong>
                    {h.status_anterior !== h.status_novo
                      ? `${statusLabels[h.status_anterior] || 'Criação'} → ${statusLabels[h.status_novo]}`
                      : 'Registro do caso'}
                  </strong>
                  <small>
                    {h.usuario_nome} · {dateLabel(h.data_transicao)}
                  </small>
                </div>
                {h.motivo_retrabalho && <p>{h.motivo_retrabalho}</p>}
                {h.detalhes_alteracao && <p>{h.detalhes_alteracao}</p>}
              </article>
            ))}
          </div>
        )}
      </section>
      {internal && (
        <section className="workspace-card visible-instructions">
          <h2>Comentários e solicitações de retrabalho</h2>
          {audit.filter(
            (h) =>
              h.motivo_retrabalho ||
              h.detalhes_alteracao?.startsWith('Comentário interno:') ||
              h.detalhes_alteracao?.startsWith('Solicitação atendida pelo cliente:')
          ).length === 0 ? (
            <p className="muted">Nenhuma orientação registrada.</p>
          ) : (
            audit
              .filter(
                (h) =>
                  h.motivo_retrabalho ||
                  h.detalhes_alteracao?.startsWith('Comentário interno:') ||
                  h.detalhes_alteracao?.startsWith('Solicitação atendida pelo cliente:')
              )
              .map((h) => (
                <article key={h.id}>
                  <strong>
                    {h.motivo_retrabalho
                      ? 'Solicitação de retrabalho / informação'
                      : h.detalhes_alteracao?.startsWith('Comentário interno:')
                        ? 'Comentário interno'
                        : 'Resposta do cliente'}
                  </strong>
                  <small>
                    {h.usuario_nome} · {dateLabel(h.data_transicao)}
                  </small>
                  <p>{h.motivo_retrabalho || h.detalhes_alteracao}</p>
                </article>
              ))
          )}
        </section>
      )}
      {!internal &&
        pedido.cancelamentos.length > 0 &&
        action !== 'CANCELAR' &&
        !pedido.cancelamentos.some((r) => r.estado === 'PENDENTE') && (
          <section className="workspace-card">
            <h2>Decisão de cancelamento</h2>
            <p>
              {pedido.cancelamentos[0].estado} · {pedido.cancelamentos[0].justificativa}
            </p>
          </section>
        )}
    </div>
  );
}
