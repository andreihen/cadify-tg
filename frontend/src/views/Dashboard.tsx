import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';
import api from '../services/api';
import { Search, Plus, Calendar, Clock, AlertTriangle, Layers, UserCog, ExternalLink, Edit3, X } from 'lucide-react';

interface Pedido {
  id: number;
  nome_paciente: string;
  dentista_nome: string;
  operador_nome: string | null;
  tipo_servico: string;
  cor: string;
  status: 'PENDENTE' | 'INICIADO' | 'RETRABALHO_OPERADOR' | 'RETRABALHO_CLIENTE' | 'EM_APROVACAO' | 'FINALIZADO' | 'CANCELADO';
  urgente: boolean;
  data_criacao: string;
  prazo_original: string | null;
  prazo_ajustado: string | null;
  dentes?: string;
  elementos?: string;
  componentes_implante?: string | null;
  observacoes?: string | null;
}

const getServiceGroups = (elementosStr?: string, fallbackServicesStr?: string, fallbackTeethStr?: string) => {
  const groups: Record<string, number[]> = {};

  if (elementosStr) {
    try {
      const raw = JSON.parse(elementosStr);
      Object.entries(raw).forEach(([tooth, services]) => {
        const toothNum = Number(tooth);
        if (isNaN(toothNum)) return;

        const servList: string[] = Array.isArray(services)
          ? services
          : typeof services === 'string'
            ? [services]
            : [];

        servList.forEach((s: string) => {
          if (!s) return;
          if (!groups[s]) groups[s] = [];
          if (!groups[s].includes(toothNum)) {
            groups[s].push(toothNum);
          }
        });
      });
    } catch (e) {
      console.error('Falha ao processar elementos:', e);
    }
  }

  // Se não encontrou elementos mapeados no JSON, usa o tipo_servico e dentes gerais
  if (Object.keys(groups).length === 0 && fallbackServicesStr) {
    const services = fallbackServicesStr.split(',').map(s => s.trim()).filter(Boolean);
    const teeth = (fallbackTeethStr || '').split(',').map(t => Number(t.trim())).filter(n => !isNaN(n));
    services.forEach(s => {
      groups[s] = teeth;
    });
  }

  // Ordena os dentes numericamente
  Object.keys(groups).forEach(s => {
    groups[s].sort((a, b) => a - b);
  });

  return groups;
};

const getImplantComponents = (compStr?: string | null) => {
  if (!compStr) return [];
  try {
    const parsed = JSON.parse(compStr);
    if (Array.isArray(parsed)) {
      return parsed.filter(c => (c.dentes && c.dentes.length > 0) || (c.marcaModelo && c.marcaModelo.trim() !== ''));
    }
  } catch (e) {
    console.error('Falha ao parsear componentes_implante:', e);
  }
  return [];
};

const Dashboard: React.FC = () => {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [pedidos, setPedidos] = useState<Pedido[]>([]);
  const [selectedPedido, setSelectedPedido] = useState<Pedido | null>(null);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [statusFilter, setStatusFilter] = useState<string>('');

  const fetchPedidos = async () => {
    try {
      setLoading(true);
      const response = await api.get<Pedido[]>('/pedidos/');
      setPedidos(response.data);
    } catch (error) {
      console.error('Erro ao buscar pedidos:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchPedidos();
  }, []);

  // Calculate KPIs for active production lifecycle states
  const kpis = {
    semOperador: pedidos.filter((p) => p.status === 'PENDENTE' && !p.operador_nome).length,
    pendente: pedidos.filter((p) => p.status === 'PENDENTE').length, // For dentista, this is just all pendentes
    pendenteComOperador: pedidos.filter((p) => p.status === 'PENDENTE' && p.operador_nome).length,
    production: pedidos.filter((p) => p.status === 'INICIADO').length,
    reworkOperador: pedidos.filter((p) => p.status === 'RETRABALHO_OPERADOR').length,
    reworkCliente: pedidos.filter((p) => p.status === 'RETRABALHO_CLIENTE').length,
    emAprovacao: pedidos.filter((p) => p.status === 'EM_APROVACAO').length,
    completed: pedidos.filter((p) => p.status === 'FINALIZADO').length,
  };

  // Filter list - active cases only (exclude FINALIZADO depending on logic, but currently we show them)
  const filteredPedidos = pedidos.filter((pedido) => {
    if (pedido.status === 'CANCELADO') return false;

    const matchesSearch =
      pedido.nome_paciente.toLowerCase().includes(searchTerm.toLowerCase()) ||
      pedido.id.toString().includes(searchTerm) ||
      pedido.tipo_servico.toLowerCase().includes(searchTerm.toLowerCase());

    let matchesStatus = true;
    if (statusFilter === 'SEM_OPERADOR') {
      matchesStatus = pedido.status === 'PENDENTE' && !pedido.operador_nome;
    } else if (statusFilter === 'PENDENTE_COM_OPERADOR') {
      matchesStatus = pedido.status === 'PENDENTE' && !!pedido.operador_nome;
    } else if (statusFilter === 'RETRABALHO') {
      matchesStatus = pedido.status === 'RETRABALHO_OPERADOR' || pedido.status === 'RETRABALHO_CLIENTE';
    } else if (statusFilter !== '') {
      matchesStatus = pedido.status === statusFilter;
    }

    return matchesSearch && matchesStatus;
  });

  const getStatusBadge = (status: string) => {
    const labels: Record<string, { label: string; class: string }> = {
      PENDENTE: { label: 'Pendente', class: 'badge-pending' },
      INICIADO: { label: 'Iniciado', class: 'badge-production' },
      RETRABALHO_OPERADOR: { label: 'Retrabalho Operador', class: 'badge-rework' },
      RETRABALHO_CLIENTE: { label: 'Retrabalho Cliente', class: 'badge-rework' },
      EM_APROVACAO: { label: 'Em Aprovação', class: 'badge-pending' }, // or badge-production depending on style
      FINALIZADO: { label: 'Finalizado', class: 'badge-completed' },
      CANCELADO: { label: 'Cancelado', class: 'badge-rework' },
    };
    const info = labels[status] || { label: status, class: '' };
    return <span className={`badge ${info.class}`}>{info.label}</span>;
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '18px' }}>
      {/* KPI Cards Grid Compacto */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))',
          gap: '12px',
        }}
      >
        {user?.role === 'GESTOR' && (
          <div
            className="glass-card"
            onClick={() => setStatusFilter('SEM_OPERADOR')}
            style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--status-pending)' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--status-pending)' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Sem Operador</span>
              <UserCog size={15} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.semOperador}</h2>
          </div>
        )}

        {(user?.role === 'GESTOR' || user?.role === 'OPERADOR') && (
          <div
            className="glass-card"
            onClick={() => setStatusFilter('PENDENTE')}
            style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--primary-blue)' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--primary-blue)' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Pendente</span>
              <Layers size={15} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.pendenteComOperador}</h2>
          </div>
        )}

        {user?.role === 'DENTISTA' && (
          <div
            className="glass-card"
            onClick={() => setStatusFilter('PENDENTE')}
            style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--primary-blue)' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--primary-blue)' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Pendente</span>
              <Layers size={15} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.pendente}</h2>
          </div>
        )}

        {user?.role !== 'DENTISTA' && (
          <div
            className="glass-card"
            onClick={() => setStatusFilter('INICIADO')}
            style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--status-production)' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--status-production)' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Iniciado</span>
              <Clock size={15} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.production}</h2>
          </div>
        )}

        {user?.role === 'DENTISTA' ? (
          <div
            className="glass-card"
            onClick={() => setStatusFilter('RETRABALHO_CLIENTE')}
            style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--status-rework)' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--status-rework)' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Retrabalho</span>
              <AlertTriangle size={15} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.reworkCliente}</h2>
          </div>
        ) : (
          <div
            className="glass-card"
            onClick={() => setStatusFilter('RETRABALHO')}
            style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--status-rework)' }}
          >
            <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--status-rework)' }}>
              <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Retrabalhos</span>
              <AlertTriangle size={15} />
            </div>
            <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.reworkOperador + kpis.reworkCliente}</h2>
          </div>
        )}

        <div
          className="glass-card"
          onClick={() => setStatusFilter('EM_APROVACAO')}
          style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--status-pending)' }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--status-pending)' }}>
            <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>Em Aprovação</span>
            <Clock size={15} />
          </div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.emAprovacao}</h2>
        </div>

        <div
          className="glass-card"
          onClick={() => setStatusFilter('FINALIZADO')}
          style={{ padding: '12px 16px', cursor: 'pointer', borderLeft: '3px solid var(--status-completed)' }}
        >
          <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', color: 'var(--status-completed)' }}>
            <span style={{ fontSize: '0.75rem', fontWeight: 600, textTransform: 'uppercase' }}>{user?.role === 'DENTISTA' ? 'Finalizados' : 'Recém Finalizados'}</span>
            <Clock size={15} />
          </div>
          <h2 style={{ fontSize: '1.4rem', fontWeight: 700, margin: '4px 0 0' }}>{kpis.completed}</h2>
        </div>
      </div>

      {/* Filter and Table Container */}
      <div className="glass-card" style={{ padding: '30px' }}>
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            marginBottom: '20px',
            flexWrap: 'wrap',
            gap: '15px',
          }}
        >
          {/* Left group: Search and Filter */}
          <div style={{ display: 'flex', gap: '65px', flexWrap: 'wrap', flex: 1, maxWidth: '600px' }}>
            {/* Search bar */}
            <div style={{ position: 'relative', width: '100%', maxWidth: '280px' }}>
              <Search
                size={18}
                style={{
                  position: 'absolute',
                  left: '12px',
                  top: '50%',
                  transform: 'translateY(-50%)',
                  color: 'var(--text-muted)',
                }}
              />
              <input
                type="text"
                placeholder="Buscar paciente ou serviço..."
                className="form-control"
                style={{ paddingLeft: '38px', height: '40px' }}
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
              />
            </div>

            {/* Status Select */}
            <div style={{ display: 'flex', gap: '10px', alignItems: 'center' }}>
              <span style={{ fontSize: '0.9rem', color: 'var(--text-muted)' }}>Status:</span>
              <select
                className="form-control"
                style={{ height: '40px', width: '200px', padding: '0 12px' }}
                value={statusFilter}
                onChange={(e) => setStatusFilter(e.target.value)}
              >
                <option value="">Fila Ativa (Todos)</option>
                {user?.role === 'GESTOR' && <option value="SEM_OPERADOR">Sem Operador</option>}
                <option value="PENDENTE">Pendente</option>
                <option value="INICIADO">Iniciado</option>
                <option value="RETRABALHO">Retrabalho (Todos)</option>
                <option value="RETRABALHO_OPERADOR">Retrabalho Operador</option>
                <option value="RETRABALHO_CLIENTE">Retrabalho Cliente</option>
                <option value="EM_APROVACAO">Em Aprovação</option>
                <option value="FINALIZADO">Finalizados</option>
              </select>
            </div>
          </div>

          {/* Right group: Novo Pedido button (Dentista only) */}
          {user?.role === 'DENTISTA' && (
            <button
              onClick={() => navigate('/pedidos/novo')}
              className="btn btn-primary"
              style={{
                height: '40px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                fontSize: '0.9rem',
                fontWeight: 600,
                padding: '0 20px',
                borderRadius: 'var(--radius-sm)'
              }}
            >
              <Plus size={18} />
              <span>Novo Pedido</span>
            </button>
          )}
        </div>

        {/* Table / List */}
        {loading ? (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>Carregando pedidos...</div>
        ) : filteredPedidos.length === 0 ? (
          <div style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
            Nenhum caso ativo em andamento no momento.
          </div>
        ) : (
          <div className="table-container">
            <table className="custom-table">
              <thead>
                <tr>
                  <th>ID</th>
                  <th>Paciente</th>
                  <th>Dentista</th>
                  <th>Operador</th>
                  <th>Prazo</th>
                  <th>Status</th>
                  <th style={{ textAlign: 'center' }}>Ações</th>
                </tr>
              </thead>
              <tbody>
                {filteredPedidos.map((pedido) => {
                  const isSelected = selectedPedido?.id === pedido.id;
                  return (
                    <tr
                      key={pedido.id}
                      onClick={() => setSelectedPedido(isSelected ? null : pedido)}
                      onDoubleClick={() => navigate(`/pedidos/${pedido.id}`)}
                      style={{
                        cursor: 'pointer',
                        transition: 'all 0.15s ease',
                        background: isSelected
                          ? 'rgba(0, 242, 254, 0.12)'
                          : pedido.urgente
                            ? 'rgba(231, 76, 60, 0.06)'
                            : undefined,
                        borderLeft: isSelected
                          ? '4px solid var(--primary-cyan)'
                          : pedido.urgente
                            ? '3px solid var(--status-rework)'
                            : undefined,
                      }}
                      title="Clique para selecionar e ver detalhes abaixo"
                    >
                      <td style={{ fontWeight: 600, color: 'var(--primary-cyan)' }}>
                        {pedido.urgente && <span style={{ marginRight: '6px' }} title="Urgente">🚨</span>}
                        #{pedido.id}
                      </td>
                      <td style={{ fontWeight: 500 }}>{pedido.nome_paciente}</td>
                      <td style={{ color: 'var(--text-muted)' }}>{pedido.dentista_nome}</td>
                      <td style={{ color: 'var(--text-muted)' }}>{pedido.operador_nome || '-'}</td>
                      <td>
                        {pedido.prazo_ajustado || pedido.prazo_original ? (
                          <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                            <Calendar size={14} color="var(--text-muted)" />
                            <span>{new Date(pedido.prazo_ajustado || pedido.prazo_original || '').toLocaleDateString('pt-BR')}</span>
                          </div>
                        ) : (
                          '-'
                        )}
                      </td>
                      <td>{getStatusBadge(pedido.status)}</td>
                      <td style={{ textAlign: 'center' }}>
                        <div style={{ display: 'flex', gap: '8px', justifyContent: 'center' }}>
                          <button
                            onClick={(e) => {
                              e.stopPropagation();
                              navigate(`/pedidos/${pedido.id}`);
                            }}
                            className="btn btn-secondary"
                            style={{ padding: '6px 12px', fontSize: '0.85rem' }}
                          >
                            Ver
                          </button>
                          {(pedido.status === 'PENDENTE' || pedido.status === 'RETRABALHO_CLIENTE') && (
                            <button
                              onClick={(e) => {
                                e.stopPropagation();
                                navigate(`/pedidos/${pedido.id}/editar`);
                              }}
                              className="btn btn-primary"
                              style={{ padding: '6px 12px', fontSize: '0.85rem', minWidth: 'auto' }}
                            >
                              Editar
                            </button>
                          )}
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}

        {/* Painel Inferior Compacto de Informações Rápidas do Caso Selecionado */}
        {selectedPedido && (() => {
          const serviceGroups = getServiceGroups(
            selectedPedido.elementos,
            selectedPedido.tipo_servico,
            selectedPedido.dentes
          );
          const serviceEntries = Object.entries(serviceGroups);
          const implantComponents = getImplantComponents(selectedPedido.componentes_implante);

          return (
            <div
              className="glass-card animate-fade-in"
              style={{
                marginTop: '14px',
                padding: '14px 18px',
                border: '1px solid rgba(0, 242, 254, 0.35)',
                background: 'rgba(15, 23, 42, 0.95)',
                boxShadow: '0 6px 24px rgba(0, 0, 0, 0.35), 0 0 10px rgba(0, 242, 254, 0.08)',
                display: 'flex',
                flexDirection: 'column',
                gap: '10px',
                borderRadius: '12px',
              }}
            >
              {/* Header Compacto */}
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', flexWrap: 'wrap', gap: '8px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', flexWrap: 'wrap' }}>
                  <span style={{ fontWeight: 700, fontSize: '1.05rem', color: 'var(--primary-cyan)' }}>
                    {selectedPedido.urgente && <span style={{ marginRight: '4px' }} title="Urgente">🚨</span>}
                    #{selectedPedido.id}
                  </span>
                  <span style={{ fontSize: '0.95rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    {selectedPedido.nome_paciente}
                  </span>
                  <div>{getStatusBadge(selectedPedido.status)}</div>
                  {selectedPedido.urgente && (
                    <span style={{
                      padding: '2px 6px',
                      borderRadius: '4px',
                      background: 'rgba(231, 76, 60, 0.2)',
                      color: 'var(--status-rework)',
                      fontSize: '0.7rem',
                      fontWeight: 700,
                      border: '1px solid var(--status-rework)',
                    }}>
                      URGENTE
                    </span>
                  )}
                </div>

                <div style={{ display: 'flex', gap: '8px', alignItems: 'center' }}>
                  <button
                    onClick={() => navigate(`/pedidos/${selectedPedido.id}`)}
                    className="btn btn-secondary"
                    style={{ padding: '5px 10px', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '5px' }}
                  >
                    <ExternalLink size={13} /> Ver Completo
                  </button>
                  {(selectedPedido.status === 'PENDENTE' || selectedPedido.status === 'RETRABALHO_CLIENTE') && (
                    <button
                      onClick={() => navigate(`/pedidos/${selectedPedido.id}/editar`)}
                      className="btn btn-primary"
                      style={{ padding: '5px 10px', fontSize: '0.8rem', minWidth: 'auto', display: 'flex', alignItems: 'center', gap: '5px' }}
                    >
                      <Edit3 size={13} /> Editar
                    </button>
                  )}
                  <button
                    onClick={() => setSelectedPedido(null)}
                    style={{
                      background: 'rgba(255, 255, 255, 0.05)',
                      border: '1px solid var(--border-color)',
                      borderRadius: '6px',
                      padding: '4px',
                      color: 'var(--text-muted)',
                      cursor: 'pointer',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                    title="Fechar"
                  >
                    <X size={15} />
                  </button>
                </div>
              </div>

              {/* Informações Básicas em Linha Compacta */}
              <div style={{
                display: 'flex',
                flexWrap: 'wrap',
                gap: '16px',
                padding: '8px 12px',
                background: 'rgba(255, 255, 255, 0.02)',
                borderRadius: '8px',
                border: '1px solid rgba(255, 255, 255, 0.05)',
                fontSize: '0.8rem',
              }}>
                <div>
                  <span style={{ color: 'var(--text-muted)', marginRight: '5px' }}>Dentista:</span>
                  <strong style={{ color: 'var(--text-main)' }}>{selectedPedido.dentista_nome}</strong>
                </div>
                <div>
                  <span style={{ color: 'var(--text-muted)', marginRight: '5px' }}>Operador:</span>
                  <strong style={{ color: selectedPedido.operador_nome ? 'var(--text-main)' : 'var(--status-pending)' }}>
                    {selectedPedido.operador_nome || 'Aguardando'}
                  </strong>
                </div>
                <div>
                  <span style={{ color: 'var(--text-muted)', marginRight: '5px' }}>Prazo:</span>
                  <strong style={{ color: 'var(--text-main)' }}>
                    {selectedPedido.prazo_ajustado || selectedPedido.prazo_original
                      ? new Date(selectedPedido.prazo_ajustado || selectedPedido.prazo_original || '').toLocaleDateString('pt-BR')
                      : 'Não definido'}
                  </strong>
                </div>
                <div>
                  <span style={{ color: 'var(--text-muted)', marginRight: '5px' }}>Criado em:</span>
                  <strong style={{ color: 'var(--text-main)' }}>
                    {new Date(selectedPedido.data_criacao).toLocaleDateString('pt-BR')}
                  </strong>
                </div>
              </div>

              {/* Detalhamento de Serviços e Dentes Compacto */}
              <div
                style={{
                  border: '1px solid rgba(0, 242, 254, 0.2)',
                  borderRadius: '8px',
                  background: 'rgba(0, 0, 0, 0.25)',
                  maxHeight: '160px',
                  overflowY: 'auto',
                }}
              >
                {serviceEntries.length === 0 ? (
                  <div style={{ padding: '10px', color: 'var(--text-muted)', textAlign: 'center', fontSize: '0.8rem' }}>
                    Nenhum serviço mapeado.
                  </div>
                ) : (
                  serviceEntries.map(([servico, dentes], idx) => (
                    <div
                      key={idx}
                      style={{
                        display: 'grid',
                        gridTemplateColumns: 'minmax(200px, 300px) 1fr',
                        alignItems: 'center',
                        padding: '7px 12px',
                        borderBottom: idx < serviceEntries.length - 1 ? '1px solid rgba(255, 255, 255, 0.05)' : 'none',
                        background: idx % 2 === 0 ? 'rgba(255, 255, 255, 0.015)' : 'transparent',
                        fontSize: '0.82rem',
                      }}
                    >
                      {/* Nome do Serviço */}
                      <div style={{ fontWeight: 600, color: '#e2e8f0' }}>
                        {servico}
                      </div>

                      {/* Dentes */}
                      <div style={{ display: 'flex', gap: '4px', flexWrap: 'wrap', alignItems: 'center' }}>
                        {dentes.map(t => (
                          <span
                            key={t}
                            style={{
                              padding: '1px 6px',
                              borderRadius: '3px',
                              background: 'rgba(0, 242, 254, 0.12)',
                              color: 'var(--primary-cyan)',
                              fontWeight: 700,
                              fontSize: '0.75rem',
                              border: '1px solid rgba(0, 242, 254, 0.25)',
                            }}
                          >
                            {t}
                          </span>
                        ))}
                      </div>
                    </div>
                  ))
                )}
              </div>

              {/* Componentes de Implante Compactos */}
              {implantComponents.length > 0 && (
                <div style={{ display: 'flex', flexDirection: 'column', gap: '4px' }}>
                  <span style={{ fontSize: '0.7rem', fontWeight: 700, color: 'var(--accent-purple)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                    Componentes de Implante
                  </span>
                  <div style={{ display: 'flex', flexWrap: 'wrap', gap: '6px' }}>
                    {implantComponents.map((comp, idx) => (
                      <div
                        key={idx}
                        style={{
                          padding: '4px 10px',
                          background: 'rgba(255, 255, 255, 0.03)',
                          borderRadius: '6px',
                          border: '1px solid rgba(255, 255, 255, 0.06)',
                          display: 'flex',
                          alignItems: 'center',
                          gap: '8px',
                          fontSize: '0.8rem',
                        }}
                      >
                        <div style={{ display: 'flex', alignItems: 'center', gap: '3px' }}>
                          <span style={{ color: 'var(--text-muted)' }}>Dentes:</span>
                          {comp.dentes && comp.dentes.length > 0 ? (
                            comp.dentes.map((t: string | number) => (
                              <span key={t} style={{
                                padding: '1px 5px',
                                background: 'rgba(0, 242, 254, 0.15)',
                                color: 'var(--primary-cyan)',
                                borderRadius: '3px',
                                fontWeight: 700,
                                fontSize: '0.75rem'
                              }}>
                                {t}
                              </span>
                            ))
                          ) : (
                            <span style={{ color: 'var(--text-muted)' }}>Geral</span>
                          )}
                        </div>
                        <div>
                          <span style={{ color: 'var(--text-muted)', marginRight: '4px' }}>Modelo:</span>
                          <strong style={{ color: 'var(--primary-cyan)' }}>{comp.marcaModelo || 'Não especificado'}</strong>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Observações Compactas */}
              {selectedPedido.observacoes && (
                <div style={{ fontSize: '0.8rem', background: 'rgba(255, 255, 255, 0.02)', padding: '6px 10px', borderRadius: '6px', border: '1px solid rgba(255, 255, 255, 0.05)' }}>
                  <strong style={{ color: 'var(--text-muted)', marginRight: '6px' }}>Obs:</strong>
                  <span style={{ color: 'var(--text-main)' }}>{selectedPedido.observacoes}</span>
                </div>
              )}
            </div>
          );
        })()}

      </div>
    </div>
  );
};

export default Dashboard;
