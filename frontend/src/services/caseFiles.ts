import api from './api';
import type { CaseFile } from '../components/CaseFiles';
export async function downloadCaseFile(id:number,file:CaseFile){const r=await api.get(`/pedidos/${id}/arquivos/${file.id}/`,{responseType:'blob'});const url=URL.createObjectURL(r.data);const a=document.createElement('a');a.href=url;a.download=file.nome;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
