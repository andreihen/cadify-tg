import api from './api';
import type { CaseFile } from '../components/CaseFiles';
export async function downloadCaseFile(id:number,file:CaseFile){const r=await api.get(`/pedidos/${id}/arquivos/${file.id}/`,{responseType:'blob'});const url=URL.createObjectURL(r.data);const a=document.createElement('a');a.href=url;a.download=file.nome;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
export async function downloadAllCaseFiles(id:number){const r=await api.get(`/pedidos/${id}/download_zip/`,{responseType:'blob'});const url=URL.createObjectURL(r.data);const a=document.createElement('a');a.href=url;a.download=`OS_${id}_arquivos.zip`;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000);}
