import type { MouseEvent } from 'react';
export function rowOpens(event: MouseEvent) {
  return !(event.target as Element).closest('button,a,input,select,textarea,label,[role="button"]');
}
