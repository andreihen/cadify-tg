import ImplantSelector from '../components/ImplantSelector';
import React, { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import api from '../services/api';
import PageHeader from '../components/PageHeader';
import { ArrowLeft, Upload, Trash, AlertCircle, FilePlus, Eye, EyeOff, Save } from 'lucide-react';

interface ServicoDB {
  id: number;
  nome: string;
  valor: string;
  ativo: boolean;
  tipo: 'ELEMENTO' | 'ARCADA' | 'BOCA';
  requer_implante?: boolean;
}

const NovoPedido: React.FC = () => {
  const navigate = useNavigate();
  const { id } = useParams<{ id: string }>();
  const isEditMode = !!id;

  const [servicosDB, setServicosDB] = useState<ServicoDB[]>([]);
  const [tiposRegistrados, setTiposRegistrados] = useState<Record<string, ServicoDB['tipo']>>({});
  const [implantesRegistrados, setImplantesRegistrados] = useState<number[]>([]);
  const [diasExcecao, setDiasExcecao] = useState<
    { id: number; data: string; trabalha: boolean; descricao: string }[]
  >([]);
  const [nomePaciente, setNomePaciente] = useState('');
  const [osCliente, setOsCliente] = useState('');
  const [sexo, setSexo] = useState<'M' | 'F'>('M');
  const [tipoServico, setTipoServico] = useState('');
  const [scope, setScope] = useState<'ELEMENTO' | 'ARCADA' | 'BOCA'>('ELEMENTO');
  const [observacoes, setObservacoes] = useState('');
  const [cor, setCor] = useState('');
  const [idade, setIdade] = useState('');
  const [nomeDoutor, setNomeDoutor] = useState('');
  const [hoverArch, setHoverArch] = useState<string | null>(null);
  const [quote, setQuote] = useState<any>(null);
  const [confirmedPayload, setConfirmedPayload] = useState('');
  const [urgente, setUrgente] = useState(false);
  const [config, setConfig] = useState<{
    inicio_expediente: string;
    fim_expediente: string;
  } | null>(null);
  const [estimatedDeadline, setEstimatedDeadline] = useState<Date | null>(null);
  const [componentesImplante, setComponentesImplante] = useState<
    { dentes: number[]; marcaModelo: string }[]
  >([{ dentes: [], marcaModelo: '' }]);
  const [implantTeethSemComponente, setImplantTeethSemComponente] = useState<number[]>([]);
  const [removeExistingId, setRemoveExistingId] = useState<number | null>(null);
  const [existingFiles, setExistingFiles] = useState<any[]>([]);
  const [pedidoVersion, setPedidoVersion] = useState<string | null>(null);

  useEffect(() => {
    if (isEditMode) {
      const fetchPedido = async () => {
        try {
          setLoading(true);
          const response = await api.get(`/pedidos/${id}/`);
          const p = response.data;

          if (p.status !== 'PENDENTE' && p.status !== 'RETRABALHO_CLIENTE') {
            setError('Não é permitido editar pedidos em produção ou finalizados.');
            setTimeout(() => navigate(`/pedidos/${id}`), 3000);
            return;
          }

          setNomePaciente(p.nome_paciente);
          setNomeDoutor(p.nome_doutor || '');
          setOsCliente(p.os_cliente || '');
          setSexo(p.sexo);
          setIdade(p.idade_paciente == null ? '' : String(p.idade_paciente));
          setObservacoes(p.observacoes || '');
          setCor(p.cor || '');
          setUrgente(p.urgente);
          setTiposRegistrados(
            Object.fromEntries(
              (p.itens || []).map((item: { servico: string; abrangencia: ServicoDB['tipo'] }) => [
                item.servico,
                item.abrangencia,
              ])
            )
          );
          setImplantTeethSemComponente(p.dentes_sem_implante || []);
          setImplantesRegistrados(p.dentes_sem_implante || []);
          setPedidoVersion(p.updated_at);

          if (p.elementos) {
            try {
              const parsed = JSON.parse(p.elementos);
              const normalized: Record<number, string[]> = {};
              Object.entries(parsed).forEach(([key, val]) => {
                const toothNum = Number(key);
                if (Array.isArray(val)) {
                  normalized[toothNum] = val;
                } else if (typeof val === 'string') {
                  normalized[toothNum] = [val];
                } else {
                  normalized[toothNum] = [];
                }
              });
              const upperTeeth = [18, 17, 16, 15, 14, 13, 12, 11, 21, 22, 23, 24, 25, 26, 27, 28];
              const lowerTeeth = [48, 47, 46, 45, 44, 43, 42, 41, 31, 32, 33, 34, 35, 36, 37, 38];
              for (const item of p.itens || []) {
                const targets =
                  item.abrangencia === 'BOCA'
                    ? [...upperTeeth, ...lowerTeeth]
                    : item.abrangencia === 'ARCADA'
                      ? item.alvos.flatMap((a: string) =>
                          a === 'SUPERIOR' ? upperTeeth : lowerTeeth
                        )
                      : item.alvos.map(Number);
                for (const t of targets)
                  normalized[t] = [...new Set([...(normalized[t] || []), item.servico])];
              }
              setElementsMap(normalized);
              const firstService = Object.values(normalized).flat().find(Boolean);
              if (firstService) setTipoServico(firstService);
            } catch (e) {
              console.error(e);
            }
          }
          if (p.componentes_implante) {
            try {
              const parsedComp = JSON.parse(p.componentes_implante);
              setComponentesImplante(parsedComp);
              setImplantesRegistrados([
                ...(p.dentes_sem_implante || []),
                ...parsedComp.flatMap((c: { dentes: number[] }) => c.dentes),
              ]);

              // Reconstrói quais dentes foram marcados como "Sem implante"
              if (p.elementos) {
                const parsedElem = JSON.parse(p.elementos);
                const allImplant = Object.entries(parsedElem)
                  .filter(([_, services]) => {
                    const sList = Array.isArray(services) ? services : [String(services)];
                    return sList.some((s) => String(s).includes('Sobre Implante'));
                  })
                  .map(([num]) => Number(num));

                const compTeeth = new Set<number>();
                parsedComp.forEach((c: any) => c.dentes?.forEach((d: number) => compTeeth.add(d)));

                const excluded = allImplant.filter((t) => !compTeeth.has(t));
                void excluded;
              }
            } catch (e) {
              console.error(e);
            }
          }
          if (p.anexos) {
            setExistingFiles(p.anexos.filter((a: any) => a.origem === 'CLIENTE' && !a.retirado_em));
          }
        } catch (err: any) {
          console.error(err);
          setError('Erro ao carregar detalhes do caso para edição.');
        } finally {
          setLoading(false);
        }
      };
      fetchPedido();
    }
  }, [id, isEditMode, navigate]);

  React.useEffect(() => {
    const fetchConfigAndServicos = async () => {
      try {
        const [configRes, servicosRes, excecaoRes] = await Promise.all([
          api.get('/pedidos/configuracao/'),
          api.get('/servicos/?ativo=true'),
          api.get('/dia-excecao/'),
        ]);
        setConfig(configRes.data);
        setServicosDB(servicosRes.data);
        setDiasExcecao(excecaoRes.data || []);
      } catch (e) {
        console.error('Falha ao buscar configurações, serviços ou exceções:', e);
      }
    };
    fetchConfigAndServicos();
  }, []);

  React.useEffect(() => {
    if (!isEditMode || !tipoServico) return;
    const current = servicosDB.find((s) => s.nome === tipoServico);
    if (current && current.tipo !== scope) setScope(current.tipo);
  }, [isEditMode, tipoServico, servicosDB, scope]);

  React.useEffect(() => {
    if (!config) return;

    const calculateDeadline = () => {
      const now = new Date();

      const [startH, startM] = config.inicio_expediente.split(':').map(Number);
      const [endH, endM] = config.fim_expediente.split(':').map(Number);

      const isDayOff = (date: Date) => {
        const year = date.getFullYear();
        const month = String(date.getMonth() + 1).padStart(2, '0');
        const day = String(date.getDate()).padStart(2, '0');
        const dateStr = `${year}-${month}-${day}`;

        // Checar se há uma exceção cadastrada para este dia
        const exc = diasExcecao.find((e) => e.data === dateStr);
        if (exc) {
          // Se "trabalha" for falso, o dia é folga
          return !exc.trabalha;
        }

        // Se não houver exceção, regra padrão: fim de semana é folga
        const weekday = date.getDay();
        return weekday === 0 || weekday === 6;
      };

      const adjustToBusinessHours = (date: Date) => {
        let current = new Date(date);
        while (true) {
          if (isDayOff(current)) {
            current.setDate(current.getDate() + 1);
            current.setHours(startH, startM, 0, 0);
            continue;
          }

          const curH = current.getHours();
          const curM = current.getMinutes();
          const curTime = curH + curM / 60;
          const startTimeVal = startH + startM / 60;
          const endTimeVal = endH + endM / 60;

          if (curTime < startTimeVal) {
            current.setHours(startH, startM, 0, 0);
            break;
          } else if (curTime >= endTimeVal) {
            current.setDate(current.getDate() + 1);
            current.setHours(startH, startM, 0, 0);
            continue;
          } else {
            break;
          }
        }
        return current;
      };

      let d = adjustToBusinessHours(now);

      const workdayHours = endH + endM / 60 - (startH + startM / 60);
      const hoursToAdd = workdayHours > 0 ? workdayHours : 10;

      let remainingMs = hoursToAdd * 60 * 60 * 1000;

      while (remainingMs > 0) {
        d = adjustToBusinessHours(d);

        const dEnd = new Date(d);
        dEnd.setHours(endH, endM, 0, 0);

        const msAvailableToday = dEnd.getTime() - d.getTime();

        if (msAvailableToday >= remainingMs) {
          d = new Date(d.getTime() + remainingMs);
          remainingMs = 0;
        } else {
          remainingMs -= msAvailableToday;
          d.setDate(d.getDate() + 1);
          d.setHours(startH, startM, 0, 0);
        }
      }

      setEstimatedDeadline(d);
    };

    calculateDeadline();
    const timer = setInterval(calculateDeadline, 60000);
    return () => clearInterval(timer);
  }, [config, diasExcecao]);

  // Odontogram selection (Map tooth -> services[])
  const [elementsMap, setElementsMap] = useState<Record<number, string[]>>({});

  // File Upload
  const [files, setFiles] = useState<File[]>([]);
  const [savedInfo, setSavedInfo] = useState<any>(null);
  const [savedPedidoId, setSavedPedidoId] = useState<number | null>(null);
  const [submissionIssue, setSubmissionIssue] = useState<string | null>(null);
  const createdPedidoIdRef = React.useRef<number | null>(null);

  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(isEditMode);

  const upperTeeth = [18, 17, 16, 15, 14, 13, 12, 11, 21, 22, 23, 24, 25, 26, 27, 28];
  const lowerTeeth = [48, 47, 46, 45, 44, 43, 42, 41, 31, 32, 33, 34, 35, 36, 37, 38];

  const [showCisos, setShowCisos] = useState(false);
  const handleToggleCisos = () => {
    const nextVal = !showCisos;
    setShowCisos(nextVal);

    const newMap = { ...elementsMap };
    const cisos = [18, 28, 38, 48];
    let changed = false;

    if (nextVal) {
      // CISOS ESTÃO SENDO EXIBIDOS (nextVal === true):
      // Restaura apenas serviços de Boca Inteira ou Arcada Inteira
      // se os demais dentes estiverem com esses serviços marcados.

      const bocaServices = servicosDB.filter((s) => s.tipo === 'BOCA').map((s) => s.nome);
      const arcadaServices = servicosDB.filter((s) => s.tipo === 'ARCADA').map((s) => s.nome);

      // 1. Boca Inteira
      const nonCisoTeeth = [...upperTeeth, ...lowerTeeth].filter((t) => !cisos.includes(t));
      bocaServices.forEach((bocaService) => {
        const hasService = nonCisoTeeth.some((t) => (newMap[t] || []).includes(bocaService));
        if (hasService) {
          cisos.forEach((num) => {
            const current = newMap[num] || [];
            if (!current.includes(bocaService)) {
              newMap[num] = [...current, bocaService];
              changed = true;
            }
          });
        }
      });

      // 2. Arcada Inteira no arco superior (18, 28)
      const upperNonCisos = upperTeeth.filter((t) => !cisos.includes(t));
      arcadaServices.forEach((arcadaService) => {
        const hasUpperService = upperNonCisos.some((t) =>
          (newMap[t] || []).includes(arcadaService)
        );
        if (hasUpperService) {
          [18, 28].forEach((num) => {
            const current = newMap[num] || [];
            if (!current.includes(arcadaService)) {
              newMap[num] = [...current, arcadaService];
              changed = true;
            }
          });
        }
      });

      // 3. Arcada Inteira no arco inferior (38, 48)
      const lowerNonCisos = lowerTeeth.filter((t) => !cisos.includes(t));
      arcadaServices.forEach((arcadaService) => {
        const hasLowerService = lowerNonCisos.some((t) =>
          (newMap[t] || []).includes(arcadaService)
        );
        if (hasLowerService) {
          [38, 48].forEach((num) => {
            const current = newMap[num] || [];
            if (!current.includes(arcadaService)) {
              newMap[num] = [...current, arcadaService];
              changed = true;
            }
          });
        }
      });

      // Qualquer outro serviço individual (marcado elemento por elemento) NÃO é restaurado.
    } else {
      // CISOS ESTÃO SENDO OCULTADOS (nextVal === false):
      // Todo o serviço vinculado a esses dentes some completamente.
      cisos.forEach((num) => {
        if (newMap[num]) {
          delete newMap[num];
          changed = true;
        }
      });
    }

    if (changed) {
      setElementsMap(newMap);
    }
  };
  const displayedUpperTeeth = showCisos
    ? upperTeeth
    : upperTeeth.filter((t) => t !== 18 && t !== 28);
  const displayedLowerTeeth = showCisos
    ? lowerTeeth
    : lowerTeeth.filter((t) => t !== 48 && t !== 38);
  const anteriorTeeth = [13, 12, 11, 21, 22, 23, 43, 42, 41, 31, 32, 33];

  const upperFront6 = [13, 12, 11, 21, 22, 23];
  const lowerFront6 = [43, 42, 41, 31, 32, 33];
  const upperMolars = [18, 17, 16, 15, 14, 24, 25, 26, 27, 28].filter(
    (t) => showCisos || (t !== 18 && t !== 28)
  );
  const lowerMolars = [48, 47, 46, 45, 44, 34, 35, 36, 37, 38].filter(
    (t) => showCisos || (t !== 48 && t !== 38)
  );

  const selectGroup = (teethList: number[]) => {
    if (!tipoServico) {
      setError(
        'Selecione primeiro o "Tipo de Serviço" ativo no painel inferior antes de usar os atalhos de seleção.'
      );
      window.scrollTo({ top: 0, behavior: 'smooth' });
      setTimeout(() => setError(null), 3500);
      return;
    }
    const newMap = { ...elementsMap };
    teethList.forEach((num) => {
      const currentServices = newMap[num] || [];
      if (!currentServices.includes(tipoServico)) {
        newMap[num] = [...currentServices, tipoServico];
      }
    });
    setElementsMap(newMap);
  };

  const clearAllSelection = () => {
    setElementsMap({});
    setComponentesImplante([{ dentes: [], marcaModelo: '' }]);
  };

  const getServiceColor = (serviceName: string) => {
    const defaultColors: Record<string, string> = {
      'Coroa Sobre Implante': '#e74c3c',
      'Coroa Sobre Preparo': '#e67e22',
      'Copping Sobre Preparo': '#f1c40f',
      'Copping Sobre Implante': '#f39c12',
      'Inlay/Onlay Sobre Preparo': '#1abc9c',
      'Protocolo Sobre Implante': '#2ecc71',
      'Enceramento Para Diagnóstico': '#3498db',
      'Provisório Oco': '#9b59b6',
      Modelo: '#34495e',
      'Placa Para Bruxismo': '#95a5a6',
    };
    if (defaultColors[serviceName]) return defaultColors[serviceName];

    // Hash determinístico para novos serviços
    let hash = 0;
    for (let i = 0; i < serviceName.length; i++) {
      hash = serviceName.charCodeAt(i) + ((hash << 5) - hash);
    }
    const hue = Math.abs(hash) % 360;
    return `hsl(${hue}, 70%, 55%)`;
  };

  const removeServiceFromAll = (serviceToRemove: string) => {
    const newMap = { ...elementsMap };
    Object.keys(newMap).forEach((toothStr) => {
      const num = Number(toothStr);
      newMap[num] = newMap[num].filter((s) => s !== serviceToRemove);
      if (newMap[num].length === 0) delete newMap[num];
    });
    setElementsMap(newMap);
  };

  const removeServiceFromTooth = (serviceToRemove: string, toothNum: number) => {
    const newMap = { ...elementsMap };
    if (newMap[toothNum]) {
      newMap[toothNum] = newMap[toothNum].filter((s) => s !== serviceToRemove);
      if (newMap[toothNum].length === 0) delete newMap[toothNum];
      setElementsMap(newMap);
    }
  };

  const toggleTooth = (num: number) => {
    if (!tipoServico) {
      setError(
        'Selecione primeiro o "Tipo de Serviço" ativo no painel inferior antes de clicar no dente.'
      );
      window.scrollTo({ top: 0, behavior: 'smooth' });
      setTimeout(() => setError(null), 3500);
      return;
    }

    const servicoObj = servicosDB.find((s) => s.nome === tipoServico);
    const isBoca = servicoObj?.tipo === 'BOCA';
    const isArcada = servicoObj?.tipo === 'ARCADA';

    const currentServices = elementsMap[num] || [];
    const newMap = { ...elementsMap };

    // Se o dente já tem o serviço selecionado no pincel
    if (currentServices.includes(tipoServico)) {
      if (isBoca) {
        const allDisplayedTeeth = [...displayedUpperTeeth, ...displayedLowerTeeth];
        allDisplayedTeeth.forEach((t) => {
          if (newMap[t]) {
            newMap[t] = newMap[t].filter((s) => s !== tipoServico);
            if (newMap[t].length === 0) delete newMap[t];
          }
        });
        setElementsMap(newMap);
        return;
      }

      if (isArcada) {
        const arch = displayedUpperTeeth.includes(num) ? displayedUpperTeeth : displayedLowerTeeth;
        arch.forEach((t) => {
          if (newMap[t]) {
            newMap[t] = newMap[t].filter((s) => s !== tipoServico);
            if (newMap[t].length === 0) delete newMap[t];
          }
        });
        setElementsMap(newMap);
        return;
      }

      // Default: remove apenas de 1 dente
      const filtered = currentServices.filter((s) => s !== tipoServico);
      if (filtered.length === 0) delete newMap[num];
      else newMap[num] = filtered;

      setElementsMap(newMap);
      return;
    }

    // Lógica de adição
    if (isBoca) {
      const allDisplayedTeeth = [...displayedUpperTeeth, ...displayedLowerTeeth];
      allDisplayedTeeth.forEach((t) => {
        const current = newMap[t] || [];
        if (!current.includes(tipoServico)) {
          newMap[t] = [...current, tipoServico];
        }
      });
      setElementsMap(newMap);
      return;
    }

    if (isArcada) {
      const arch = displayedUpperTeeth.includes(num) ? displayedUpperTeeth : displayedLowerTeeth;
      arch.forEach((t) => {
        const current = newMap[t] || [];
        if (!current.includes(tipoServico)) {
          newMap[t] = [...current, tipoServico];
        }
      });
      setElementsMap(newMap);
      return;
    }

    // Adição normal para 1 dente
    newMap[num] = [...currentServices, tipoServico];
    setElementsMap(newMap);
  };

  const implantTeeth = React.useMemo(
    () =>
      Object.entries(elementsMap)
        .filter(([num, services]) =>
          services?.some((serviceName) => {
            const servico = servicosDB.find((item) => item.nome === serviceName);
            return servico?.requer_implante ??
              (serviceName.includes('Sobre Implante') || implantesRegistrados.includes(Number(num)));
          })
        )
        .map(([num]) => Number(num)),
    [elementsMap, servicosDB, implantesRegistrados]
  );

  const tipoDoServico = (nome: string) =>
    tiposRegistrados[nome] ?? servicosDB.find((s) => s.nome === nome)?.tipo ?? 'ELEMENTO';

  const hasImplantService = implantTeeth.length > 0;
  const implantTeethRequired = implantTeeth.filter((t) => !implantTeethSemComponente.includes(t));
  const missingImplantTeeth = implantTeethRequired.filter(
    (t) => !componentesImplante.some((c) => c.dentes.includes(t))
  );
  const missingImplantModels = componentesImplante.some(
    (c) => c.dentes.length > 0 && !c.marcaModelo.trim()
  );
  const patientHint = !nomePaciente.trim()
    ? 'Informe o nome do paciente.'
    : idade === '' || !Number.isInteger(Number(idade)) || Number(idade) < 0
      ? 'Informe a idade do paciente.'
      : Object.keys(elementsMap).length === 0
        ? 'Selecione um serviço e marque ao menos um dente.'
        : null;
  const clinicalHint =
    missingImplantTeeth.length > 0
      ? `Especifique os componentes dos dentes ${missingImplantTeeth.join(', ')}.`
      : missingImplantModels
        ? 'Informe a marca e o modelo dos componentes selecionados.'
        : files.length === 0 && existingFiles.length === 0
          ? 'Anexe ao menos um arquivo clínico.'
          : null;

  const currentServObj = servicosDB.find((s) => s.nome === tipoServico);
  const isGlobalOrArcada = currentServObj
    ? currentServObj.tipo === 'ARCADA' || currentServObj.tipo === 'BOCA'
    : false;

  // Cleanup lost teeth from the component list if they are deselected
  React.useEffect(() => {
    setImplantTeethSemComponente((prev) => {
      const filtered = prev.filter((t) => implantTeeth.includes(t));
      if (filtered.length === prev.length) return prev;
      return filtered;
    });

    setComponentesImplante((prev) => {
      let changed = false;
      const valid = prev.map((c) => {
        const filtered = c.dentes.filter(
          (t) => implantTeeth.includes(t) && !implantTeethSemComponente.includes(t)
        );
        if (filtered.length !== c.dentes.length) changed = true;
        return { ...c, dentes: filtered };
      });
      if (!changed) return prev;
      const filteredValid = valid.filter((c) => c.dentes.length > 0 || c.marcaModelo.trim() !== '');
      return filteredValid.length > 0 ? filteredValid : [{ dentes: [], marcaModelo: '' }];
    });
  }, [implantTeeth, implantTeethSemComponente]);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files) {
      const selectedFiles = Array.from(e.target.files);
      const invalidFile = selectedFiles.find(
        (file) => !/\.(stl|ply|obj|zip|pdf|jpe?g|png)$/i.test(file.name)
      );
      if (invalidFile) {
        setError(
          `O arquivo ${invalidFile.name} não tem um formato aceito. Use STL, PLY, OBJ, ZIP, PDF, JPG ou PNG.`
        );
        e.target.value = '';
        return;
      }
      setError(null);
      setFiles([...files, ...selectedFiles]);
    }
  };

  const removeFile = (index: number) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (loading) return;
    setError(null);

    if (idade === '' || !Number.isInteger(Number(idade)) || Number(idade) < 0) {
      setError('Informe a idade do paciente.');
      return;
    }
    if (!nomePaciente.trim()) {
      setError('Informe o nome do paciente antes de enviar.');
      window.scrollTo(0, 0);
      return;
    }

    const selectedTeeth = Object.keys(elementsMap).map(Number);
    if (selectedTeeth.length === 0) {
      setError('Por favor, selecione o serviço e carimbe em pelo menos um dente no odontograma.');
      window.scrollTo(0, 0);
      return;
    }

    if (files.length === 0 && existingFiles.length === 0) {
      setError('Anexe pelo menos um arquivo clínico antes de enviar.');
      window.scrollTo(0, 0);
      return;
    }

    if (hasImplantService) {
      const unmappedTeeth = implantTeethRequired.filter(
        (t) => !componentesImplante.some((c) => c.dentes.includes(t))
      );
      if (unmappedTeeth.length > 0) {
        setError(
          `Ainda faltam componentes para os dentes sobre implante: ${unmappedTeeth.join(', ')}`
        );
        window.scrollTo({ top: 0, behavior: 'smooth' });
        return;
      }

      const temVazio = componentesImplante.some(
        (c) => c.dentes.length > 0 && !c.marcaModelo.trim()
      );
      if (temVazio) {
        setError(
          'Por favor, preencha a marca/modelo de todos os componentes de implante selecionados.'
        );
        window.scrollTo({ top: 0, behavior: 'smooth' });
        return;
      }
    }

    setLoading(true);

    try {
      const dentesString = selectedTeeth.sort((a, b) => a - b).join(', ');

      const allSelectedServices = new Set<string>();
      Object.values(elementsMap).forEach((services) => {
        services.forEach((s) => allSelectedServices.add(s));
      });

      let tipoServicoSummary = Array.from(allSelectedServices).join(', ');
      if (tipoServicoSummary.length === 0) {
        tipoServicoSummary = 'Nenhum serviço especificado';
      }

      const groups: Record<string, string[]> = {};
      Object.entries(elementsMap).forEach(([tooth, names]) =>
        names.forEach((name) => (groups[name] ||= []).push(tooth))
      );
      const itens = Object.entries(groups).map(([servico, teeth]) => {
        const tipo = tipoDoServico(servico);
        return {
          servico,
          alvos:
            tipo === 'BOCA'
              ? []
              : tipo === 'ARCADA'
                ? [...new Set(teeth.map((t) => (Number(t) < 30 ? 'SUPERIOR' : 'INFERIOR')))]
                : teeth,
        };
      });
      const pedidoData = {
        itens_solicitados: itens,
        nome_paciente: nomePaciente,
        dentes_sem_implante: implantTeethSemComponente,
        os_cliente: osCliente.trim(),
        idade_paciente: idade === '' ? null : Number(idade),
        nome_doutor: nomeDoutor.trim(),
        sexo: sexo,
        tipo_servico: tipoServicoSummary,
        componentes_implante: hasImplantService
          ? JSON.stringify(componentesImplante.filter((c) => c.dentes.length > 0))
          : null,
        observacoes: observacoes,
        cor: cor.trim(),
        dentes: dentesString,

        urgente: urgente,
      };

      if (confirmedPayload !== JSON.stringify(pedidoData)) {
        const response = await api.post(
          `/pedidos/orcamento/${isEditMode ? `?pedido=${id}` : ''}`,
          pedidoData
        );
        setQuote(response.data);
        setConfirmedPayload(JSON.stringify(pedidoData));
        setLoading(false);
        document
          .querySelector('[aria-label="Confirmação de prazo e preço"]')
          ?.scrollIntoView({ behavior: 'smooth' });
        return;
      }
      // 2. Post or Patch Pedido
      let pedidoId: number | null = id ? Number(id) : createdPedidoIdRef.current;
      if (isEditMode) {
        const payload = {
          ...pedidoData,
          valor_confirmado: quote?.normal,
          updated_at: pedidoVersion,
        };
        const response = await api.patch(`/pedidos/${id}/`, payload);
        pedidoId = response.data.id;
        setSavedInfo(response.data);
      } else if (pedidoId === null) {
        const response = await api.post('/pedidos/', {
          ...pedidoData,
          valor_confirmado: quote?.normal,
        });
        pedidoId = response.data.id;
        setSavedInfo(response.data);
        createdPedidoIdRef.current = pedidoId;
      }

      // 3. Upload files
      for (const file of files) {
        const formData = new FormData();
        formData.append('arquivo', file);
        formData.append(
          'descricao',
          /\.(stl|ply|obj)$/i.test(file.name) ? 'Modelo 3D' : 'Anexo Clínico'
        );

        await api.post(`/pedidos/${pedidoId}/upload_anexo/`, formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });
      }

      setSavedPedidoId(pedidoId);
      setSubmissionIssue(null);
      window.scrollTo(0, 0);
    } catch (err: any) {
      setConfirmedPayload('');
      console.error(err);
      if (!isEditMode && createdPedidoIdRef.current !== null) {
        setSavedPedidoId(createdPedidoIdRef.current);
        setSubmissionIssue(
          'O pedido foi criado, mas um anexo não foi enviado. Abra o pedido para completar os arquivos.'
        );
        window.scrollTo(0, 0);
        return;
      }
      let errorMsg = 'Erro ao salvar pedido. Por favor, revise os campos.';
      if (err.response?.data) {
        if (typeof err.response.data === 'string') {
          errorMsg = err.response.data;
        } else if (err.response.data.error) {
          errorMsg = err.response.data.error;
        } else if (err.response.data.detail) {
          errorMsg = err.response.data.detail;
        } else if (typeof err.response.data === 'object') {
          const fieldErrors = Object.entries(err.response.data)
            .map(([field, msgs]) => `${field}: ${Array.isArray(msgs) ? msgs.join(' ') : msgs}`)
            .join(' | ');
          if (fieldErrors) errorMsg = fieldErrors;
        }
      }
      setError(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  if (isEditMode && loading && pedidoVersion === null) {
    return (
      <p className="notice" role="status">
        Carregando os dados da solicitação...
      </p>
    );
  }

  if (savedPedidoId !== null) {
    return (
      <div className="order-flow">
        <section className="order-result" aria-live="polite">
          <span className="eyebrow">
            {submissionIssue
              ? 'Envio incompleto'
              : isEditMode
                ? 'Alterações salvas'
                : 'Solicitação enviada'}
          </span>
          <h1>
            {submissionIssue
              ? `Pedido #${savedInfo?.codigo || savedPedidoId} criado`
              : isEditMode
                ? `Pedido #${savedInfo?.codigo || savedPedidoId} atualizado`
                : `Pedido #${savedInfo?.codigo || savedPedidoId} enviado`}
          </h1>
          <p>
            {submissionIssue ||
              (isEditMode
                ? 'As alterações foram registradas. Confira o caso e acompanhe o próximo andamento.'
                : 'Seu pedido já pode ser acompanhado. O laboratório dará continuidade ao fluxo do caso.')}
          </p>
          {savedInfo && (
            <p>
              Entrega prevista:{' '}
              {new Date(savedInfo.prazo_ajustado || savedInfo.prazo_original).toLocaleString(
                'pt-BR'
              )}{' '}
              ·{' '}
              {savedInfo.valor_total == null
                ? 'Valor a conferir'
                : Number(savedInfo.valor_total).toLocaleString('pt-BR', {
                    style: 'currency',
                    currency: 'BRL',
                  })}
              {savedInfo.urgente ? ' · Prioritário' : ''}
            </p>
          )}
          {savedInfo?.status==='RETRABALHO_CLIENTE'&&<p className="notice">As alterações foram salvas. A ID continua aguardando sua resposta: abra o pedido e use Atender solicitação para informar o que foi corrigido e liberá-lo para a fila.</p>}
          <div className="order-result-actions">
            <button
              type="button"
              className="btn btn-primary"
              onClick={() => navigate(`/pedidos/${savedPedidoId}`)}
            >
              Ver pedido #{savedInfo?.codigo || savedPedidoId}
            </button>
            {submissionIssue ? (
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => navigate(`/pedidos/${savedPedidoId}/editar`)}
              >
                Completar anexos
              </button>
            ) : (
              <button
                type="button"
                className="btn btn-secondary"
                onClick={() => navigate('/inicio')}
              >
                Voltar ao início
              </button>
            )}
          </div>
        </section>
      </div>
    );
  }

  return (
    <div className="order-flow">
      <PageHeader
        title={isEditMode ? 'Editar solicitação' : 'Solicitar serviço'}
        leading={
          <button
            onClick={() => navigate('/dashboard')}
            className="btn btn-secondary"
            aria-label="Voltar ao painel"
          >
            <ArrowLeft size={18} />
          </button>
        }
      />

      <p className="muted">
        Preencha os dados, selecione os serviços e anexe os arquivos nesta mesma tela.
      </p>

      {error && (
        <div
          style={{
            display: 'flex',
            alignItems: 'center',
            gap: '10px',
            background: 'rgba(231, 76, 60, 0.1)',
            border: '1px solid var(--status-rework)',
            borderRadius: 'var(--radius-sm)',
            padding: '16px',
            color: 'var(--status-rework)',
          }}
        >
          <AlertCircle size={20} />
          <span>{error}</span>
        </div>
      )}

      {quote && (
        <section
          className="workspace-card workspace-stack"
          aria-label="Confirmação de prazo e preço"
        >
          <h2>Confira sua solicitação</h2>
          <p>
            Valor:{' '}
            {quote.normal == null
              ? 'A conferir'
              : Number(quote.normal).toLocaleString('pt-BR', {
                  style: 'currency',
                  currency: 'BRL',
                })}{' '}
            · Previsão: {new Date(quote.prazo_normal).toLocaleString('pt-BR')}
          </p>
          <p>{urgente ? 'Urgente · prioridade na fila' : 'Prioridade normal'}</p>
          <button
            className="btn btn-primary"
            disabled={loading}
            onClick={() => {
              (document.getElementById('order-submit-form') as HTMLFormElement)?.requestSubmit();
            }}
          >
            Confirmar e enviar
          </button>
        </section>
      )}
      <form id="order-submit-form" onSubmit={handleSubmit} className="order-step-form">
        <>
          <section className="glass-card order-patient-card" aria-labelledby="order-patient-title">
            <h2 id="order-patient-title">Paciente</h2>
            <div className="order-patient-fields">
              <label className="form-group">
                <span className="form-label">Nome do paciente</span>
                <input
                  type="text"
                  required
                  className="form-control"
                  placeholder="Ex: Maria de Oliveira"
                  value={nomePaciente}
                  onChange={(e) => setNomePaciente(e.target.value)}
                />
              </label>
              <label className="form-group">
                <span className="form-label">Nome do doutor</span>
                <input
                  className="form-control"
                  maxLength={150}
                  value={nomeDoutor}
                  onChange={(e) => setNomeDoutor(e.target.value)}
                  placeholder="Doutor responsável pelo caso"
                />
              </label>
              <label className="form-group">
                <span className="form-label">Idade do paciente *</span>
                <input
                  type="number"
                  required
                  min="0"
                  max="32767"
                  className="form-control"
                  value={idade}
                  onChange={(e) => setIdade(e.target.value)}
                />
              </label>
              <label className="form-group">
                <span className="form-label">OS Cliente (opcional)</span>
                <input
                  className="form-control"
                  maxLength={100}
                  placeholder="Referência do pedido na sua clínica"
                  value={osCliente}
                  onChange={(e) => setOsCliente(e.target.value)}
                />
              </label>
              <fieldset className="order-sex-field">
                <legend className="form-label">Sexo do paciente</legend>
                <label>
                  <input
                    type="radio"
                    name="sexo"
                    checked={sexo === 'M'}
                    onChange={() => setSexo('M')}
                  />{' '}
                  Masculino
                </label>
                <label>
                  <input
                    type="radio"
                    name="sexo"
                    checked={sexo === 'F'}
                    onChange={() => setSexo('F')}
                  />{' '}
                  Feminino
                </label>
              </fieldset>
            </div>
          </section>

          <label className="urgency-choice">
            <input
              type="checkbox"
              checked={urgente}
              onChange={(e) => {
                setUrgente(e.target.checked);
                setConfirmedPayload('');
              }}
            />
            <span>
              <strong>Serviço urgente</strong>
              <small>Prioridade na fila, sem alterar o preço ou o prazo previsto.</small>
            </span>
          </label>

          {/* Odontograma Visual Container com Layout de 2 Colunas */}
          <div className="order-workspace">
            {/* Coluna Esquerda: Painel de Controles & Pincel de Serviços */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
              {/* Card do Pincel de Serviços */}
              <div
                className="glass-card"
                style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '14px' }}
              >
                <div
                  style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}
                >
                  <h3
                    style={{
                      fontSize: '1rem',
                      fontWeight: 600,
                      color: 'var(--primary-cyan)',
                      margin: 0,
                    }}
                  >
                    Serviço Ativo
                  </h3>
                </div>
                {scope !== 'ELEMENTO' && tipoServico && (
                  <div className="page-header-actions">
                    {scope === 'BOCA' ? (
                      <button
                        type="button"
                        className="btn btn-primary"
                        onClick={() => toggleTooth(11)}
                      >
                        Adicionar / remover boca toda
                      </button>
                    ) : (
                      <>
                        <button
                          type="button"
                          className="btn btn-secondary"
                          onClick={() => toggleTooth(11)}
                        >
                          Arcada Superior
                        </button>
                        <button
                          type="button"
                          className="btn btn-secondary"
                          onClick={() => toggleTooth(31)}
                        >
                          Arcada Inferior
                        </button>
                      </>
                    )}
                  </div>
                )}
                <div
                  className="order-scope-options"
                  role="group"
                  aria-label="Abrangência do serviço"
                >
                  {(
                    [
                      ['ELEMENTO', 'Por dente'],
                      ['ARCADA', 'Por arcada'],
                      ['BOCA', 'Boca toda'],
                    ] as const
                  ).map(([value, label]) => (
                    <button
                      key={value}
                      type="button"
                      className={scope === value ? 'selected' : ''}
                      aria-pressed={scope === value}
                      onClick={() => {
                        setScope(value);
                        setTipoServico('');
                      }}
                    >
                      {label}
                    </button>
                  ))}
                </div>

                <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                  {tipoServico && (
                    <div
                      style={{
                        width: '12px',
                        height: '12px',
                        borderRadius: '50%',
                        background: getServiceColor(tipoServico),
                        flexShrink: 0,
                      }}
                    />
                  )}
                  <select
                    className="form-control"
                    aria-label="Serviço ativo"
                    style={{
                      flex: 1,
                      border: '1px solid var(--primary-cyan)',
                      height: '45px',
                      fontSize: '0.85rem',
                      backgroundColor: '#141b2d',
                      color: 'var(--text-main)',
                    }}
                    value={tipoServico}
                    onChange={(e) => setTipoServico(e.target.value)}
                  >
                    <option
                      value=""
                      disabled
                      hidden
                      style={{ fontStyle: 'italic', backgroundColor: '#141b2d' }}
                    >
                      Selecione o serviço...
                    </option>
                    {servicosDB
                      .filter((s) => s.tipo === scope)
                      .map((s) => (
                        <option key={s.id} value={s.nome}>
                          {s.nome}
                        </option>
                      ))}
                  </select>
                </div>
              </div>

              {/* Card de Controles de Seleção */}
              <div
                className="glass-card"
                style={{
                  padding: '20px',
                  display: scope === 'ELEMENTO' ? 'flex' : 'none',
                  flexDirection: 'column',
                  gap: '16px',
                }}
              >
                <div
                  style={{
                    display: 'flex',
                    justifyContent: 'space-between',
                    alignItems: 'center',
                    flexWrap: 'wrap',
                    gap: '6px',
                    minHeight: '28px',
                  }}
                >
                  <h3
                    style={{
                      fontSize: '1rem',
                      fontWeight: 600,
                      color: 'var(--primary-cyan)',
                      margin: 0,
                    }}
                  >
                    Controles de Seleção
                  </h3>
                  <div
                    style={{ display: 'flex', gap: '6px', alignItems: 'center', minHeight: '26px' }}
                  >
                    {tipoServico &&
                      Object.values(elementsMap).some((services) =>
                        services.includes(tipoServico)
                      ) && (
                        <button
                          type="button"
                          style={{
                            padding: '4px 10px',
                            fontSize: '0.75rem',
                            fontWeight: 600,
                            color: 'var(--status-rework)',
                            border: '1px solid rgba(231, 76, 60, 0.3)',
                            background: 'rgba(231, 76, 60, 0.08)',
                            borderRadius: '12px',
                            cursor: 'pointer',
                            transition: 'all 0.2s',
                          }}
                          onClick={() => removeServiceFromAll(tipoServico)}
                          title={`Limpar dentes marcados com "${tipoServico}"`}
                        >
                          Limpar seleção
                        </button>
                      )}
                  </div>
                </div>

                {/* Dentes Selecionados Badge */}
                <div
                  style={{
                    fontSize: '0.8rem',
                    color: 'var(--text-muted)',
                    display: 'flex',
                    alignItems: 'center',
                    gap: '6px',
                  }}
                >
                  Dentes selecionados:
                  <span
                    style={{
                      background: 'rgba(0, 242, 254, 0.15)',
                      color: 'var(--primary-cyan)',
                      padding: '2px 8px',
                      borderRadius: '10px',
                      fontWeight: 700,
                      fontSize: '0.8rem',
                    }}
                  >
                    {Object.keys(elementsMap).length}
                  </span>
                </div>

                {/* Botões de Atalho em formato Pill Grid */}
                <div
                  style={{
                    display: 'flex',
                    flexDirection: 'column',
                    gap: '8px',
                    opacity: isGlobalOrArcada ? 0.35 : 1,
                    pointerEvents: isGlobalOrArcada ? 'none' : 'auto',
                    transition: 'all 0.2s ease-in-out',
                  }}
                >
                  {/* Linha 1 */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '6px' }}>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 4px',
                        fontSize: '0.75rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup([...displayedUpperTeeth, ...displayedLowerTeeth])}
                    >
                      Boca Toda
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 4px',
                        fontSize: '0.75rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(anteriorTeeth)}
                    >
                      Anteriores (12)
                    </button>
                  </div>

                  {/* Linha 2: Superior */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '6px' }}>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 2px',
                        fontSize: '0.72rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(displayedUpperTeeth)}
                    >
                      Superior
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 2px',
                        fontSize: '0.72rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(upperFront6)}
                    >
                      Sup. Frontal (6)
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 2px',
                        fontSize: '0.72rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(upperMolars)}
                    >
                      Molares Sup.
                    </button>
                  </div>

                  {/* Linha 3: Inferior */}
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '6px' }}>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 2px',
                        fontSize: '0.72rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(displayedLowerTeeth)}
                    >
                      Inferior
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 2px',
                        fontSize: '0.72rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(lowerFront6)}
                    >
                      Inf. Frontal (6)
                    </button>
                    <button
                      type="button"
                      className="btn btn-secondary"
                      disabled={isGlobalOrArcada}
                      style={{
                        padding: '8px 2px',
                        fontSize: '0.72rem',
                        borderRadius: '12px',
                        justifyContent: 'center',
                      }}
                      onClick={() => selectGroup(lowerMolars)}
                    >
                      Molares Inf.
                    </button>
                  </div>
                </div>

                {isGlobalOrArcada && (
                  <span
                    style={{
                      fontSize: '0.72rem',
                      color: 'var(--status-rework)',
                      textAlign: 'center',
                      fontWeight: 500,
                    }}
                  >
                    Atalhos desativados para serviços de Arcada ou Boca.
                  </span>
                )}
              </div>
            </div>

            {/* Coluna Direita: Odontograma Chart */}
            <div
              className="glass-card"
              style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px' }}
            >
              <div
                style={{
                  display: 'flex',
                  justifyContent: 'space-between',
                  alignItems: 'center',
                  flexWrap: 'wrap',
                  gap: '10px',
                }}
              >
                <div>
                  <h2
                    style={{
                      fontSize: '1.25rem',
                      fontWeight: 600,
                      color: 'var(--primary-cyan)',
                      margin: 0,
                    }}
                  >
                    Odontograma Clínico
                  </h2>
                  <p style={{ color: 'var(--text-muted)', fontSize: '0.85rem', margin: '4px 0 0' }}>
                    {scope === 'ELEMENTO'
                      ? 'Clique no dente para selecionar. Utilize os atalhos para grupos de elementos.'
                      : 'Passe sobre um elemento para destacar a abrangência e clique para selecionar.'}
                  </p>
                </div>

                {/* Toggle Cisos */}
                <button
                  type="button"
                  className="btn btn-secondary"
                  style={{
                    padding: '6px 12px',
                    fontSize: '0.8rem',
                    color: showCisos ? 'var(--text-muted)' : 'var(--primary-cyan)',
                    borderColor: showCisos ? 'var(--border-color)' : 'var(--primary-cyan)',
                    background: showCisos ? 'transparent' : 'rgba(0, 242, 254, 0.08)',
                    borderRadius: '12px',
                    cursor: 'pointer',
                  }}
                  onClick={handleToggleCisos}
                  title="Ocultar/Exibir Cisos (18, 28, 38, 48)"
                >
                  {showCisos ? (
                    <EyeOff size={14} style={{ marginRight: '6px' }} />
                  ) : (
                    <Eye size={14} style={{ marginRight: '6px' }} />
                  )}
                  {showCisos ? 'Ocultar Cisos' : 'Exibir Cisos'}
                </button>
              </div>

              {/* Grid dos Dentes */}
              <div
                className="order-odontogram"
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '24px',
                  overflowX: 'auto',
                  padding: '10px 0',
                }}
              >
                {/* Arcada Superior */}
                <div
                  className={`tooth-arch ${scope !== 'ELEMENTO' && hoverArch && (scope === 'BOCA' || hoverArch === 'SUPERIOR') ? 'arch-highlight' : scope !== 'ELEMENTO' && hoverArch ? 'arch-dimmed' : ''}`}
                  onMouseEnter={() => setHoverArch('SUPERIOR')}
                  onMouseLeave={() => setHoverArch(null)}
                  onFocusCapture={() => setHoverArch('SUPERIOR')}
                  onBlurCapture={(event) => {
                    if (!event.currentTarget.contains(event.relatedTarget)) setHoverArch(null);
                  }}
                  style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}
                >
                  {/* Números em CIMA para Arcada Superior */}
                  <div
                    className="tooth-arch-labels"
                    style={{
                      display: 'grid',
                      gridTemplateColumns: `repeat(${displayedUpperTeeth.length}, 1fr)`,
                      gap: '6px',
                      textAlign: 'center',
                    }}
                  >
                    {displayedUpperTeeth.map((num) => {
                      const isSelected = (elementsMap[num] || []).length > 0;
                      return (
                        <span
                          key={num}
                          style={{
                            fontSize: '0.75rem',
                            fontWeight: 700,
                            color: isSelected ? 'var(--primary-cyan)' : 'var(--text-muted)',
                          }}
                        >
                          {num}
                        </span>
                      );
                    })}
                  </div>

                  {/* Cards de Dentes Superiores (Pill shape) */}
                  <div
                    className="tooth-grid"
                    style={{
                      display: 'grid',
                      gridTemplateColumns: `repeat(${displayedUpperTeeth.length}, 1fr)`,
                      gap: '6px',
                    }}
                  >
                    {displayedUpperTeeth.map((num) => {
                      const activeServices = elementsMap[num] || [];
                      const isActive = activeServices.length > 0;
                      const activeColor = isActive
                        ? getServiceColor(activeServices[activeServices.length - 1])
                        : 'var(--primary-cyan)';

                      return (
                        <div
                          key={num}
                          role="button"
                          tabIndex={0}
                          aria-label={`Dente ${num}: ${isActive ? activeServices.join(', ') : 'sem serviço'}`}
                          aria-pressed={isActive}
                          onClick={() => toggleTooth(num)}
                          onKeyDown={(event) => {
                            if (event.key === 'Enter' || event.key === ' ') {
                              event.preventDefault();
                              toggleTooth(num);
                            }
                          }}
                          style={{
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            justifyContent: 'center',
                            padding: '12px 2px',
                            minHeight: '85px',
                            borderRadius: '16px',
                            cursor: 'pointer',
                            transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
                            backdropFilter: 'blur(8px)',
                            WebkitBackdropFilter: 'blur(8px)',
                            background: isActive ? `${activeColor}1f` : 'rgba(255, 255, 255, 0.02)',
                            border: isActive
                              ? `2px solid ${activeColor}`
                              : '1px solid rgba(255, 255, 255, 0.08)',
                            boxShadow: isActive ? `0 0 12px ${activeColor}33` : 'none',
                            position: 'relative',
                          }}
                        >
                          <span className="tooth-mobile-number" aria-hidden="true">
                            {num}
                          </span>
                          <img
                            src={`/odontogram/${num}.png`}
                            alt={`Dente ${num}`}
                            style={{ maxHeight: '48px', maxWidth: '34px', objectFit: 'contain' }}
                          />
                          <div
                            style={{
                              display: 'flex',
                              gap: '3px',
                              marginTop: '6px',
                              justifyContent: 'center',
                              minHeight: '6px',
                            }}
                          >
                            {isActive &&
                              activeServices.map((s, i) => (
                                <div
                                  key={i}
                                  style={{
                                    width: '6px',
                                    height: '6px',
                                    borderRadius: '50%',
                                    background: getServiceColor(s),
                                  }}
                                  title={s}
                                />
                              ))}
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* Arcada Inferior */}
                <div
                  className={`tooth-arch ${scope !== 'ELEMENTO' && hoverArch && (scope === 'BOCA' || hoverArch === 'INFERIOR') ? 'arch-highlight' : scope !== 'ELEMENTO' && hoverArch ? 'arch-dimmed' : ''}`}
                  onMouseEnter={() => setHoverArch('INFERIOR')}
                  onMouseLeave={() => setHoverArch(null)}
                  onFocusCapture={() => setHoverArch('INFERIOR')}
                  onBlurCapture={(event) => {
                    if (!event.currentTarget.contains(event.relatedTarget)) setHoverArch(null);
                  }}
                  style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}
                >
                  {/* Cards de Dentes Inferiores (Pill shape) */}
                  <div
                    className="tooth-grid"
                    style={{
                      display: 'grid',
                      gridTemplateColumns: `repeat(${displayedLowerTeeth.length}, 1fr)`,
                      gap: '6px',
                    }}
                  >
                    {displayedLowerTeeth.map((num) => {
                      const activeServices = elementsMap[num] || [];
                      const isActive = activeServices.length > 0;
                      const activeColor = isActive
                        ? getServiceColor(activeServices[activeServices.length - 1])
                        : 'var(--primary-cyan)';

                      return (
                        <div
                          key={num}
                          role="button"
                          tabIndex={0}
                          aria-label={`Dente ${num}: ${isActive ? activeServices.join(', ') : 'sem serviço'}`}
                          aria-pressed={isActive}
                          onClick={() => toggleTooth(num)}
                          onKeyDown={(event) => {
                            if (event.key === 'Enter' || event.key === ' ') {
                              event.preventDefault();
                              toggleTooth(num);
                            }
                          }}
                          style={{
                            display: 'flex',
                            flexDirection: 'column',
                            alignItems: 'center',
                            justifyContent: 'center',
                            padding: '12px 2px',
                            minHeight: '85px',
                            borderRadius: '16px',
                            cursor: 'pointer',
                            transition: 'all 0.2s cubic-bezier(0.4, 0, 0.2, 1)',
                            backdropFilter: 'blur(8px)',
                            WebkitBackdropFilter: 'blur(8px)',
                            background: isActive ? `${activeColor}1f` : 'rgba(255, 255, 255, 0.02)',
                            border: isActive
                              ? `2px solid ${activeColor}`
                              : '1px solid rgba(255, 255, 255, 0.08)',
                            boxShadow: isActive ? `0 0 12px ${activeColor}33` : 'none',
                            position: 'relative',
                          }}
                        >
                          <span className="tooth-mobile-number" aria-hidden="true">
                            {num}
                          </span>
                          <img
                            src={`/odontogram/${num}.png`}
                            alt={`Dente ${num}`}
                            style={{ maxHeight: '48px', maxWidth: '34px', objectFit: 'contain' }}
                          />
                          <div
                            style={{
                              display: 'flex',
                              gap: '3px',
                              marginTop: '6px',
                              justifyContent: 'center',
                              minHeight: '6px',
                            }}
                          >
                            {isActive &&
                              activeServices.map((s, i) => (
                                <div
                                  key={i}
                                  style={{
                                    width: '6px',
                                    height: '6px',
                                    borderRadius: '50%',
                                    background: getServiceColor(s),
                                  }}
                                  title={s}
                                />
                              ))}
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* Números em BAIXO para Arcada Inferior */}
                  <div
                    className="tooth-arch-labels"
                    style={{
                      display: 'grid',
                      gridTemplateColumns: `repeat(${displayedLowerTeeth.length}, 1fr)`,
                      gap: '6px',
                      textAlign: 'center',
                    }}
                  >
                    {displayedLowerTeeth.map((num) => {
                      const isSelected = (elementsMap[num] || []).length > 0;
                      return (
                        <span
                          key={num}
                          style={{
                            fontSize: '0.75rem',
                            fontWeight: 700,
                            color: isSelected ? 'var(--primary-cyan)' : 'var(--text-muted)',
                          }}
                        >
                          {num}
                        </span>
                      );
                    })}
                  </div>
                </div>
              </div>
            </div>
          </div>

          {Object.keys(elementsMap).length > 0 &&
            (() => {
              const servicesSummary: Record<string, number[]> = {};
              Object.entries(elementsMap).forEach(([tooth, services]) => {
                services.forEach((s) => {
                  if (!servicesSummary[s]) servicesSummary[s] = [];
                  servicesSummary[s].push(Number(tooth));
                });
              });

              return (
                <div className="order-service-summary animate-fade-in">
                  <div
                    style={{
                      display: 'flex',
                      justifyContent: 'space-between',
                      alignItems: 'center',
                      gap: '12px',
                      flexWrap: 'wrap',
                      marginBottom: '15px',
                    }}
                  >
                    <h3 style={{ fontSize: '1.05rem', color: 'var(--primary-cyan)', margin: 0 }}>
                      Serviços selecionados
                    </h3>
                    <button
                      type="button"
                      style={{
                        padding: '6px 12px',
                        fontSize: '0.8rem',
                        fontWeight: 600,
                        color: 'var(--status-rework)',
                        border: '1px solid rgba(231, 76, 60, 0.3)',
                        background: 'rgba(231, 76, 60, 0.08)',
                        borderRadius: '12px',
                        cursor: 'pointer',
                        transition: 'all 0.2s',
                      }}
                      onClick={clearAllSelection}
                      title="Remover todos os serviços atribuídos de todos os dentes"
                    >
                      Limpar todos os serviços
                    </button>
                  </div>
                  <p
                    style={{
                      fontSize: '0.8rem',
                      color: 'var(--text-muted)',
                      marginTop: '-10px',
                      marginBottom: '15px',
                    }}
                  >
                    Use os controles abaixo para corrigir um serviço ou dente antes de enviar.
                  </p>
                  <div
                    style={{
                      display: 'grid',
                      gridTemplateColumns: 'repeat(auto-fill, minmax(min(100%, 250px), 1fr))',
                      gap: '15px',
                    }}
                  >
                    {Object.entries(servicesSummary).map(([service, teeth]) => (
                      <div
                        key={service}
                        style={{
                          padding: '12px 16px',
                          background: 'rgba(255, 255, 255, 0.04)',
                          borderRadius: '6px',
                          border: '1px solid var(--border-color)',
                        }}
                      >
                        <div
                          style={{
                            display: 'flex',
                            alignItems: 'center',
                            gap: '8px',
                            marginBottom: '8px',
                          }}
                        >
                          <div
                            style={{
                              width: '12px',
                              height: '12px',
                              borderRadius: '50%',
                              background: getServiceColor(service),
                            }}
                          ></div>
                          <button
                            type="button"
                            className="order-service-remove"
                            onClick={() => removeServiceFromAll(service)}
                            title="Remover este serviço de todos os dentes"
                          >
                            {service} ·{' '}
                            {tipoDoServico(service) === 'BOCA'
                              ? 'Boca toda'
                              : tipoDoServico(service) === 'ARCADA'
                                ? `${new Set(teeth.map((t) => (t < 30 ? 'Superior' : 'Inferior'))).size} arcada(s)`
                                : `${teeth.length} elemento(s)`}
                          </button>
                        </div>
                        <div
                          style={{
                            color: 'var(--text-muted)',
                            fontSize: '0.85rem',
                            display: 'flex',
                            flexWrap: 'wrap',
                            gap: '4px',
                            alignItems: 'center',
                          }}
                        >
                          {tipoDoServico(service) !== 'BOCA' && (
                            <strong>
                              {' '}
                              {tipoDoServico(service) === 'ARCADA'
                                ? [
                                    ...new Set(
                                      teeth.map((t) =>
                                        t < 30 ? 'Arcada Superior' : 'Arcada Inferior'
                                      )
                                    ),
                                  ].join(' · ')
                                : 'Elementos: '}
                            </strong>
                          )}
                          {(tipoDoServico(service) === 'ELEMENTO'
                            ? teeth
                            : []
                          )
                            .sort((a, b) => a - b)
                            .map((t, idx) => {
                              const servicoObj = servicosDB.find((s) => s.nome === service);
                              const isGlobal = servicoObj ? servicoObj.tipo !== 'ELEMENTO' : false;
                              return (
                                <React.Fragment key={t}>
                                  {isGlobal ? (
                                    <span style={{ color: 'var(--text-muted)' }}>{t}</span>
                                  ) : (
                                    <button
                                      type="button"
                                      className="order-service-tooth"
                                      onClick={() => removeServiceFromTooth(service, t)}
                                      title={`Remover ${service} do dente ${t}`}
                                    >
                                      {t}
                                    </button>
                                  )}
                                  {idx < teeth.length - 1 && <span>, </span>}
                                </React.Fragment>
                              );
                            })}
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              );
            })()}
        </>

        {/* Informações Gerais */}
        <div className="order-clinical-grid">
          {/* Prazo, urgência e componentes */}
          <div
            className="glass-card"
            style={{ padding: '30px', display: 'flex', flexDirection: 'column', gap: '20px' }}
          >
            <h2 style={{ fontSize: '1.25rem', color: 'var(--primary-blue)' }}>Detalhes clínicos</h2>

            <div className="notice">
              <strong>Previsão de entrega</strong>
              <p>{estimatedDeadline?.toLocaleString('pt-BR')} · Prévia; confirme ao concluir.</p>
            </div>

            {hasImplantService && (
              <ImplantSelector
                teeth={implantTeeth}
                groups={componentesImplante}
                excluded={implantTeethSemComponente}
                onGroups={setComponentesImplante}
                onExcluded={setImplantTeethSemComponente}
              />
            )}
          </div>

          {/* Upload de Arquivos e Observações */}
          <div
            className="glass-card"
            style={{ padding: '30px', display: 'flex', flexDirection: 'column', gap: '20px' }}
          >
            <h2 style={{ fontSize: '1.25rem', color: 'var(--accent-purple)' }}>
              Modelos STL e Anexos
            </h2>

            <div className="form-group">
              <label className="form-label">Observações / Detalhes do Caso</label>
              <textarea
                aria-label="Observações / Detalhes do Caso"
                rows={3}
                className="form-control"
                placeholder="Descreva detalhes específicos do trabalho (ex: tipo de preparo, características anatômicas)..."
                value={observacoes}
                onChange={(e) => setObservacoes(e.target.value)}
              />
            </div>

            <div className="form-group">
              <label className="form-label">Escaneamento e arquivos de referência</label>
              <div
                style={{
                  border: '2px dashed var(--border-color)',
                  borderRadius: 'var(--radius-sm)',
                  padding: '24px',
                  textAlign: 'center',
                  cursor: 'pointer',
                  position: 'relative',
                  background: 'rgba(255, 255, 255, 0.01)',
                  transition: 'border-color 0.2s ease',
                }}
                onMouseOver={(e) => (e.currentTarget.style.borderColor = 'var(--primary-cyan)')}
                onMouseOut={(e) => (e.currentTarget.style.borderColor = 'var(--border-color)')}
              >
                <input
                  type="file"
                  aria-label="Anexar arquivos clínicos"
                  accept=".stl,.ply,.obj,.zip,.pdf,.jpg,.jpeg,.png"
                  multiple
                  onChange={handleFileChange}
                  style={{
                    position: 'absolute',
                    top: 0,
                    left: 0,
                    width: '100%',
                    height: '100%',
                    opacity: 0,
                    cursor: 'pointer',
                  }}
                />
                <Upload size={32} color="var(--text-muted)" style={{ margin: '0 auto 10px' }} />
                <p style={{ fontSize: '0.9rem', fontWeight: 500 }}>Clique para anexar arquivos</p>
                <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                  Aceita STL, PLY, OBJ, ZIP, PDF e imagens JPG ou PNG.
                </p>
              </div>
            </div>

            {/* List of Files */}
            {files.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '8px' }}>
                <span className="form-label">Novos Arquivos Selecionados:</span>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {files.map((file, idx) => (
                    <div
                      key={idx}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        background: 'rgba(255, 255, 255, 0.03)',
                        borderRadius: 'var(--radius-sm)',
                        padding: '8px 12px',
                        fontSize: '0.85rem',
                        border: '1px solid var(--border-color)',
                      }}
                    >
                      <span
                        style={{
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                          maxWidth: '80%',
                        }}
                      >
                        {file.name}
                      </span>
                      <button
                        type="button"
                        aria-label={`Remover ${file.name}`}
                        onClick={() => removeFile(idx)}
                        style={{
                          background: 'transparent',
                          border: 'none',
                          color: 'var(--status-rework)',
                          cursor: 'pointer',
                        }}
                      >
                        <Trash size={16} />
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}

            {/* List of Existing Files (Only in Edit Mode) */}
            {isEditMode && existingFiles.length > 0 && (
              <div
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  gap: '8px',
                  borderTop: '1px solid var(--border-color)',
                  paddingTop: '15px',
                }}
              >
                <span className="form-label">Arquivos do Caso já Enviados:</span>
                <div style={{ display: 'flex', flexDirection: 'column', gap: '6px' }}>
                  {existingFiles.map((file) => (
                    <div
                      key={file.id}
                      style={{
                        display: 'flex',
                        justifyContent: 'space-between',
                        alignItems: 'center',
                        background: 'rgba(0, 242, 254, 0.03)',
                        borderRadius: 'var(--radius-sm)',
                        padding: '8px 12px',
                        fontSize: '0.85rem',
                        border: '1px solid rgba(0, 242, 254, 0.2)',
                      }}
                    >
                      <span
                        style={{
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                          whiteSpace: 'nowrap',
                          maxWidth: '80%',
                          color: 'var(--text-muted)',
                        }}
                      >
                        {file.descricao} (
                        {file.nome || file.arquivo.split('/').filter(Boolean).pop()})
                      </span>
                      <button
                        type="button"
                        aria-label={`Remover anexo ${file.nome || file.arquivo.split('/').filter(Boolean).pop()}`}
                        onClick={async () => {
                          try {
                            if (removeExistingId !== file.id) {
                              setRemoveExistingId(file.id);
                              return;
                            }
                            const response = await api.post(`/pedidos/${id}/remover_anexo/`, {
                              anexo_id: file.id,
                              updated_at: pedidoVersion,
                              motivo: 'Retirado pelo cliente durante a edição.',
                            });
                            setPedidoVersion(response.data.updated_at);
                            setExistingFiles(existingFiles.filter((f) => f.id !== file.id));
                            setRemoveExistingId(null);
                          } catch (err: any) {
                            console.error(err);
                            setError(err.response?.data?.error || 'Erro ao remover anexo.');
                          }
                        }}
                        style={{
                          background: 'transparent',
                          border: 'none',
                          color: 'var(--status-rework)',
                          cursor: 'pointer',
                        }}
                      >
                        {removeExistingId === file.id ? 'Confirmar retirada' : <Trash size={16} />}
                      </button>
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        </div>

        <div className="order-step-actions">
          <p className="order-step-help" role="status">
            {patientHint || clinicalHint || 'Tudo pronto para enviar a solicitação.'}
          </p>
          <div className="order-step-buttons">
            <button
              type="button"
              className="btn btn-secondary"
              disabled={loading}
              onClick={() => navigate('/dashboard')}
            >
              Cancelar
            </button>
            <button
              type="submit"
              className="btn btn-primary"
              disabled={loading || !!patientHint || !!clinicalHint}
            >
              {isEditMode ? <Save size={18} /> : <FilePlus size={18} />}
              <span>
                {loading ? 'Salvando...' : isEditMode ? 'Salvar alterações' : 'Enviar solicitação'}
              </span>
            </button>
          </div>
        </div>
      </form>
    </div>
  );
};

export default NovoPedido;
