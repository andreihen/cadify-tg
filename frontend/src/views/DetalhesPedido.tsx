import React, { useCallback, useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import api, { resolveMediaUrl } from '../services/api';
import { useAuth } from '../context/AuthContext';
import {
  ArrowLeft,
  Download,
  Upload,
  AlertCircle,
  CheckCircle,
  Calendar,
  FileText,
  UserCog,
  Play,
  CheckCircle2,
  AlertTriangle,
  RotateCcw,
  Sparkles,
  Edit3,
  XCircle,
  FileCheck,
} from 'lucide-react';

interface Anexo {
  id: number;
  arquivo: string;
  descricao: string;
  uploaded_at: string;
}

interface Historico {
  id: number;
  usuario_nome: string;
  status_anterior: string | null;
  status_novo: string;
  motivo_retrabalho: string | null;
  detalhes_alteracao: string | null;
  data_transicao: string;
}

interface Pedido {
  id: number;
  nome_paciente: string;
  dentista: number;
  dentista_nome: string;
  operador: number | null;
  operador_nome: string | null;
  tipo_servico: string;
  cor: string;
  sexo: 'M' | 'F';
  status:
    | 'PENDENTE'
    | 'INICIADO'
    | 'RETRABALHO_OPERADOR'
    | 'RETRABALHO_CLIENTE'
    | 'EM_APROVACAO'
    | 'FINALIZADO'
    | 'CANCELADO';
  data_criacao: string;
  data_conclusao: string | null;
  prazo_original: string | null;
  prazo_ajustado: string | null;
  observacoes: string | null;
  dentes: string;
  elementos: string;
  componentes_implante: string | null;
  arquivo_entregavel: string | null;
  anexos: Anexo[];
  urgente: boolean;
  updated_at: string;
}

interface Usuario {
  id: number;
  username: string;
  first_name: string;
  role?: string;
}

const DetalhesPedido: React.FC = () => {
  const { id } = useParams<{ id: string }>();
  const navigate = useNavigate();
  const { user } = useAuth();

  const [pedido, setPedido] = useState<Pedido | null>(null);
  const [historico, setHistorico] = useState<Historico[]>([]);
  const [operadores, setOperadores] = useState<Usuario[]>([]);
  const [selectedOperador, setSelectedOperador] = useState('');

  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [successMessage, setSuccessMessage] = useState<string | null>(null);
  const [conflictError, setConflictError] = useState(false);
  const [actionLoading, setActionLoading] = useState(false);

  // Estados dos formulários de ações integradas
  const [activeActionTab, setActiveActionTab] = useState<
    'NONE' | 'FINALIZAR' | 'RETRABALHO_OPERADOR' | 'RETRABALHO_CLIENTE' | 'ATRIBUIR'
  >('NONE');
  const [motivoRework, setMotivoRework] = useState('');
  const [entregavelFile, setEntregavelFile] = useState<File | null>(null);

  const isOperador = user?.role === 'OPERADOR';
  const isGestor = user?.role === 'GESTOR' || user?.role === 'ADMIN' || !!user?.is_superuser;

  const isOwnerDentist = pedido && user && pedido.dentista === user.id;
  const showNotification = (msg: string) => {
    setSuccessMessage(msg);
    setTimeout(() => setSuccessMessage(null), 4000);
  };

  const fetchData = useCallback(async () => {
    try {
      setLoading(true);
      setConflictError(false);
      const [resPedido, resHistorico] = await Promise.all([
        api.get<Pedido>(`/pedidos/${id}/`),
        api.get<Historico[]>(`/pedidos/${id}/historico/`),
      ]);
      setPedido(resPedido.data);
      setHistorico(resHistorico.data);

      if (isGestor) {
        const resUsers = await api.get<Usuario[]>('/usuarios/');
        setOperadores(resUsers.data.filter((u) => u.role === 'OPERADOR' || !u.role));
      }
    } catch (err: any) {
      console.error(err);
      setError('Falha ao carregar detalhes do caso.');
    } finally {
      setLoading(false);
    }
  }, [id, isGestor]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleActionError = (err: any) => {
    if (err.response?.status === 409) {
      setConflictError(true);
      setError('Este caso foi modificado recentemente por outro usuário. Atualizando dados...');
      setTimeout(() => {
        fetchData();
        setError(null);
      }, 3000);
    } else {
      setError(err.response?.data?.error || err.response?.data?.detail || 'Erro ao processar a ação.');
    }
  };

  // 1. INICIAR PRODUÇÃO
  const handleIniciarProducao = async () => {
    if (!pedido) return;
    setActionLoading(true);
    setError(null);
    try {
      await api.post(`/pedidos/${pedido.id}/iniciar_producao/`, { updated_at: pedido.updated_at });
      showNotification('Produção iniciada com sucesso!');
      setActiveActionTab('NONE');
      await fetchData();
    } catch (err) {
      handleActionError(err);
    } finally {
      setActionLoading(false);
    }
  };

  // 2. FINALIZAR CASO / ENTREGAR CAD
  const handleFinalizarCaso = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pedido || !entregavelFile) {
      setError('Por favor, selecione o arquivo final (.STL / .PLY) para entrega.');
      return;
    }
    setActionLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append('arquivo_entregavel', entregavelFile);
      formData.append('updated_at', pedido.updated_at);
      await api.post(`/pedidos/${pedido.id}/finalizar_caso/`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      setEntregavelFile(null);
      setActiveActionTab('NONE');
      showNotification('Desenho CAD entregue! Caso enviado para aprovação do dentista.');
      await fetchData();
    } catch (err) {
      handleActionError(err);
    } finally {
      setActionLoading(false);
    }
  };

  // 3. APROVAR CASO
  const handleAprovarCaso = async () => {
    if (!pedido) return;
    if (!window.confirm('Confirmar aprovação do caso clínico? Esta ação concluirá o serviço.')) return;
    setActionLoading(true);
    setError(null);
    try {
      await api.post(`/pedidos/${pedido.id}/aprovar_caso/`, { updated_at: pedido.updated_at });
      showNotification('Caso aprovado e finalizado com sucesso!');
      setActiveActionTab('NONE');
      await fetchData();
    } catch (err) {
      handleActionError(err);
    } finally {
      setActionLoading(false);
    }
  };

  // 4. RETRABALHO AO OPERADOR (Dentista solicita ajuste ao Cadista)
  const handleSolicitarRetrabalhoOperador = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pedido || !motivoRework.trim()) {
      setError('Por favor, descreva o motivo do ajuste necessário.');
      return;
    }
    setActionLoading(true);
    setError(null);
    try {
      await api.post(`/pedidos/${pedido.id}/solicitar_retrabalho/`, {
        motivo_retrabalho: motivoRework,
        updated_at: pedido.updated_at,
      });
      setActiveActionTab('NONE');
      setMotivoRework('');
      showNotification('Solicitação de ajuste enviada ao operador!');
      await fetchData();
    } catch (err) {
      handleActionError(err);
    } finally {
      setActionLoading(false);
    }
  };

  // 5. RETRABALHO AO CLIENTE (Operador solicita novo escaneamento ao Dentista)
  const handleSolicitarRetrabalhoCliente = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!pedido || !motivoRework.trim()) {
      setError('Por favor, informe a inconformidade do escaneamento.');
      return;
    }
    setActionLoading(true);
    setError(null);
    try {
      await api.post(`/pedidos/${pedido.id}/solicitar_retrabalho_cliente/`, {
        motivo_retrabalho: motivoRework,
        updated_at: pedido.updated_at,
      });
      setActiveActionTab('NONE');
      setMotivoRework('');
      showNotification('Solicitação de novo escaneamento enviada ao dentista!');
      await fetchData();
    } catch (err) {
      handleActionError(err);
    } finally {
      setActionLoading(false);
    }
  };

  // 6. ATRIBUIR OPERADOR (Gestor)
  const handleAtribuirOperador = async () => {
    if (!pedido || !selectedOperador) return;
    setActionLoading(true);
    setError(null);
    try {
      await api.post(`/pedidos/${pedido.id}/atribuir_operador/`, {
        operador_id: selectedOperador,
        updated_at: pedido.updated_at,
      });
      setActiveActionTab('NONE');
      showNotification('Operador designado com sucesso!');
      await fetchData();
    } catch (err) {
      handleActionError(err);
    } finally {
      setActionLoading(false);
    }
  };

  // 7. CANCELAR CASO
  const handleCancelarCaso = async () => {
    if (!pedido) return;
    if (
      !window.confirm(
        'Tem certeza de que deseja cancelar esta ordem de serviço? Esta ação não pode ser desfeita.'
      )
    )
      return;
    setActionLoading(true);
    setError(null);
    try {
      await api.post(`/pedidos/${pedido.id}/cancelar_caso/`, { updated_at: pedido.updated_at });
      navigate('/dashboard');
    } catch (err) {
      handleActionError(err);
      setActionLoading(false);
    }
  };

  if (loading) {
    return (
      <div style={{ textAlign: 'center', padding: '100px', color: 'var(--text-muted)' }}>
        Carregando dados do pedido...
      </div>
    );
  }

  if (!pedido) {
    return (
      <div className="glass-card" style={{ padding: '30px', textAlign: 'center' }}>
        <AlertCircle size={48} color="var(--status-rework)" style={{ margin: '0 auto 15px' }} />
        <h2 style={{ marginBottom: '10px' }}>Ocorreu um erro</h2>
        <p style={{ color: 'var(--text-muted)', marginBottom: '20px' }}>
          {error || 'Pedido não encontrado.'}
        </p>
        <button onClick={() => navigate('/dashboard')} className="btn btn-secondary">
          Voltar ao Painel
        </button>
      </div>
    );
  }

  // Parse elements JSON
  let elementos: Record<string, string> = {};
  try {
    elementos = JSON.parse(pedido.elementos || '{}');
  } catch (e) {
    console.error('Falha ao parsear elementos JSON:', e);
  }
  const selectedTeeth = Object.keys(elementos)
    .map(Number)
    .sort((a, b) => a - b);

  // Parse componentes_implante JSON
  let componentesImplanteList: Array<{ dentes: number[]; marcaModelo: string }> = [];
  if (pedido.componentes_implante) {
    try {
      const parsed = JSON.parse(pedido.componentes_implante);
      if (Array.isArray(parsed)) {
        componentesImplanteList = parsed.filter(
          (c) =>
            (c.dentes && c.dentes.length > 0) ||
            (c.marcaModelo && c.marcaModelo.trim() !== '')
        );
      }
    } catch (e) {
      console.error('Falha ao parsear componentes_implante:', e);
    }
  }

  const getStatusLabel = (status: string) => {
    const labels: Record<string, string> = {
      PENDENTE: 'Pendente',
      INICIADO: 'Em Produção (Iniciado)',
      RETRABALHO_OPERADOR: 'Retrabalho ao Operador',
      RETRABALHO_CLIENTE: 'Retrabalho ao Cliente',
      EM_APROVACAO: 'Em Aprovação',
      FINALIZADO: 'Finalizado',
      CANCELADO: 'Cancelado',
    };
    return labels[status] || status;
  };

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '24px' }}>
      {/* Alertas e Mensagens */}
      {successMessage && (
        <div
          className="animate-fade-in"
          style={{
            padding: '12px 20px',
            background: 'rgba(16, 185, 129, 0.15)',
            border: '1px solid #10b981',
            borderRadius: '8px',
            color: '#10b981',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            fontWeight: 600,
          }}
        >
          <CheckCircle size={18} color="#10b981" />
          <span>{successMessage}</span>
        </div>
      )}

      {conflictError && (
        <div
          style={{
            padding: '14px 20px',
            background: 'rgba(231, 76, 60, 0.15)',
            border: '1px solid var(--status-rework)',
            borderRadius: '8px',
            color: '#fff',
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
          }}
        >
          <AlertCircle size={20} color="var(--status-rework)" />
          <span>{error}</span>
        </div>
      )}

      {/* Header com Navegação e Status */}
      <div
        style={{
          display: 'flex',
          justifyContent: 'space-between',
          alignItems: 'center',
          flexWrap: 'wrap',
          gap: '15px',
        }}
      >
        <div style={{ display: 'flex', alignItems: 'center', gap: '15px' }}>
          <button
            onClick={() => navigate('/dashboard')}
            className="btn btn-secondary"
            style={{ padding: '8px 12px', display: 'flex', alignItems: 'center', gap: '6px' }}
          >
            <ArrowLeft size={18} />
            <span>Voltar ao Painel</span>
          </button>
          <div>
            <h1
              style={{
                fontSize: '1.7rem',
                margin: 0,
                fontWeight: 700,
                display: 'flex',
                alignItems: 'center',
                gap: '10px',
                flexWrap: 'wrap',
              }}
            >
              <span style={{ color: 'var(--primary-cyan)' }}>OS #{pedido.id}</span>
              <span>-</span>
              <span>{pedido.nome_paciente}</span>
              {pedido.urgente && (
                <span
                  style={{
                    fontSize: '0.75rem',
                    padding: '4px 10px',
                    borderRadius: '12px',
                    boxShadow: '0 0 10px var(--status-rework)',
                    backgroundColor: 'var(--status-rework)',
                    color: '#fff',
                    fontWeight: 700,
                  }}
                >
                  🚨 URGENTE
                </span>
              )}
            </h1>
            <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', marginTop: '4px' }}>
              Criado em {new Date(pedido.data_criacao).toLocaleString('pt-BR')} por Dr(a).{' '}
              {pedido.dentista_nome}
            </p>
          </div>
        </div>

        <div style={{ display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
          {pedido.status !== 'FINALIZADO' &&
            pedido.status !== 'CANCELADO' &&
            (isGestor || isOwnerDentist) && (
              <button
                onClick={handleCancelarCaso}
                className="btn"
                disabled={actionLoading}
                style={{
                  borderRadius: 'var(--radius-sm)',
                  padding: '8px 14px',
                  fontSize: '0.82rem',
                  fontWeight: 600,
                  cursor: 'pointer',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  borderColor: 'var(--status-rework)',
                  color: 'var(--status-rework)',
                  background: 'rgba(231, 76, 60, 0.08)',
                  border: '1px solid',
                  transition: 'all 0.2s ease',
                }}
              >
                <XCircle size={15} />
                <span>Cancelar OS</span>
              </button>
            )}

          <div
            style={{
              display: 'flex',
              alignItems: 'center',
              gap: '8px',
              background: 'rgba(255, 255, 255, 0.04)',
              padding: '6px 14px',
              borderRadius: '8px',
              border: '1px solid var(--border-color)',
            }}
          >
            <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>Status:</span>
            <span style={{ fontWeight: 700, color: 'var(--primary-cyan)', fontSize: '0.9rem' }}>
              {getStatusLabel(pedido.status)}
            </span>
          </div>
        </div>
      </div>

      {/* ========================================================================= */}
      {/* 🚀 CAMPO CENTRALIZADO DE AÇÕES DO CASO (INICIAR, FINALIZAR, RETRABALHO, APROVAR) */}
      {/* ========================================================================= */}
      <div
        className="glass-card animate-fade-in"
        style={{
          padding: '24px',
          border: '1px solid rgba(0, 242, 254, 0.3)',
          background: 'linear-gradient(180deg, rgba(19, 24, 38, 0.95) 0%, rgba(11, 15, 25, 0.98) 100%)',
          boxShadow: '0 8px 30px rgba(0, 0, 0, 0.4), 0 0 15px rgba(0, 242, 254, 0.08)',
          borderRadius: '12px',
          display: 'flex',
          flexDirection: 'column',
          gap: '18px',
        }}
      >
        {/* Header do Campo de Ações */}
        <div
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            alignItems: 'center',
            borderBottom: '1px solid rgba(255, 255, 255, 0.08)',
            paddingBottom: '14px',
            flexWrap: 'wrap',
            gap: '10px',
          }}
        >
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <div
              style={{
                width: '36px',
                height: '36px',
                borderRadius: '8px',
                background: 'rgba(0, 242, 254, 0.15)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                color: 'var(--primary-cyan)',
              }}
            >
              <Sparkles size={20} />
            </div>
            <div>
              <h2 style={{ fontSize: '1.2rem', fontWeight: 700, margin: 0, color: 'var(--text-main)' }}>
                Painel de Controle e Ações da OS
              </h2>
              <span style={{ fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                Ações do ciclo de vida: Iniciar produção, entregar desenho, solicitar retrabalho e aprovação
              </span>
            </div>
          </div>

          <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
            <span
              style={{
                padding: '4px 10px',
                borderRadius: '6px',
                fontSize: '0.75rem',
                fontWeight: 600,
                background:
                  pedido.status === 'FINALIZADO'
                    ? 'rgba(46, 204, 113, 0.15)'
                    : pedido.status === 'INICIADO'
                    ? 'rgba(74, 144, 226, 0.15)'
                    : pedido.status.includes('RETRABALHO')
                    ? 'rgba(231, 76, 60, 0.15)'
                    : 'rgba(245, 166, 35, 0.15)',
                color:
                  pedido.status === 'FINALIZADO'
                    ? 'var(--status-completed)'
                    : pedido.status === 'INICIADO'
                    ? 'var(--status-production)'
                    : pedido.status.includes('RETRABALHO')
                    ? 'var(--status-rework)'
                    : 'var(--status-pending)',
                border: '1px solid currentColor',
              }}
            >
              ● {getStatusLabel(pedido.status)}
            </span>
          </div>
        </div>

        {/* Botões Aglomerados de Ação Rápida */}
        <div
          style={{
            display: 'flex',
            flexWrap: 'wrap',
            gap: '12px',
            alignItems: 'center',
          }}
        >
          {/* 1. BOTÃO INICIAR PRODUÇÃO */}
          {(pedido.status === 'PENDENTE' || pedido.status === 'RETRABALHO_OPERADOR') &&
            (isOperador || isGestor) && (
              <button
                onClick={handleIniciarProducao}
                disabled={actionLoading}
                className="btn"
                style={{
                  padding: '10px 20px',
                  fontSize: '0.9rem',
                  fontWeight: 700,
                  background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                  color: '#ffffff',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: '0 4px 15px rgba(16, 185, 129, 0.35)',
                  cursor: 'pointer',
                  border: 'none',
                }}
              >
                <Play size={16} fill="#ffffff" />
                <span>
                  {actionLoading
                    ? 'Iniciando...'
                    : 'Iniciar Produção'}
                </span>
              </button>
            )}

          {/* 2. BOTÃO FINALIZAR CASO / ENTREGAR DESENHO */}
          {(pedido.status === 'INICIADO' || pedido.status === 'RETRABALHO_OPERADOR') &&
            (isOperador || isGestor) && (
              <button
                onClick={() => setActiveActionTab(activeActionTab === 'FINALIZAR' ? 'NONE' : 'FINALIZAR')}
                disabled={actionLoading}
                className="btn"
                style={{
                  padding: '10px 20px',
                  fontSize: '0.9rem',
                  fontWeight: 700,
                  background:
                    activeActionTab === 'FINALIZAR'
                      ? 'rgba(0, 242, 254, 0.25)'
                      : 'linear-gradient(135deg, #00f2fe 0%, #4facfe 100%)',
                  color: activeActionTab === 'FINALIZAR' ? 'var(--primary-cyan)' : 'var(--text-inverse)',
                  border: activeActionTab === 'FINALIZAR' ? '1px solid var(--primary-cyan)' : 'none',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  boxShadow: '0 4px 15px rgba(0, 242, 254, 0.25)',
                  cursor: 'pointer',
                }}
              >
                <Upload size={16} />
                <span>Finalizar e Entregar Desenho CAD</span>
              </button>
            )}

          {/* 3. BOTÃO APROVAR CASO */}
          {pedido.status === 'EM_APROVACAO' && (isOwnerDentist || isGestor) && (
            <button
              onClick={handleAprovarCaso}
              disabled={actionLoading}
              className="btn"
              style={{
                padding: '10px 20px',
                fontSize: '0.9rem',
                fontWeight: 700,
                background: 'linear-gradient(135deg, #10b981 0%, #059669 100%)',
                color: '#ffffff',
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                boxShadow: '0 4px 15px rgba(16, 185, 129, 0.35)',
                cursor: 'pointer',
                border: 'none',
              }}
            >
              <CheckCircle2 size={18} />
              <span>Aprovar Caso (Concluir)</span>
            </button>
          )}

          {/* 4. BOTÃO RETRABALHO AO OPERADOR (Dentista/Gestor solicita ajuste) */}
          {pedido.status === 'EM_APROVACAO' && (isOwnerDentist || isGestor) && (
            <button
              onClick={() =>
                setActiveActionTab(
                  activeActionTab === 'RETRABALHO_OPERADOR' ? 'NONE' : 'RETRABALHO_OPERADOR'
                )
              }
              disabled={actionLoading}
              className="btn"
              style={{
                padding: '10px 18px',
                fontSize: '0.9rem',
                fontWeight: 600,
                background:
                  activeActionTab === 'RETRABALHO_OPERADOR'
                    ? 'rgba(231, 76, 60, 0.2)'
                    : 'rgba(231, 76, 60, 0.1)',
                border: '1px solid var(--status-rework)',
                color: 'var(--status-rework)',
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                cursor: 'pointer',
              }}
            >
              <RotateCcw size={16} />
              <span>Solicitar Ajuste ao Operador</span>
            </button>
          )}

          {/* 5. BOTÃO RETRABALHO AO CLIENTE (Operador/Gestor solicita novo escaneamento) */}
          {(pedido.status === 'INICIADO' ||
            pedido.status === 'PENDENTE' ||
            pedido.status === 'RETRABALHO_OPERADOR') &&
            (isOperador || isGestor) && (
              <button
                onClick={() =>
                  setActiveActionTab(
                    activeActionTab === 'RETRABALHO_CLIENTE' ? 'NONE' : 'RETRABALHO_CLIENTE'
                  )
                }
                disabled={actionLoading}
                className="btn"
                style={{
                  padding: '10px 18px',
                  fontSize: '0.88rem',
                  fontWeight: 600,
                  background:
                    activeActionTab === 'RETRABALHO_CLIENTE'
                      ? 'rgba(245, 166, 35, 0.2)'
                      : 'rgba(245, 166, 35, 0.08)',
                  border: '1px solid rgba(245, 166, 35, 0.4)',
                  color: 'var(--status-pending)',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '8px',
                  cursor: 'pointer',
                }}
              >
                <AlertTriangle size={16} />
                <span>Pedir Novo Escaneamento (Cliente)</span>
              </button>
            )}

          {/* 6. BOTÃO DESIGNAR / REATRIBUIR OPERADOR (Gestor) */}
          {isGestor && pedido.status !== 'FINALIZADO' && pedido.status !== 'CANCELADO' && (
            <button
              onClick={() =>
                setActiveActionTab(activeActionTab === 'ATRIBUIR' ? 'NONE' : 'ATRIBUIR')
              }
              disabled={actionLoading}
              className="btn btn-secondary"
              style={{
                padding: '10px 16px',
                fontSize: '0.85rem',
                borderRadius: '8px',
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
              }}
            >
              <UserCog size={16} />
              <span>{pedido.operador ? 'Reatribuir Operador' : 'Designar Operador'}</span>
            </button>
          )}

          {/* 7. BOTÃO EDITAR PEDIDO (Dentista / Gestor) */}
          {(pedido.status === 'PENDENTE' || pedido.status === 'RETRABALHO_CLIENTE') &&
            (isOwnerDentist || isGestor) && (
              <button
                onClick={() => navigate(`/pedidos/${pedido.id}/editar`)}
                className="btn btn-secondary"
                style={{
                  padding: '10px 16px',
                  fontSize: '0.85rem',
                  borderRadius: '8px',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                }}
              >
                <Edit3 size={15} />
                <span>Editar Dados Clínicos / Anexos</span>
              </button>
            )}
        </div>

        {/* ------------------- FORMULÁRIOS EXPANSÍVEIS DE AÇÕES ------------------- */}

        {/* FORMULÁRIO: FINALIZAR DESENHO CAD */}
        {activeActionTab === 'FINALIZAR' && (
          <form
            onSubmit={handleFinalizarCaso}
            className="animate-fade-in"
            style={{
              marginTop: '8px',
              padding: '16px 20px',
              background: 'rgba(0, 242, 254, 0.04)',
              border: '1px solid rgba(0, 242, 254, 0.25)',
              borderRadius: '8px',
              display: 'flex',
              flexDirection: 'column',
              gap: '14px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <FileCheck size={18} color="var(--primary-cyan)" />
              <strong style={{ color: 'var(--primary-cyan)', fontSize: '0.95rem' }}>
                Entregar Arquivo Final do CAD
              </strong>
            </div>
            <p style={{ fontSize: '0.85rem', color: 'var(--text-muted)', margin: 0 }}>
              Selecione o arquivo de desenho finalizado (.STL, .PLY ou .OBJ) para envio ao dentista solicitante.
            </p>

            <div style={{ display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
              <input
                type="file"
                required
                className="form-control"
                style={{ flex: 1, minWidth: '240px', padding: '8px 12px', fontSize: '0.85rem' }}
                onChange={(e) => setEntregavelFile(e.target.files ? e.target.files[0] : null)}
              />
              <button
                type="submit"
                disabled={actionLoading || !entregavelFile}
                className="btn btn-primary"
                style={{ padding: '8px 18px', fontSize: '0.88rem', fontWeight: 700 }}
              >
                <Upload size={16} />
                <span>{actionLoading ? 'Enviando...' : 'Confirmar e Enviar para Aprovação'}</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveActionTab('NONE')}
                className="btn btn-secondary"
                style={{ padding: '8px 14px', fontSize: '0.85rem' }}
              >
                Cancelar
              </button>
            </div>
          </form>
        )}

        {/* FORMULÁRIO: RETRABALHO AO OPERADOR (Dentista para Cadista) */}
        {activeActionTab === 'RETRABALHO_OPERADOR' && (
          <form
            onSubmit={handleSolicitarRetrabalhoOperador}
            className="animate-fade-in"
            style={{
              marginTop: '8px',
              padding: '16px 20px',
              background: 'rgba(231, 76, 60, 0.05)',
              border: '1px solid rgba(231, 76, 60, 0.3)',
              borderRadius: '8px',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertCircle size={18} color="var(--status-rework)" />
              <strong style={{ color: 'var(--status-rework)', fontSize: '0.95rem' }}>
                Solicitar Ajuste no Desenho CAD ao Operador
              </strong>
            </div>
            <textarea
              required
              rows={3}
              placeholder="Descreva detalhadamente o ajuste anatômico, estético ou oclusal necessário..."
              className="form-control"
              style={{ fontSize: '0.88rem' }}
              value={motivoRework}
              onChange={(e) => setMotivoRework(e.target.value)}
            />
            <div style={{ display: 'flex', gap: '10px', alignSelf: 'flex-start' }}>
              <button
                type="submit"
                disabled={actionLoading || !motivoRework.trim()}
                className="btn btn-danger"
                style={{ padding: '8px 18px', fontSize: '0.88rem', fontWeight: 600 }}
              >
                <span>{actionLoading ? 'Enviando...' : 'Enviar Solicitação de Retrabalho'}</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveActionTab('NONE')}
                className="btn btn-secondary"
                style={{ padding: '8px 14px', fontSize: '0.85rem' }}
              >
                Cancelar
              </button>
            </div>
          </form>
        )}

        {/* FORMULÁRIO: RETRABALHO AO CLIENTE (Operador para Dentista) */}
        {activeActionTab === 'RETRABALHO_CLIENTE' && (
          <form
            onSubmit={handleSolicitarRetrabalhoCliente}
            className="animate-fade-in"
            style={{
              marginTop: '8px',
              padding: '16px 20px',
              background: 'rgba(245, 166, 35, 0.05)',
              border: '1px solid rgba(245, 166, 35, 0.35)',
              borderRadius: '8px',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <AlertTriangle size={18} color="var(--status-pending)" />
              <strong style={{ color: 'var(--status-pending)', fontSize: '0.95rem' }}>
                Solicitar Novo Escaneamento ou Ajuste ao Dentista
              </strong>
            </div>
            <textarea
              required
              rows={3}
              placeholder="Descreva a inconformidade (ex: linha de término distorcida, modelo sem oclusão, falta de preparo)..."
              className="form-control"
              style={{ fontSize: '0.88rem' }}
              value={motivoRework}
              onChange={(e) => setMotivoRework(e.target.value)}
            />
            <div style={{ display: 'flex', gap: '10px', alignSelf: 'flex-start' }}>
              <button
                type="submit"
                disabled={actionLoading || !motivoRework.trim()}
                className="btn"
                style={{
                  padding: '8px 18px',
                  fontSize: '0.88rem',
                  fontWeight: 600,
                  background: 'linear-gradient(135deg, #f5a623 0%, #d97706 100%)',
                  color: '#ffffff',
                  borderRadius: '6px',
                  border: 'none',
                }}
              >
                <span>{actionLoading ? 'Enviando...' : 'Enviar Pedido ao Dentista'}</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveActionTab('NONE')}
                className="btn btn-secondary"
                style={{ padding: '8px 14px', fontSize: '0.85rem' }}
              >
                Cancelar
              </button>
            </div>
          </form>
        )}

        {/* FORMULÁRIO: ATRIBUIR OPERADOR (Gestor) */}
        {activeActionTab === 'ATRIBUIR' && (
          <div
            className="animate-fade-in"
            style={{
              marginTop: '8px',
              padding: '16px 20px',
              background: 'rgba(79, 172, 254, 0.05)',
              border: '1px solid rgba(79, 172, 254, 0.3)',
              borderRadius: '8px',
              display: 'flex',
              flexDirection: 'column',
              gap: '12px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '8px' }}>
              <UserCog size={18} color="var(--primary-blue)" />
              <strong style={{ color: 'var(--primary-blue)', fontSize: '0.95rem' }}>
                Designar Profissional Responsável
              </strong>
            </div>
            <div style={{ display: 'flex', gap: '12px', alignItems: 'center', flexWrap: 'wrap' }}>
              <select
                className="form-control"
                style={{ flex: 1, minWidth: '220px', fontSize: '0.85rem' }}
                value={selectedOperador}
                onChange={(e) => setSelectedOperador(e.target.value)}
              >
                <option value="">Selecione um operador...</option>
                {operadores.map((op) => (
                  <option key={op.id} value={op.id}>
                    {op.first_name || op.username} ({op.username})
                  </option>
                ))}
              </select>
              <button
                type="button"
                onClick={handleAtribuirOperador}
                disabled={actionLoading || !selectedOperador}
                className="btn btn-primary"
                style={{ padding: '8px 18px', fontSize: '0.88rem', fontWeight: 600 }}
              >
                <span>{actionLoading ? 'Salvando...' : 'Confirmar Atribuição'}</span>
              </button>
              <button
                type="button"
                onClick={() => setActiveActionTab('NONE')}
                className="btn btn-secondary"
                style={{ padding: '8px 14px', fontSize: '0.85rem' }}
              >
                Cancelar
              </button>
            </div>
          </div>
        )}

        {/* Mensagem de Concluído */}
        {pedido.status === 'FINALIZADO' && (
          <div
            style={{
              padding: '12px 16px',
              background: 'rgba(46, 204, 113, 0.1)',
              border: '1px solid rgba(46, 204, 113, 0.3)',
              borderRadius: '8px',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              flexWrap: 'wrap',
              gap: '10px',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', color: 'var(--status-completed)' }}>
              <CheckCircle size={20} />
              <span style={{ fontWeight: 600, fontSize: '0.95rem' }}>
                Este caso foi aprovado e concluído com sucesso!
              </span>
            </div>
            {pedido.arquivo_entregavel && (
              <a
                href={resolveMediaUrl(pedido.arquivo_entregavel)}
                target="_blank"
                rel="noopener noreferrer"
                className="btn"
                style={{
                  padding: '6px 14px',
                  fontSize: '0.82rem',
                  fontWeight: 700,
                  background: 'var(--status-completed)',
                  color: '#ffffff',
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  borderRadius: '6px',
                  textDecoration: 'none',
                }}
              >
                <Download size={14} />
                <span>Baixar Projeto CAD</span>
              </a>
            )}
          </div>
        )}
      </div>

      {/* Grid de Detalhes Clínicos e Arquivos */}
      <div
        style={{
          display: 'grid',
          gridTemplateColumns: 'repeat(auto-fit, minmax(320px, 1fr))',
          gap: '24px',
        }}
      >
        {/* Card: Dados Clínicos */}
        <div
          className="glass-card"
          style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '18px' }}
        >
          <h2 style={{ fontSize: '1.2rem', color: 'var(--primary-cyan)', margin: 0, fontWeight: 700 }}>
            Dados Clínicos do Pedido
          </h2>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  textTransform: 'uppercase',
                }}
              >
                Paciente
              </span>
              <p style={{ fontWeight: 600, marginTop: '2px', fontSize: '0.95rem' }}>
                {pedido.nome_paciente} ({pedido.sexo === 'M' ? 'Masc' : 'Fem'})
              </p>
            </div>
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  textTransform: 'uppercase',
                }}
              >
                Dentista Responsável
              </span>
              <p style={{ fontWeight: 600, marginTop: '2px', fontSize: '0.95rem' }}>
                {pedido.dentista_nome}
              </p>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  textTransform: 'uppercase',
                }}
              >
                Tipo de Serviço
              </span>
              <p style={{ fontWeight: 600, marginTop: '2px', fontSize: '0.95rem' }}>
                {pedido.tipo_servico}
              </p>
            </div>
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  textTransform: 'uppercase',
                }}
              >
                Cor Selecionada
              </span>
              <p
                style={{
                  fontWeight: 700,
                  color: 'var(--primary-cyan)',
                  marginTop: '2px',
                  fontSize: '0.95rem',
                }}
              >
                {pedido.cor || 'Não especificada'}
              </p>
            </div>
          </div>

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  textTransform: 'uppercase',
                }}
              >
                Prazo Estimado
              </span>
              <p
                style={{
                  fontWeight: 600,
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  marginTop: '2px',
                  fontSize: '0.95rem',
                }}
              >
                <Calendar size={14} color="var(--text-muted)" />
                {pedido.prazo_ajustado || pedido.prazo_original
                  ? new Date(pedido.prazo_ajustado || pedido.prazo_original || '').toLocaleDateString(
                      'pt-BR'
                    )
                  : 'Não agendado'}
              </p>
            </div>
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--text-muted)',
                  textTransform: 'uppercase',
                }}
              >
                Operador CAD
              </span>
              <p
                style={{
                  fontWeight: 600,
                  marginTop: '2px',
                  fontSize: '0.95rem',
                  color: pedido.operador_nome ? 'var(--text-main)' : 'var(--status-pending)',
                }}
              >
                {pedido.operador_nome || 'Aguardando atribuição'}
              </p>
            </div>
          </div>

          <div>
            <span
              style={{
                fontSize: '0.72rem',
                fontWeight: 600,
                color: 'var(--text-muted)',
                textTransform: 'uppercase',
              }}
            >
              Dentes Selecionados
            </span>
            <div style={{ display: 'flex', gap: '6px', flexWrap: 'wrap', marginTop: '6px' }}>
              {selectedTeeth.length === 0 ? (
                <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>Geral / Sem dente mapeado</span>
              ) : (
                selectedTeeth.map((tooth) => (
                  <span
                    key={tooth}
                    style={{
                      padding: '4px 10px',
                      borderRadius: 'var(--radius-sm)',
                      background: 'rgba(0, 242, 254, 0.12)',
                      color: 'var(--primary-cyan)',
                      fontWeight: 700,
                      fontSize: '0.88rem',
                      border: '1px solid rgba(0, 242, 254, 0.2)',
                    }}
                  >
                    {tooth}
                  </span>
                ))
              )}
            </div>
          </div>

          {componentesImplanteList.length > 0 && (
            <div>
              <span
                style={{
                  fontSize: '0.72rem',
                  fontWeight: 600,
                  color: 'var(--accent-purple)',
                  textTransform: 'uppercase',
                }}
              >
                Componentes de Implante
              </span>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '6px' }}>
                {componentesImplanteList.map((comp, idx) => (
                  <div
                    key={idx}
                    style={{
                      padding: '10px 14px',
                      background: 'rgba(255, 255, 255, 0.03)',
                      borderRadius: '8px',
                      border: '1px solid var(--border-color)',
                      display: 'flex',
                      flexDirection: 'column',
                      gap: '4px',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px', flexWrap: 'wrap' }}>
                      <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Dentes:</span>
                      {comp.dentes && comp.dentes.length > 0 ? (
                        comp.dentes.map((t) => (
                          <span
                            key={t}
                            style={{
                              padding: '2px 7px',
                              background: 'rgba(0, 242, 254, 0.15)',
                              color: 'var(--primary-cyan)',
                              borderRadius: '4px',
                              fontSize: '0.78rem',
                              fontWeight: 700,
                            }}
                          >
                            {t}
                          </span>
                        ))
                      ) : (
                        <span style={{ fontSize: '0.78rem', color: 'var(--text-muted)' }}>Geral</span>
                      )}
                    </div>
                    <div style={{ fontSize: '0.85rem', color: 'var(--text-main)', fontWeight: 500 }}>
                      <span style={{ color: 'var(--text-muted)', marginRight: '6px' }}>
                        Plataforma / Modelo:
                      </span>
                      <strong style={{ color: 'var(--primary-cyan)' }}>
                        {comp.marcaModelo || 'Não especificado'}
                      </strong>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div>
            <span
              style={{
                fontSize: '0.72rem',
                fontWeight: 600,
                color: 'var(--text-muted)',
                textTransform: 'uppercase',
              }}
            >
              Observações Clínicas
            </span>
            <p
              style={{
                color: 'var(--text-muted)',
                fontSize: '0.9rem',
                marginTop: '4px',
                whiteSpace: 'pre-wrap',
                background: 'rgba(255, 255, 255, 0.02)',
                padding: '10px 12px',
                borderRadius: '6px',
                border: '1px solid rgba(255, 255, 255, 0.05)',
              }}
            >
              {pedido.observacoes || 'Nenhuma observação informada.'}
            </p>
          </div>
        </div>

        {/* Card: Arquivos do Caso (Escaneamentos e Projeto Final) */}
        <div
          className="glass-card"
          style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px' }}
        >
          <h2 style={{ fontSize: '1.2rem', color: 'var(--accent-purple)', margin: 0, fontWeight: 700 }}>
            Arquivos e Entregáveis
          </h2>

          {/* Modelos do Escaneamento Inicial */}
          <div>
            <span
              style={{
                fontSize: '0.72rem',
                fontWeight: 600,
                color: 'var(--text-muted)',
                textTransform: 'uppercase',
              }}
            >
              Modelos do Escaneamento Clínico
            </span>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', marginTop: '8px' }}>
              {pedido.anexos.length === 0 ? (
                <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                  Nenhum arquivo 3D anexado.
                </span>
              ) : (
                pedido.anexos.map((anexo) => (
                  <div
                    key={anexo.id}
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      background: 'rgba(255, 255, 255, 0.02)',
                      border: '1px solid var(--border-color)',
                      borderRadius: 'var(--radius-sm)',
                      padding: '10px 14px',
                    }}
                  >
                    <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                      <FileText size={18} color="var(--primary-blue)" />
                      <div style={{ display: 'flex', flexDirection: 'column' }}>
                        <span style={{ fontSize: '0.85rem', fontWeight: 600 }}>{anexo.descricao}</span>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)' }}>
                          Enviado em {new Date(anexo.uploaded_at).toLocaleDateString('pt-BR')}
                        </span>
                      </div>
                    </div>
                    <a
                      href={resolveMediaUrl(anexo.arquivo)}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="btn btn-secondary"
                      style={{ padding: '4px 10px', fontSize: '0.8rem', display: 'flex', alignItems: 'center', gap: '4px' }}
                    >
                      <Download size={13} /> <span>Baixar</span>
                    </a>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* Desenho Final do CAD */}
          <div>
            <span
              style={{
                fontSize: '0.72rem',
                fontWeight: 600,
                color: 'var(--text-muted)',
                textTransform: 'uppercase',
              }}
            >
              Desenho CAD Finalizado
            </span>
            <div style={{ marginTop: '8px' }}>
              {pedido.arquivo_entregavel ? (
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    background: 'rgba(46, 204, 113, 0.06)',
                    border: '1px solid rgba(46, 204, 113, 0.25)',
                    borderRadius: 'var(--radius-sm)',
                    padding: '12px 16px',
                  }}
                >
                  <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                    <CheckCircle size={20} color="var(--status-completed)" />
                    <div style={{ display: 'flex', flexDirection: 'column' }}>
                      <span style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--status-completed)' }}>
                        Arquivo CAD Pronto
                      </span>
                      <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)' }}>
                        Modelagem 3D disponível para download
                      </span>
                    </div>
                  </div>
                  <a
                    href={resolveMediaUrl(pedido.arquivo_entregavel)}
                    target="_blank"
                    rel="noopener noreferrer"
                    className="btn btn-primary"
                    style={{
                      padding: '6px 14px',
                      fontSize: '0.85rem',
                      background: 'var(--status-completed)',
                      boxShadow: 'none',
                    }}
                  >
                    <Download size={14} /> <span>Download STL</span>
                  </a>
                </div>
              ) : (
                <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
                  Nenhum desenho entregue pelo laboratório até o momento.
                </span>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Linha do Tempo e Histórico do Pedido */}
      <div className="glass-card" style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '18px' }}>
        <h2 style={{ fontSize: '1.2rem', color: 'var(--accent-purple)', margin: 0, fontWeight: 700 }}>
          Histórico e Linha do Tempo de Atualizações
        </h2>
        <div
          style={{
            display: 'flex',
            flexDirection: 'column',
            gap: '14px',
            position: 'relative',
            paddingLeft: '20px',
            borderLeft: '2px solid rgba(255,255,255,0.1)',
          }}
        >
          {historico.length === 0 ? (
            <span style={{ color: 'var(--text-muted)', fontSize: '0.85rem' }}>
              Nenhum evento registrado ainda.
            </span>
          ) : (
            historico.map((evento) => {
              const isCreation =
                evento.status_anterior === null ||
                (evento.detalhes_alteracao && evento.detalhes_alteracao.includes('Estado Inicial'));

              let cleanDetails = evento.detalhes_alteracao || '';
              if (cleanDetails) {
                cleanDetails = cleanDetails.replace(/\{[^{}]*\}/g, (match) => {
                  try {
                    const p = JSON.parse(match);
                    return Object.entries(p)
                      .map(([k, v]) => `Dente ${k}: ${v}`)
                      .join(', ');
                  } catch {
                    return match;
                  }
                });
              }

              return (
                <div key={evento.id} style={{ position: 'relative' }}>
                  <div
                    style={{
                      position: 'absolute',
                      left: '-26px',
                      top: '5px',
                      width: '10px',
                      height: '10px',
                      borderRadius: '50%',
                      background: 'var(--primary-cyan)',
                      border: '2px solid #111',
                    }}
                  ></div>
                  <div style={{ display: 'flex', flexDirection: 'column' }}>
                    <span style={{ fontSize: '0.9rem', fontWeight: 600, color: 'var(--text-main)' }}>
                      {isCreation ? 'Caso Criado (Cadastro Inicial)' : getStatusLabel(evento.status_novo)}
                    </span>
                    <span style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                      Por {evento.usuario_nome || 'Sistema'} em{' '}
                      {new Date(evento.data_transicao).toLocaleString('pt-BR')}
                    </span>

                    {cleanDetails && (
                      <div
                        style={{
                          marginTop: '6px',
                          fontSize: '0.82rem',
                          color: 'var(--primary-cyan)',
                          background: 'rgba(0, 242, 254, 0.03)',
                          padding: '8px 12px',
                          borderRadius: '6px',
                          border: '1px solid rgba(0, 242, 254, 0.12)',
                          whiteSpace: 'pre-wrap',
                          lineHeight: '1.5',
                        }}
                      >
                        {cleanDetails}
                      </div>
                    )}

                    {evento.motivo_retrabalho && (
                      <div
                        style={{
                          marginTop: '8px',
                          padding: '10px',
                          background: 'rgba(231,76,60,0.1)',
                          borderRadius: '6px',
                          borderLeft: '3px solid var(--status-rework)',
                          color: '#fca5a5',
                          fontSize: '0.85rem',
                        }}
                      >
                        <strong>Motivo registrado:</strong> "{evento.motivo_retrabalho}"
                      </div>
                    )}
                  </div>
                </div>
              );
            })
          )}
        </div>
      </div>
    </div>
  );
};

export default DetalhesPedido;
