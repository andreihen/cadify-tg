import { downloadAllCaseFiles, downloadCaseFile } from '../services/caseFiles';
import { useState } from 'react';
import { Download, File, Trash2, Upload } from 'lucide-react';
import api from '../services/api';
import { apiError } from '../services/orders';

export type CaseFile = {
  id: number;
  nome: string;
  arquivo: string;
  descricao: string;
  origem: string;
  autor: string;
  tamanho: number | null;
  uploaded_at: string;
  retirado_em: string | null;
  motivo_retirada: string;
  entrega: boolean;
};
export default function CaseFiles({
  id,
  version,
  files,
  internal,
  editable,
  onDone,
  delivery,
  onDelivery,
  maxBytes,
}: {
  id: number;
  version: string;
  files: CaseFile[];
  internal: boolean;
  editable: boolean;
  onDone: () => Promise<void>;
  maxBytes: number;
  delivery?: number[];
  onDelivery?: (ids: number[]) => void;
}) {
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [remove, setRemove] = useState<number | null>(null);
  const [reason, setReason] = useState('');
  const [uploads, setUploads] = useState<File[]>([]);
  const [progress, setProgress] = useState('');
  const upload = async () => {
    setBusy(true);
    setError('');
    let currentVersion = version;
    const pending = [...uploads];
    try {
      while (pending.length) {
        const file = pending[0];
        if (file.size > maxBytes) throw new Error('Arquivo acima do limite');
        setProgress(`Enviando ${file.name}`);
        const data = new FormData();
        data.append('arquivo', file);
        data.append('updated_at', currentVersion);
        const r = await api.post(`/pedidos/${id}/upload_anexo/`, data, {
          headers: { 'Content-Type': 'multipart/form-data' },
        });
        currentVersion = r.data.updated_at;
        pending.shift();
        setUploads([...pending]);
      }
      setProgress('Arquivos enviados.');
    } catch (e) {
      setError(apiError(e, 'Falha no envio. Os arquivos já enviados foram preservados.'));
    } finally {
      setBusy(false);
      await onDone();
    }
  };
  const withdraw = async () => {
    setBusy(true);
    setError('');
    try {
      await api.post(`/pedidos/${id}/remover_anexo/`, {
        anexo_id: remove,
        motivo: reason,
        updated_at: version,
      });
      setRemove(null);
      setReason('');
      await onDone();
    } catch (e) {
      setError(apiError(e, 'Não foi possível retirar o arquivo.'));
    } finally {
      setBusy(false);
    }
  };
  return (
    <div className="workspace-stack">
      {error && (
        <p className="notice error" role="alert">
          {error}
        </p>
      )}
      {progress && (
        <p role="status" className="muted">
          {progress}
        </p>
      )}
      {files.filter((f) => !f.retirado_em).length > 1 && (
        <div>
          <button
            className="btn btn-secondary"
            disabled={busy}
            title="Baixar num único arquivo ZIP todos os arquivos disponíveis"
            onClick={async () => {
              setError('');
              try {
                await downloadAllCaseFiles(id);
              } catch (e) {
                setError(apiError(e, 'Não foi possível baixar os arquivos.'));
              }
            }}
          >
            <Download size={16} /> Baixar todos (ZIP)
          </button>
        </div>
      )}
      {['CLIENTE', 'EQUIPE'].map((origin) => (
        <section className="file-group" key={origin}>
          <h3>{origin === 'CLIENTE' ? 'Arquivos do cliente' : 'Arquivos da equipe'}</h3>
          {!files.some((f) => f.origem === origin) && (
            <p className="muted">Nenhum arquivo disponível.</p>
          )}
          {files
            .filter((f) => f.origem === origin)
            .map((f) => (
              <article className={`case-file ${f.retirado_em ? 'withdrawn' : ''}`} key={f.id}>
                <File size={18} />
                <div className="case-file-copy">
                  <strong>{f.nome}</strong>
                  <small>
                    {f.autor} · {new Date(f.uploaded_at).toLocaleString('pt-BR')} ·{' '}
                    {f.tamanho == null
                      ? 'Tamanho não registrado'
                      : `${(f.tamanho / 1024 / 1024).toFixed(2)} MB`}
                    {f.entrega ? ' · Entrega' : ''}
                  </small>
                  {f.retirado_em && <small>Retirado: {f.motivo_retirada}</small>}
                </div>
                {!f.retirado_em && (
                  <div className="case-file-actions">
                    {onDelivery && origin === 'EQUIPE' && (
                      <label>
                        <input
                          type="checkbox"
                          checked={delivery?.includes(f.id) || false}
                          onChange={() =>
                            onDelivery(
                              delivery?.includes(f.id)
                                ? delivery.filter((i) => i !== f.id)
                                : [...(delivery || []), f.id]
                            )
                          }
                        />
                        Entregar
                      </label>
                    )}
                    <button
                      className="icon-action"
                      aria-label={`Baixar ${f.nome}`}
                      title="Baixar arquivo"
                      onClick={async () => {
                        try {
                          await downloadCaseFile(id, f);
                        } catch (e) {
                          setError(apiError(e, 'Não foi possível baixar o arquivo.'));
                        }
                      }}
                    >
                      <Download size={16} />
                    </button>
                    {editable && (internal || origin === 'CLIENTE') && (
                      <button
                        className="icon-action"
                        aria-label={`Retirar ${f.nome}`}
                        title="Retirar arquivo"
                        disabled={busy}
                        onClick={() => {
                          setRemove(f.id);
                          setReason('');
                        }}
                      >
                        <Trash2 size={16} />
                      </button>
                    )}
                  </div>
                )}
              </article>
            ))}
        </section>
      ))}
      {remove != null && (
        <form
          className="notice workspace-stack"
          onSubmit={(e) => {
            e.preventDefault();
            void withdraw();
          }}
        >
          <label>
            Motivo da retirada
            <textarea
              className="form-control"
              value={reason}
              required
              maxLength={2000}
              onChange={(e) => setReason(e.target.value)}
            />
          </label>
          <div className="page-header-actions">
            <button className="btn btn-primary" disabled={busy || !reason.trim()}>
              Confirmar retirada
            </button>
            <button type="button" className="btn btn-secondary" onClick={() => setRemove(null)}>
              Voltar
            </button>
          </div>
        </form>
      )}
      {editable && (
        <div className="file-upload-bar">
          <label className="btn btn-secondary">
            <Upload size={15} />
            Adicionar arquivos
            <input
              type="file"
              multiple
              accept={internal ? undefined : '.stl,.ply,.obj,.zip,.pdf,.jpg,.jpeg,.png'}
              className="sr-only"
              onChange={(e) => setUploads(Array.from(e.target.files || []))}
            />
          </label>
          <span className="muted">
            {uploads.length
              ? `${uploads.length} arquivo(s) selecionado(s)`
              : `${internal ? 'Qualquer formato' : 'CAD, PDF e imagens'} · até ${(maxBytes / 1024 / 1024).toFixed(0)} MB por arquivo`}
          </span>
          {uploads.length > 0 && (
            <button className="btn btn-primary" disabled={busy} onClick={() => void upload()}>
              {busy ? 'Enviando…' : 'Enviar arquivos'}
            </button>
          )}
        </div>
      )}
    </div>
  );
}
