import { useCallback, useEffect, useState } from 'react';
import api from './api';
import { apiError, type Order } from './orders';

export type SearchFilters = Record<string, string>;
export interface DentistOption {
  dentista_id: number;
  dentista__first_name: string;
  dentista__username: string;
}
interface SearchResult {
  pageLoaded: number;
  filterLoaded: string;
  scopeLoaded: string;
  count: number;
  results: Order[];
  next: string | null;
  previous: string | null;
  resumo: {
    acompanhamento: number;
    producao: number;
    todos: number;
    aguardando_cliente: number;
    respostas_urgentes: number;
    em_aprovacao: number;
  };
  dentistas: DentistOption[];
}
export function useOrderSearch(
  scope: 'acompanhamento' | 'todos' | 'producao',
  filters: SearchFilters,
  page: number,
  enabled = true
) {
  const [data, setData] = useState<SearchResult | null>(null);
  const [loading, setLoading] = useState(enabled);
  const [error, setError] = useState('');
  const [version, setVersion] = useState(0);
  const queryKey = JSON.stringify(filters);
  const refresh = useCallback(() => setVersion((v) => v + 1), []);
  useEffect(() => {
    if (!enabled) return;
    const controller = new AbortController();
    setLoading(true);
    setError('');
    const timer = setTimeout(async () => {
      const values = JSON.parse(queryKey) as SearchFilters;
      const params = Object.fromEntries(Object.entries(values).filter(([, value]) => value !== ''));
      try {
        const response = await api.get<SearchResult>('/pedidos/consulta/', {
          params: { ...params, escopo: scope, pagina: page },
          signal: controller.signal,
        });
        if (!controller.signal.aborted) setData({...response.data,pageLoaded:page,filterLoaded:queryKey,scopeLoaded:scope});
      } catch (err) {
        if (!controller.signal.aborted)
          setError(apiError(err, 'Não foi possível consultar os pedidos. Tente novamente.'));
      } finally {
        if (!controller.signal.aborted) setLoading(false);
      }
    }, 250);
    return () => {
      clearTimeout(timer);
      controller.abort();
    };
  }, [scope, queryKey, page, enabled, version]);
  return { data, loading, error, refresh };
}
