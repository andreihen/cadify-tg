import { useCallback, useEffect, useState } from 'react';
import api from './api';

export interface Order {
  id: number;
  nome_paciente: string;
  nome_doutor?: string;
  os_cliente?: string;
  codigo?: string;
  pendencia_cliente?: string | null;
  dentista: number;
  dentista_nome: string;
  operador: number | null;
  operador_nome: string | null;
  tipo_servico: string;
  status: string;
  urgente: boolean;
  data_criacao: string;
  data_inicio?: string|null;
  data_finalizacao?: string|null;
  data_conclusao: string | null;
  valor_total?: string | null;
  prazo_original: string | null;
  prazo_ajustado: string | null;
  updated_at: string;
  dentes: string;
  cor: string | null;
  observacoes: string | null;
  anexos: { id: number; arquivo: string; descricao: string }[];
}

export const statusLabels: Record<string, string> = {
  PENDENTE: 'Pendente',
  INICIADO: 'Em produção',
  RETRABALHO_OPERADOR: 'Ajuste do laboratório',
  RETRABALHO_CLIENTE: 'Retrabalho pendente',
  EM_APROVACAO: 'Aguardando gestor',
  FINALIZADO: 'Finalizado',
  CANCELADO: 'Cancelado',
};
export const isActive = (order: Order) => !['FINALIZADO', 'CANCELADO'].includes(order.status);
export const deadline = (order: Order) => order.prazo_ajustado || order.prazo_original;
export const dateLabel = (date?: string | null) =>
  date
    ? new Date(date).toLocaleString('pt-BR', { dateStyle: 'short', timeStyle: 'short' })
    : 'Sem prazo';
export const localDateKey = (date = new Date()) =>
  `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
export const apiError = (error: unknown, fallback: string): string => {
  const data = (error as { response?: { data?: Record<string, unknown> } }).response?.data;
  if (!data) return fallback;
  return Object.values(data).flat().map(String).join(' ') || fallback;
};

export function useOrders() {
  const [orders, setOrders] = useState<Order[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const refresh = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setOrders((await api.get<Order[]>('/pedidos/')).data);
    } catch {
      setError('Não foi possível carregar os pedidos. Tente novamente.');
    } finally {
      setLoading(false);
    }
  }, []);
  useEffect(() => {
    void refresh();
  }, [refresh]);
  return { orders, loading, error, refresh };
}
