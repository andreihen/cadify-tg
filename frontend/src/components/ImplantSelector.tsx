import { useEffect, useState } from 'react';

type Group = { dentes: number[]; marcaModelo: string };
export default function ImplantSelector({
  teeth,
  groups,
  excluded,
  onGroups,
  onExcluded,
}: {
  teeth: number[];
  groups: Group[];
  excluded: number[];
  onGroups: (groups: Group[]) => void;
  onExcluded: (teeth: number[]) => void;
}) {
  const [mode, setMode] = useState(
    groups.filter((g) => g.dentes.length).length > 1 ||
      groups.some(
        (g) =>
          g.marcaModelo.trim() &&
          g.dentes.length > 0 &&
          g.dentes.length !== teeth.filter((t) => !excluded.includes(t)).length
      )
      ? 'groups'
      : 'all'
  );
  const eligible = teeth.filter((t) => !excluded.includes(t));
  const model = groups[0]?.marcaModelo || '';
  const eligibleKey = eligible.join(',');
  useEffect(() => {
    const values = eligibleKey ? eligibleKey.split(',').map(Number) : [];
    if (mode === 'all' && (groups.length !== 1 || groups[0].dentes.join(',') !== eligibleKey))
      onGroups([{ dentes: values, marcaModelo: groups[0]?.marcaModelo || '' }]);
  }, [eligibleKey, mode, groups, onGroups]);
  const applyMode = (next: string) => {
    setMode(next);
    if (next === 'all') onGroups([{ dentes: eligible, marcaModelo: model }]);
  };
  const toggleExcluded = (tooth: number) => {
    const next = excluded.includes(tooth)
      ? excluded.filter((t) => t !== tooth)
      : [...excluded, tooth];
    onExcluded(next);
    if (mode === 'all')
      onGroups([{ dentes: teeth.filter((t) => !next.includes(t)), marcaModelo: model }]);
    else onGroups(groups.map((g) => ({ ...g, dentes: g.dentes.filter((t) => !next.includes(t)) })));
  };
  const unassigned = eligible.filter((t) => !groups.some((g) => g.dentes.includes(t)));
  return (
    <section className="implant-selector">
      <h3>Componentes de implante</h3>
      <p>Marque quais elementos possuem implante e agrupe os que usam o mesmo componente.</p>
      <fieldset>
        <legend>Elementos com implante</legend>
        <div className="implant-teeth">
          {teeth.map((t) => (
            <button
              type="button"
              key={t}
              className={!excluded.includes(t) ? 'implant-chip selected' : 'implant-chip'}
              aria-pressed={!excluded.includes(t)}
              onClick={() => toggleExcluded(t)}
            >
              {t} · {excluded.includes(t) ? 'Sem implante' : 'Com implante'}
            </button>
          ))}
        </div>
      </fieldset>
      <div className="segmented-options" aria-label="Agrupamento dos componentes">
        <button type="button" aria-pressed={mode === 'all'} onClick={() => applyMode('all')}>
          Mesmo componente para todos ({eligible.length})
        </button>
        <button type="button" aria-pressed={mode === 'groups'} onClick={() => applyMode('groups')}>
          Definir por grupos
        </button>
      </div>
      {mode === 'all' ? (
        eligible.length > 0 && (
          <label>
            Marca e modelo dos {eligible.length} implantes
            <input
              className="form-control"
              value={model}
              onChange={(e) => onGroups([{ dentes: eligible, marcaModelo: e.target.value }])}
              placeholder="Ex.: marca, conexão e diâmetro"
              required
            />
          </label>
        )
      ) : (
        <div className="workspace-stack">
          {groups.map((g, index) => (
            <fieldset key={index}>
              <legend>
                Grupo {index + 1} · {g.dentes.length} elemento(s)
              </legend>
              <div className="implant-teeth">
                {eligible.map((t) => (
                  <button
                    type="button"
                    key={t}
                    className={g.dentes.includes(t) ? 'implant-chip selected' : 'implant-chip'}
                    aria-pressed={g.dentes.includes(t)}
                    onClick={() =>
                      onGroups(
                        groups.map((item, i) => ({
                          ...item,
                          dentes:
                            i === index
                              ? item.dentes.includes(t)
                                ? item.dentes.filter((d) => d !== t)
                                : [...item.dentes, t]
                              : item.dentes.filter((d) => d !== t),
                        }))
                      )
                    }
                  >
                    {t}
                  </button>
                ))}
              </div>
              <label>
                Marca e modelo
                <input
                  className="form-control"
                  value={g.marcaModelo}
                  required={g.dentes.length > 0}
                  onChange={(e) =>
                    onGroups(
                      groups.map((item, i) =>
                        i === index ? { ...item, marcaModelo: e.target.value } : item
                      )
                    )
                  }
                />
              </label>
              <button
                className="text-button"
                type="button"
                onClick={() => onGroups(groups.filter((_, i) => i !== index))}
              >
                Remover grupo
              </button>
            </fieldset>
          ))}
          <button
            type="button"
            className="btn btn-secondary"
            onClick={() => onGroups([...groups, { dentes: [], marcaModelo: '' }])}
          >
            Adicionar grupo
          </button>
          {unassigned.length > 0 && (
            <div className="notice">
              <p>Sem grupo: {unassigned.join(', ')}.</p>
              <button
                type="button"
                className="text-button"
                onClick={() => onExcluded([...excluded, ...unassigned])}
              >
                Marcar esses elementos como sem implante
              </button>
            </div>
          )}
        </div>
      )}
      {!eligible.length && (
        <p className="muted">Todos os elementos foram marcados como sem implante.</p>
      )}
    </section>
  );
}
