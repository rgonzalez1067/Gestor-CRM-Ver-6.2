import { useEffect, useState } from 'react';
import { Input } from '../../ui/input';
import { Button } from '../../ui/button';
import { Plus, Trash2, Undo2, Copy, Check, Circle, Loader2 } from 'lucide-react';
import api from '../../../utils/api';
import { CONTACT_PURPOSES } from '../../../utils/contactPurposes';

const ROLES = ['Administrativo', 'Financiero', 'Técnico', 'Cuentas por Pagar', 'Operativo', 'Propietario', 'Director', 'Integrador'];
const FIELDS = ['full_name', 'email', 'phone', 'role', 'purposes'];
const blank = { full_name: '', email: '', phone: '', role: 'Administrativo', purposes: [] };
const same = (a, b) => Object.keys({ ...a, ...b }).filter(f => FIELDS.includes(f)).every(f => JSON.stringify(a[f] || (f === 'purposes' ? [] : '')) === JSON.stringify(b[f] || (f === 'purposes' ? [] : '')));

const buildOps = (rows) => rows.flatMap(r => {
  if (r.isNew) return r.deleted || !r.cur.full_name.trim() ? [] : [{ op: 'add', contact: r.cur }];
  if (r.deleted) return [{ op: 'delete', key: r.key }];
  if (r.copyAll) return [{ op: 'copy', key: r.key, contact: r.cur }];
  const changed = Object.fromEntries(FIELDS.filter(f => !same({ [f]: r.orig[f] }, { [f]: r.cur[f] })).map(f => [f, r.cur[f]]));
  return Object.keys(changed).length ? [{ op: 'update', key: r.key, contact: changed }] : [];
});

const Row = ({ r, total, onPatch, idx }) => {
  const c = r.cur;
  const set = (patch) => onPatch({ cur: { ...c, ...patch } });
  const partial = !r.isNew && r.count < total;
  return (
    <div className={`border rounded-lg p-2.5 space-y-2 ${r.deleted ? 'bg-red-50 border-red-200 opacity-70' : r.isNew ? 'border-emerald-300 bg-emerald-50/40' : 'border-slate-200'}`}
      data-testid={`mass-contact-row-${idx}`}>
      <div className="grid grid-cols-12 gap-2 items-center">
        <Input className="col-span-3 h-8 text-xs" placeholder="Nombre completo" value={c.full_name} disabled={r.deleted}
          onChange={e => set({ full_name: e.target.value })} data-testid={`mass-contact-name-${idx}`} />
        <Input className="col-span-3 h-8 text-xs" placeholder="Email" value={c.email} disabled={r.deleted}
          onChange={e => set({ email: e.target.value })} data-testid={`mass-contact-email-${idx}`} />
        <Input className="col-span-2 h-8 text-xs" placeholder="Teléfono" value={c.phone || ''} disabled={r.deleted}
          onChange={e => set({ phone: e.target.value })} data-testid={`mass-contact-phone-${idx}`} />
        <select className="col-span-2 h-8 text-xs border border-slate-200 rounded-md px-1.5 bg-white" value={c.role || 'Administrativo'} disabled={r.deleted}
          onChange={e => set({ role: e.target.value })} data-testid={`mass-contact-role-${idx}`}>
          {ROLES.map(x => <option key={x} value={x}>{x}</option>)}
        </select>
        <div className="col-span-2 flex justify-end gap-1">
          {partial && !r.deleted && (
            <Button type="button" size="sm" variant="ghost" title="Copiar a todos los seleccionados" onClick={() => onPatch({ copyAll: !r.copyAll })}
              className={`h-7 w-7 p-0 ${r.copyAll ? 'bg-indigo-100 text-indigo-700' : 'text-slate-500'}`} data-testid={`mass-contact-copy-${idx}`}><Copy size={13} /></Button>
          )}
          <Button type="button" size="sm" variant="ghost" className={`h-7 w-7 p-0 ${r.deleted ? 'text-slate-600' : 'text-red-500'}`}
            title={r.deleted ? 'Deshacer' : 'Eliminar de todos'} onClick={() => onPatch({ deleted: !r.deleted })} data-testid={`mass-contact-delete-${idx}`}>
            {r.deleted ? <Undo2 size={13} /> : <Trash2 size={13} />}
          </Button>
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-1.5">
        {CONTACT_PURPOSES.map(p => {
          const on = (c.purposes || []).includes(p.key);
          return (
            <button key={p.key} type="button" disabled={r.deleted} data-testid={`mass-contact-purpose-${idx}-${p.key}`}
              onClick={() => set({ purposes: on ? c.purposes.filter(x => x !== p.key) : [...(c.purposes || []), p.key] })}
              className={`inline-flex items-center gap-1 px-2 py-0.5 rounded-full text-[10px] border ${on ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white text-slate-600 border-slate-300'}`}>
              {on ? <Check size={10} /> : <Circle size={9} className="opacity-50" />}{p.label}
            </button>
          );
        })}
        <span className="ml-auto text-[10px] text-slate-500" data-testid={`mass-contact-count-${idx}`}>
          {r.isNew ? `Se agregará a los ${total}` : r.deleted ? `Se eliminará de ${r.count}` : r.copyAll ? `Se copiará a los ${total}` : `En ${r.count} de ${total}`}
        </span>
      </div>
    </div>
  );
};

export const MassContactsEditor = ({ scope, ids, onOpsChange }) => {
  const [rows, setRows] = useState(null);
  const [total, setTotal] = useState(ids.length);

  useEffect(() => {
    api.post(scope === 'brands' ? '/marcas/mass-contacts' : '/clients/mass-contacts', { ids })
      .then(({ data }) => {
        setTotal(data.total);
        setRows(data.contacts.map(c => ({ key: c.key, count: c.count, orig: { ...blank, ...c }, cur: { ...blank, ...c } })));
      }).catch(() => setRows([]));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  useEffect(() => { if (rows) onOpsChange(buildOps(rows)); /* eslint-disable-next-line */ }, [rows]);

  if (!rows) return <div className="py-8 flex justify-center text-slate-400"><Loader2 className="animate-spin" size={18} /></div>;
  const patch = (i, p) => setRows(prev => prev.map((r, j) => (j === i ? { ...r, ...p } : r)));
  return (
    <div className="space-y-2" data-testid="mass-contacts-editor">
      <div className="flex items-center justify-between">
        <p className="text-xs text-slate-500">{rows.filter(r => !r.isNew).length} contacto(s) distintos en los {total} registros seleccionados. Los cambios se aplican a todos los que tengan el contacto (mismo correo).</p>
        <Button type="button" size="sm" variant="outline" className="h-7 text-xs shrink-0" data-testid="mass-contact-add-btn"
          onClick={() => setRows(prev => [...prev, { isNew: true, count: 0, cur: { ...blank } }])}><Plus size={13} className="mr-1" /> Agregar a todos</Button>
      </div>
      <div className="max-h-[55vh] overflow-y-auto space-y-2 pr-1">
        {rows.length === 0 && <p className="text-xs text-slate-400 py-4 text-center" data-testid="mass-contacts-empty">Los registros seleccionados no tienen contactos.</p>}
        {rows.map((r, i) => <Row key={r.key || `new-${i}`} r={r} idx={i} total={total} onPatch={(p) => patch(i, p)} />)}
      </div>
    </div>
  );
};
