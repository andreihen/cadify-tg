import { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { CalendarOff, ChevronLeft, ChevronRight, Clock3 } from 'lucide-react';
import api from '../services/api';
import { deadline, isActive, localDateKey, type Order } from '../services/orders';

interface Exception {
  data: string;
  trabalha: boolean;
  descricao: string;
}

export default function ServiceCalendar({
  orders = [],
  focusDate,
}: {
  orders?: Order[];
  focusDate?: string | null;
}) {
  const navigate = useNavigate();
  const [month, setMonth] = useState(() => new Date(focusDate || Date.now()));
  const [selected, setSelected] = useState(() => localDateKey(new Date(focusDate || Date.now())));
  const [exceptions, setExceptions] = useState<Exception[]>([]);
  const [error, setError] = useState('');
  const loadExceptions = () => {
    setError('');
    api
      .get<Exception[]>('/dia-excecao/')
      .then((r) => setExceptions(r.data))
      .catch(() => setError('Calendário de expediente indisponível.'));
  };
  useEffect(loadExceptions, []);
  const first = new Date(month.getFullYear(), month.getMonth(), 1);
  const count = new Date(month.getFullYear(), month.getMonth() + 1, 0).getDate();
  const days = Array.from(
    { length: Math.ceil((first.getDay() + count) / 7) * 7 },
    (_, index) => new Date(month.getFullYear(), month.getMonth(), index - first.getDay() + 1)
  );
  const deliveries = orders.filter((o) => isActive(o) && deadline(o));
  const selectedOrders = deliveries.filter(
    (o) => localDateKey(new Date(deadline(o)!)) === selected
  );
  const exception = exceptions.find((e) => e.data === selected);
  const selectedDate = new Date(`${selected}T12:00:00`);
  const selectedWorking = exception
    ? exception.trabalha
    : selectedDate.getDay() !== 0 && selectedDate.getDay() !== 6;
  const selectedStatus = !selectedWorking
    ? 'Sem expediente'
    : exception
      ? 'Expediente extra'
      : 'Expediente normal';
  const selectedDescription =
    exception?.descricao?.trim() ||
    (exception
      ? !selectedWorking
        ? 'Folga ou fechamento programado.'
        : 'Dia de trabalho adicional.'
      : !selectedWorking
        ? 'Descanso de fim de semana.'
        : 'Expediente habitual.');
  return (
    <section className="workspace-card service-calendar" aria-label="Calendário de entregas">
      <div className="section-line">
        <h2>Calendário de entregas</h2>
        <button
          className="btn btn-secondary"
          onClick={() => {
            setMonth(new Date());
            setSelected(localDateKey());
          }}
        >
          Hoje
        </button>
      </div>
      <div className="calendar-month">
        <button
          className="icon-button"
          aria-label="Mês anterior"
          onClick={() => setMonth(new Date(month.getFullYear(), month.getMonth() - 1, 1))}
        >
          <ChevronLeft size={18} />
        </button>
        <strong>{month.toLocaleDateString('pt-BR', { month: 'long', year: 'numeric' })}</strong>
        <button
          className="icon-button"
          aria-label="Próximo mês"
          onClick={() => setMonth(new Date(month.getFullYear(), month.getMonth() + 1, 1))}
        >
          <ChevronRight size={18} />
        </button>
      </div>
      <div className="calendar-grid">
        {['Dom', 'Seg', 'Ter', 'Qua', 'Qui', 'Sex', 'Sáb'].map((d) => (
          <span className="calendar-weekday" key={d}>
            {d}
          </span>
        ))}
        {days.map((d) => {
          const key = localDateKey(d);
          const ex = exceptions.find((e) => e.data === key);
          const working = ex ? ex.trabalha : d.getDay() !== 0 && d.getDay() !== 6;
          const dayStatus = !working
            ? 'Sem expediente'
            : ex
              ? 'Expediente extra'
              : 'Expediente normal';
          const description = ex?.descricao?.trim();
          const due = deliveries.filter((o) => localDateKey(new Date(deadline(o)!)) === key).length;
          const dayLabel = `${d.toLocaleDateString('pt-BR')}, ${dayStatus}${description ? `: ${description}` : ''}, ${due} ${due === 1 ? 'entrega prevista' : 'entregas previstas'}`;
          return (
            <button
              key={key}
              disabled={!working && !ex}
              aria-pressed={selected === key}
              aria-label={dayLabel}
              aria-current={localDateKey() === key ? 'date' : undefined}
              title={dayLabel}
              className={`calendar-cell ${d.getMonth() !== month.getMonth() ? 'other-month' : ''} ${!working ? (ex ? 'nonworking' : 'weekend-rest') : ex ? 'extra-working' : ''} ${selected === key ? 'selected' : ''} ${localDateKey() === key ? 'today' : ''}`}
              onClick={() => setSelected(key)}
            >
              <span className="calendar-day-number">{d.getDate()}</span>
              {!working && ex && (
                <span className="calendar-day-marker" aria-hidden="true">
                  Fechado
                </span>
              )}
              {working && ex && (
                <span className="calendar-day-marker" aria-hidden="true">
                  Extra
                </span>
              )}
              {due > 0 && <small aria-hidden="true">{due}</small>}
            </button>
          );
        })}
      </div>
      <ul className="calendar-legend" aria-label="Legenda do calendário">
        <li>
          <span className="calendar-key calendar-key-closed" aria-hidden="true" />
          Sem expediente
        </li>
        <li>
          <span className="calendar-key calendar-key-extra" aria-hidden="true">
            +
          </span>
          Expediente extra
        </li>
        <li>
          <span className="calendar-key-delivery" aria-hidden="true">
            ●
          </span>
          Entregas previstas
        </li>
      </ul>
      {error && (
        <p role="alert" className="notice error">
          {error}{' '}
          <button className="text-button" onClick={loadExceptions}>
            Tentar novamente
          </button>
        </p>
      )}
      <div className="calendar-agenda">
        <h3>
          {new Date(`${selected}T12:00:00`).toLocaleDateString('pt-BR', {
            day: 'numeric',
            month: 'long',
          })}
        </h3>
        {(selectedWorking || exception) && (
          <div
            className={`calendar-day-summary ${!selectedWorking ? 'calendar-day-summary-closed' : exception ? 'calendar-day-summary-extra' : ''}`}
          >
            {!selectedWorking ? (
              <CalendarOff size={17} aria-hidden="true" />
            ) : (
              <Clock3 size={17} aria-hidden="true" />
            )}
            <div>
              <strong>{selectedStatus}</strong>
              <p>{selectedDescription}</p>
            </div>
          </div>
        )}
        {selectedOrders.length === 0 ? (
          <p className="muted">Nenhuma entrega prevista neste dia.</p>
        ) : (
          selectedOrders.map((o) => (
            <button className="agenda-item" key={o.id} onClick={() => navigate(`/pedidos/${o.id}`)}>
              <span>
                #{o.id} · {o.nome_paciente}
              </span>
              <small>
                {new Date(deadline(o)!).toLocaleTimeString('pt-BR', {
                  hour: '2-digit',
                  minute: '2-digit',
                })}
              </small>
            </button>
          ))
        )}
      </div>
    </section>
  );
}
