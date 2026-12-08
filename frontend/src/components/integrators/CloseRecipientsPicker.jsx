import { useEffect, useState } from 'react';
import { Label } from '../ui/label';
import { Input } from '../ui/input';
import { Button } from '../ui/button';
import { Check, Plus, Loader2 } from 'lucide-react';
import api from '../../utils/api';

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;

// Campo "Para": directorio completo de contactos del Integrador con selección múltiple.
export const CloseRecipientsPicker = ({ integratorId, value, onChange }) => {
  const [items, setItems] = useState(null);
  const [extra, setExtra] = useState('');

  useEffect(() => {
    if (!integratorId) return;
    setItems(null);
    api.get(`/integrators/${integratorId}/close/recipients`)
      .then(({ data }) => {
        const list = data?.recipients || [];
        setItems(list);
        onChange(list.map(r => r.email));
      })
      .catch(() => { setItems([]); onChange([]); });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [integratorId]);

  const lower = value.map(v => v.toLowerCase());
  const toggle = (e) => onChange(lower.includes(e.toLowerCase()) ? value.filter(v => v.toLowerCase() !== e.toLowerCase()) : [...value, e]);
  const all = items && items.length > 0 && items.every(r => lower.includes(r.email.toLowerCase()));
  const addExtra = () => {
    const e = extra.trim();
    if (!EMAIL_RE.test(e)) return;
    if (!items.some(r => r.email.toLowerCase() === e.toLowerCase())) setItems([...items, { name: '', email: e, role: 'Agregado manualmente', source: 'Manual' }]);
    if (!lower.includes(e.toLowerCase())) onChange([...value, e]);
    setExtra('');
  };

  return (
    <div data-testid="close-to-picker">
      <div className="flex items-center justify-between">
        <Label className="text-sm font-medium">Destinatario(s) Principal(es) — Para <span className="text-red-500">*</span></Label>
        {items?.length > 0 && (
          <button type="button" className="text-[11px] font-semibold text-blue-700 hover:underline" data-testid="close-to-select-all"
            onClick={() => onChange(all ? [] : items.map(r => r.email))}>{all ? 'Quitar todos' : 'Seleccionar todos'}</button>
        )}
      </div>
      <div className="mt-1 max-h-44 overflow-y-auto rounded-md border border-slate-200 divide-y divide-slate-100">
        {!items && <div className="py-4 flex justify-center text-slate-400"><Loader2 size={16} className="animate-spin" /></div>}
        {items?.length === 0 && <p className="text-xs text-slate-400 p-3" data-testid="close-to-empty">El Integrador no tiene contactos con correo registrados. Agregue uno abajo.</p>}
        {items?.map((r, i) => {
          const on = lower.includes(r.email.toLowerCase());
          return (
            <button type="button" key={r.email} onClick={() => toggle(r.email)} data-testid={`close-to-option-${i}`}
              className={`w-full flex items-start gap-2 px-2.5 py-1.5 text-left text-xs transition-colors ${on ? 'bg-blue-50' : 'hover:bg-slate-50'}`}>
              <span className={`mt-0.5 h-4 w-4 shrink-0 rounded border flex items-center justify-center ${on ? 'bg-blue-600 border-blue-600 text-white' : 'border-slate-300 bg-white'}`}>{on && <Check size={11} />}</span>
              <span className="min-w-0">
                <span className="font-semibold text-slate-800">{r.name || r.email}</span>
                <span className="text-slate-500 break-all"> &lt;{r.email}&gt;</span>
                <span className="block text-[10px] text-slate-400">{r.role}{r.source ? ` · ${r.source}` : ''}</span>
              </span>
            </button>
          );
        })}
      </div>
      <div className="flex gap-2 mt-1.5">
        <Input className="h-8 text-xs" placeholder="Agregar otro destinatario (Para)" value={extra} onChange={(e) => setExtra(e.target.value)}
          onKeyDown={(e) => { if (e.key === 'Enter') { e.preventDefault(); addExtra(); } }} data-testid="close-to-extra-input" />
        <Button type="button" size="sm" variant="outline" className="h-8" disabled={!EMAIL_RE.test(extra.trim())} onClick={addExtra} data-testid="close-to-extra-add"><Plus size={14} /></Button>
      </div>
      <p className="text-[11px] mt-1 text-slate-500" data-testid="close-to-count">{value.length} destinatario(s) seleccionado(s). Recibirán el correo con el certificado y los anexos.</p>
    </div>
  );
};
