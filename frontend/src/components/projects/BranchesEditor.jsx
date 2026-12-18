import React, { useMemo, useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Label } from '../ui/label';
import { Checkbox } from '../ui/checkbox';
import { Select, SelectTrigger, SelectValue, SelectContent, SelectItem } from '../ui/select';
import { Plus, Trash2, Store, Lock, Replace, Landmark } from 'lucide-react';
import { ClientCombobox } from './ClientCombobox';

const keyOf = (bank, prod) => `${(bank || '').trim()}|${(prod || '').trim()}`;
const splitKey = (k) => { const [bank_name, ...rest] = k.split('|'); return { bank_name, product_name: rest.join('|') }; };
const slug = (s) => (s || '').trim().replace(/\s+/g, '-').toLowerCase();
const slugKey = (k) => `${slug(splitKey(k).bank_name)}--${slug(splitKey(k).product_name)}`;
const normBank = (n) => (n || '').replace(/\s*\([^)]*\)\s*$/, '').trim().toLowerCase();

const FLAG = { VPOS: 'vpos_available', MPOS: 'mpos_available', GATEWAY: 'gateway_available', LINK: 'link_available' };

// Agrupa cada medio con el medio cotizado cuyo tope comparte.
export const useBranchUsage = (branches, baseline, replacements) => useMemo(() => {
  const caps = baseline?.medios || {};
  const groupOf = Object.fromEntries(Object.keys(caps).map(k => [k, k]));
  replacements.forEach(r => {
    const from = keyOf(r.bank_name, r.from_product);
    const to = keyOf(r.to_bank_name || r.bank_name, r.to_product);
    if (groupOf[from] !== undefined && caps[to] === undefined) groupOf[to] = groupOf[from];
  });
  const used = {};
  branches.forEach(b => b.medios.forEach(m => {
    const g = groupOf[keyOf(m.bank_name, m.product_name)];
    if (g) used[g] = (used[g] || 0) + (parseInt(b.box_count) || 0);
  }));
  const total = branches.reduce((a, b) => a + (parseInt(b.box_count) || 0), 0);
  return { caps, groupOf, used, total, options: Object.keys(groupOf) };
}, [branches, baseline, replacements]);

const productsOf = (banksCatalog, bankName, quoteType) => {
  const flag = FLAG[(quoteType || 'VPOS').toUpperCase()] || 'vpos_available';
  const bank = banksCatalog.find(x => x.name === bankName) || banksCatalog.find(x => normBank(x.name) === normBank(bankName));
  return (bank?.products || []).filter(p => p[flag]).map(p => p.product_name.trim());
};

// Reemplazo: cualquier medio registrado → otro banco y/o producto. Se aplica en todas las sucursales.
const ReplacementsPanel = ({ options, replacements, onReplace, onRemoveRecord, banksCatalog, quoteType }) => {
  const [from, setFrom] = useState('');
  const [toBank, setToBank] = useState('');
  const [toProd, setToProd] = useState('');
  const candidates = useMemo(() => (toBank ? productsOf(banksCatalog, toBank, quoteType).filter(p => keyOf(toBank, p) !== from) : []),
    [toBank, banksCatalog, quoteType, from]);
  const pickFrom = (v) => { setFrom(v); setToBank(splitKey(v).bank_name); setToProd(''); };
  const apply = () => { onReplace(from, keyOf(toBank, toProd)); setFrom(''); setToBank(''); setToProd(''); };

  return (
    <div className="rounded-lg border border-violet-200 bg-violet-50/40 p-3 space-y-2" data-testid="master-replacements-panel">
      <p className="text-xs font-semibold text-violet-800 flex items-center gap-1.5"><Replace size={13} />Reemplazo de medio de pago</p>
      <p className="text-[11px] text-violet-700/80">Cambia el banco y/o el producto de un medio registrado en todas las sucursales que lo tengan. Si el medio tenía tope contratado, el nuevo lo hereda.</p>
      {replacements.map((r, i) => (
        <div key={i} className="flex items-center gap-2 text-xs bg-white rounded border border-violet-100 px-2 py-1" data-testid={`master-replacement-${i}`}>
          <span className="flex-1 truncate"><b>{r.from_product}</b> · {r.bank_name} → <b>{r.to_product}</b> · {r.to_bank_name || r.bank_name}</span>
          <button type="button" title="Quitar el registro (el tope deja de compartirse)" onClick={() => onRemoveRecord(i)} className="text-rose-500" data-testid={`master-replacement-remove-${i}`}><Trash2 size={13} /></button>
        </div>
      ))}
      <div className="grid grid-cols-12 gap-2">
        <div className="col-span-4">
          <Select value={from} onValueChange={pickFrom}>
            <SelectTrigger className="h-8 text-xs bg-white" data-testid="master-replacement-from"><SelectValue placeholder="Medio a reemplazar..." /></SelectTrigger>
            <SelectContent>{options.map(k => <SelectItem key={k} value={k}>{splitKey(k).product_name} · {splitKey(k).bank_name}</SelectItem>)}</SelectContent>
          </Select>
        </div>
        <div className="col-span-3">
          <Select value={toBank} onValueChange={(v) => { setToBank(v); setToProd(''); }} disabled={!from}>
            <SelectTrigger className="h-8 text-xs bg-white" data-testid="master-replacement-to-bank"><SelectValue placeholder="Banco..." /></SelectTrigger>
            <SelectContent>{banksCatalog.map(x => <SelectItem key={x.bank_id || x.name} value={x.name}>{x.name}</SelectItem>)}</SelectContent>
          </Select>
        </div>
        <div className="col-span-3">
          <Select value={toProd} onValueChange={setToProd} disabled={!toBank}>
            <SelectTrigger className="h-8 text-xs bg-white" data-testid="master-replacement-to"><SelectValue placeholder={toBank && !candidates.length ? 'Sin productos' : 'Producto...'} /></SelectTrigger>
            <SelectContent>{candidates.map(p => <SelectItem key={p} value={p}>{p}</SelectItem>)}</SelectContent>
          </Select>
        </div>
        <Button type="button" size="sm" variant="outline" onClick={apply} disabled={!from || !toBank || !toProd} className="col-span-2 h-8 text-violet-700 border-violet-300" data-testid="master-replacement-add">Reemplazar</Button>
      </div>
    </div>
  );
};

// Medios registrados en el proyecto: permite apagar (quitar de todas las sucursales) cualquiera.
const MediosPanel = ({ options, branches, caps, onRemove }) => (
  <div className="rounded-lg border border-slate-200 bg-white p-3 space-y-1.5" data-testid="master-medios-panel">
    <p className="text-xs font-semibold text-slate-700">Medios de pago del proyecto</p>
    {!options.length && <p className="text-[11px] text-slate-400 italic">Sin medios de pago.</p>}
    <div className="flex flex-wrap gap-1.5">
      {options.map(k => {
        const n = branches.filter(b => b.medios.some(m => keyOf(m.bank_name, m.product_name) === k)).length;
        return (
          <span key={k} className="inline-flex items-center gap-1 rounded-full border border-slate-200 bg-slate-50 pl-2 pr-1 py-0.5 text-[11px] text-slate-700" data-testid={`master-medio-chip-${slugKey(k)}`}>
            {splitKey(k).product_name} <span className="text-slate-400">· {splitKey(k).bank_name} · {n} suc.</span>
            {caps[k] === undefined && <span className="text-indigo-600 font-medium">nuevo</span>}
            <button type="button" title="Apagar en todas las sucursales" onClick={() => onRemove(k)} className="text-rose-500 hover:bg-rose-50 rounded-full p-0.5" data-testid={`master-medio-off-${slugKey(k)}`}><Trash2 size={11} /></button>
          </span>
        );
      })}
    </div>
  </div>
);

// Agrega un banco/producto del catálogo (fuera de lo cotizado) como opción para las sucursales.
const AddMedioPanel = ({ banksCatalog, quoteType, existing, onAdd }) => {
  const [bank, setBank] = useState('');
  const [prods, setProds] = useState([]);
  const banks = useMemo(() => banksCatalog.filter(b => b.type !== 'Procesador' || (b.products || []).length), [banksCatalog]);
  const candidates = useMemo(() => (bank ? productsOf(banksCatalog, bank, quoteType).filter(p => !existing.includes(keyOf(bank, p))) : []),
    [bank, banksCatalog, quoteType, existing]);
  const toggle = (p) => setProds(prev => (prev.includes(p) ? prev.filter(x => x !== p) : [...prev, p]));
  const add = () => { onAdd(prods.map(p => keyOf(bank, p))); setBank(''); setProds([]); };
  return (
    <div className="rounded-lg border border-indigo-200 bg-indigo-50/40 p-3 space-y-2" data-testid="master-add-medio-panel">
      <p className="text-xs font-semibold text-indigo-800 flex items-center gap-1.5"><Landmark size={13} />Agregar banco o producto</p>
      <p className="text-[11px] text-indigo-700/80">Los medios nuevos quedan disponibles para marcarlos en cada sucursal. Solo los limita el total de cajas contratadas.</p>
      <div className="flex gap-2">
        <Select value={bank} onValueChange={(v) => { setBank(v); setProds([]); }}>
          <SelectTrigger className="h-8 text-xs bg-white flex-1" data-testid="master-add-medio-bank"><SelectValue placeholder="Seleccione un banco..." /></SelectTrigger>
          <SelectContent>{banks.map(b => <SelectItem key={b.bank_id || b.name} value={b.name}>{b.name}</SelectItem>)}</SelectContent>
        </Select>
        <Button type="button" size="sm" variant="outline" onClick={add} disabled={!bank || !prods.length} className="h-8 text-indigo-700 border-indigo-300" data-testid="master-add-medio-btn">
          <Plus size={13} className="mr-1" />Agregar
        </Button>
      </div>
      {bank && (
        <div className="grid grid-cols-2 gap-x-4 gap-y-1 pl-1">
          {!candidates.length && <p className="col-span-2 text-[11px] text-amber-600">Este banco no tiene más productos compatibles con el tipo de proyecto.</p>}
          {candidates.map(p => (
            <label key={p} className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
              <Checkbox checked={prods.includes(p)} onCheckedChange={() => toggle(p)} data-testid={`master-add-medio-product-${slug(p)}`} />
              <span className="truncate">{p}</span>
            </label>
          ))}
        </div>
      )}
    </div>
  );
};

const BranchCard = ({ b, idx, certified, clients, options, caps, onPatch, onRemove }) => {
  const toggle = (k) => {
    const has = b.medios.some(m => keyOf(m.bank_name, m.product_name) === k);
    onPatch({ medios: has ? b.medios.filter(m => keyOf(m.bank_name, m.product_name) !== k) : [...b.medios, splitKey(k)] });
  };
  return (
    <div className="rounded-lg border border-slate-200 p-3 bg-slate-50/60 space-y-2" data-testid={`master-branch-${idx}`}>
      <div className="grid grid-cols-12 gap-2 items-end">
        <div className="col-span-4">
          <Label className="text-[11px]">Sucursal</Label>
          <Input value={b.name} onChange={e => onPatch({ name: e.target.value })} className="h-8 text-sm bg-white" data-testid={`master-branch-name-${idx}`} />
        </div>
        <div className="col-span-5">
          <Label className="text-[11px]">Comercio / RIF</Label>
          <ClientCombobox clients={clients} value={b.client_id} compact
            onSelect={(c) => onPatch({ client_id: c.client_id })} testid={`master-branch-rif-${idx}`} />
        </div>
        <div className="col-span-2">
          <Label className="text-[11px]">Cajas</Label>
          <Input type="number" min="0" value={b.box_count} onChange={e => onPatch({ box_count: e.target.value })} disabled={certified}
            title={certified ? 'Sucursal certificada: cajas bloqueadas' : undefined}
            className="h-8 text-sm bg-white" data-testid={`master-branch-boxes-${idx}`} />
        </div>
        <div className="col-span-1 flex justify-end">
          <Button type="button" size="sm" variant="ghost" onClick={onRemove} disabled={certified}
            title={certified ? 'Sucursal certificada: no se puede eliminar' : 'Eliminar sucursal'}
            className="h-8 px-2 text-rose-500 hover:bg-rose-50" data-testid={`master-branch-remove-${idx}`}>
            {certified ? <Lock size={14} className="text-slate-400" /> : <Trash2 size={14} />}
          </Button>
        </div>
      </div>
      <div className="grid grid-cols-2 gap-x-4 gap-y-1 pl-1">
        {options.map(k => {
          const checked = b.medios.some(m => keyOf(m.bank_name, m.product_name) === k);
          return (
          <label key={k} className="flex items-center gap-2 text-xs text-slate-700 cursor-pointer">
            <Checkbox checked={checked} onCheckedChange={() => toggle(k)}
              data-testid={`master-branch-medio-${idx}-${slugKey(k)}`} />
            <span className="truncate">{splitKey(k).product_name.trim()} <span className="text-slate-400">· {splitKey(k).bank_name}</span>
              {caps[k] === undefined && <span className="ml-1 text-[10px] text-indigo-600 font-medium" data-testid={`master-branch-medio-new-${idx}-${slugKey(k)}`}>nuevo</span>}</span>
          </label>
          );
        })}
      </div>
    </div>
  );
};

export const BranchesEditor = ({ branches, onChange, context, clients = [], replacements, onReplacementsChange, banksCatalog, quoteType, defaultClientId = '' }) => {
  const { caps, groupOf, used, total, options: contracted } = useBranchUsage(branches, context?.baseline, replacements);
  const [extras, setExtras] = useState([]);
  const [hidden, setHidden] = useState([]);
  const options = useMemo(() => {
    const inUse = branches.flatMap(b => b.medios.map(m => keyOf(m.bank_name, m.product_name)));
    return Array.from(new Set([...contracted.filter(k => !hidden.includes(k)), ...extras, ...inUse]));
  }, [contracted, extras, hidden, branches]);
  const removeMedio = (k) => {
    onChange(branches.map(b => ({ ...b, medios: b.medios.filter(m => keyOf(m.bank_name, m.product_name) !== k) })));
    setExtras(prev => prev.filter(x => x !== k));
    setHidden(prev => [...prev, k]);
  };
  const addMedios = (keys) => { setExtras(prev => [...prev, ...keys]); setHidden(prev => prev.filter(x => !keys.includes(x))); };
  const replaceMedio = (fromK, toK) => {
    onChange(branches.map(b => {
      if (!b.medios.some(m => keyOf(m.bank_name, m.product_name) === fromK)) return b;
      const rest = b.medios.filter(m => keyOf(m.bank_name, m.product_name) !== fromK && keyOf(m.bank_name, m.product_name) !== toK);
      return { ...b, medios: [...rest, splitKey(toK)] };
    }));
    addMedios([toK]);
    setExtras(prev => prev.filter(x => x !== fromK));
    setHidden(prev => [...prev, fromK]);
    if (groupOf[fromK] !== undefined && caps[toK] === undefined) {
      const f = splitKey(fromK); const t = splitKey(toK);
      onReplacementsChange([...replacements, { bank_name: f.bank_name, from_product: f.product_name, to_bank_name: t.bank_name, to_product: t.product_name }]);
    }
  };
  const cap = context?.baseline?.total_boxes || 0;
  const certified = new Set(context?.certified_store_ids || []);
  const patch = (i, p) => onChange(branches.map((b, j) => (j === i ? { ...b, ...p } : b)));

  return (
    <div className="space-y-3" data-testid="master-branches-editor">
      <div className="flex flex-wrap items-center gap-2 text-xs">
        <span className={`px-2 py-1 rounded border font-semibold ${total > cap ? 'bg-rose-50 border-rose-300 text-rose-700' : 'bg-emerald-50 border-emerald-200 text-emerald-700'}`} data-testid="master-branches-total">
          Cajas asignadas {total} / {cap} contratadas
        </span>
        {Object.keys(caps).map(g => (
          <span key={g} className={`px-2 py-1 rounded border ${(used[g] || 0) > caps[g] ? 'bg-rose-50 border-rose-300 text-rose-700' : 'bg-white border-slate-200 text-slate-600'}`} data-testid={`master-medio-usage-${slugKey(g)}`}>
            {splitKey(g).product_name} <span className="text-slate-400">· {splitKey(g).bank_name}</span>: {used[g] || 0}/{caps[g]}
            {options.filter(k => k !== g && groupOf[k] === g).map(k => <span key={k} className="text-violet-600"> + {splitKey(k).product_name}</span>)}
          </span>
        ))}
      </div>
      {branches.map((b, i) => (
        <BranchCard key={b.store_id || `new-${i}`} b={b} idx={i} certified={b.store_id && certified.has(b.store_id)}
          clients={clients} options={options} caps={groupOf} onPatch={(p) => patch(i, p)} onRemove={() => onChange(branches.filter((_, j) => j !== i))} />
      ))}
      <Button type="button" size="sm" variant="outline" onClick={() => onChange([...branches, { store_id: null, name: '', client_id: defaultClientId, box_count: 0, medios: [] }])}
        className="text-indigo-600 border-indigo-200 hover:bg-indigo-50" data-testid="master-add-branch">
        <Plus size={14} className="mr-1" /><Store size={13} className="mr-1" />Agregar Sucursal
      </Button>
      <MediosPanel options={options} branches={branches} caps={groupOf} onRemove={removeMedio} />
      <AddMedioPanel banksCatalog={banksCatalog} quoteType={quoteType} existing={options} onAdd={addMedios} />
      <ReplacementsPanel options={options} replacements={replacements} onReplace={replaceMedio}
        onRemoveRecord={(i) => onReplacementsChange(replacements.filter((_, j) => j !== i))} banksCatalog={banksCatalog} quoteType={quoteType} />
    </div>
  );
};
