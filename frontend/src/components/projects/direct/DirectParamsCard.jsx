import { useEffect, useMemo, useState } from 'react';
import { Layers, Landmark, Building2, Tag, Search } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../../ui/card';
import { Input } from '../../ui/input';
import { Label } from '../../ui/label';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '../../ui/select';
import { QuoteScopeSelector } from '../../quotes/scope/QuoteScopeSelector';
import { inferTipologia } from '../../quotes/scope/scopeUtils';

const YesNo = ({ label, value, onChange, testId }) => (
  <div>
    <Label className="text-xs">{label} *</Label>
    <Select value={value ? 'si' : 'no'} onValueChange={(v) => onChange(v === 'si')}>
      <SelectTrigger className="h-10" data-testid={testId}><SelectValue /></SelectTrigger>
      <SelectContent><SelectItem value="no">No</SelectItem><SelectItem value="si">Sí</SelectItem></SelectContent>
    </Select>
  </div>
);

// RIF candidatos a Patrocinador Cliente: la rama completa bajo la selección (Grupo → sus RIF, Marca → sus RIF, RIF → los elegidos).
const sponsorCandidates = (form, clients, isScope) => {
  const rifs = (clients || []).filter(c => !c.is_branch && c.rif);
  if (!isScope) return rifs.filter(c => c.client_id === form.client_id);
  const treeIds = new Set((form.scope_tree || []).map(r => r.client_id));
  if (form.nivel_cotizacion === 'GRUPO' && form.grupo_economico_id) {
    // Incluye RIF sin grupo propio cuya Marca pertenece al grupo.
    const inGroup = rifs.filter(c => c.grupo_economico_id === form.grupo_economico_id);
    const brands = new Set([...inGroup, ...(form.scope_tree || [])].map(c => c.marca_id).filter(Boolean));
    return rifs.filter(c => c.grupo_economico_id === form.grupo_economico_id || treeIds.has(c.client_id) || (!c.grupo_economico_id && brands.has(c.marca_id)));
  }
  if (form.nivel_cotizacion === 'MARCA' && (form.scope_brand_ids || []).length) {
    const b = new Set(form.scope_brand_ids);
    return rifs.filter(c => b.has(c.marca_id) || treeIds.has(c.client_id));
  }
  return rifs.filter(c => treeIds.has(c.client_id));
};

const SponsorClientList = ({ form, set, candidates }) => {
  const [q, setQ] = useState('');
  const t = q.trim().toLowerCase();
  const list = candidates.filter(c => !t || `${c.legal_name} ${c.fantasy_name || ''} ${c.rif}`.toLowerCase().includes(t))
    .sort((a, b) => (a.legal_name || '').localeCompare(b.legal_name || '', 'es', { sensitivity: 'base' }));
  if (!candidates.length) return <p className="text-[11px] text-amber-600" data-testid="dp-sponsor-client-empty">Seleccione primero el alcance (Grupo, Marca o RIF) para listar los clientes patrocinantes.</p>;
  return (
    <div className="max-w-xl space-y-1.5" data-testid="dp-sponsor-client-list">
      <p className="text-[11px] text-slate-500">Cliente Patrocinante * <span className="text-slate-400">({candidates.length} RIF de la selección)</span></p>
      {candidates.length > 6 && (
        <div className="relative"><Search size={13} className="absolute left-2 top-1/2 -translate-y-1/2 text-slate-400" />
          <Input className="h-8 pl-7 text-xs bg-white" placeholder="Buscar RIF o razón social" value={q} onChange={e => setQ(e.target.value)} data-testid="dp-sponsor-client-search" /></div>
      )}
      <div className="max-h-48 overflow-y-auto rounded-md border border-slate-200 bg-white divide-y divide-slate-100">
        {list.map(c => {
          const on = form.sponsor_client_id === c.client_id;
          return (
            <button key={c.client_id} type="button" onClick={() => set({ sponsor_client_id: c.client_id, sponsor_client_name: c.legal_name || c.fantasy_name || '' })}
              data-testid={`dp-sponsor-client-${c.client_id}`}
              className={`w-full flex items-center gap-2 px-2.5 py-1.5 text-left text-xs transition-colors ${on ? 'bg-indigo-50' : 'hover:bg-slate-50'}`}>
              <span className={`h-3.5 w-3.5 rounded-full border shrink-0 ${on ? 'border-indigo-600 bg-indigo-600 ring-2 ring-indigo-200' : 'border-slate-300'}`} />
              <span className="font-medium text-slate-800 truncate">{c.legal_name || c.fantasy_name}</span>
              <span className="ml-auto text-[10px] text-slate-400 shrink-0">{c.rif}{c.marca_name ? ` · ${c.marca_name}` : ''}</span>
            </button>
          );
        })}
      </div>
      {form.sponsor_client_id
        ? <p className="text-[11px] font-medium text-emerald-700" data-testid="dp-sponsor-client-selected">Patrocinador: {form.sponsor_client_name}</p>
        : <p className="text-[11px] text-amber-600">Debe seleccionar el cliente patrocinante.</p>}
    </div>
  );
};

const SponsorBlock = ({ form, set, bankSelect, candidates }) => {
  // Si el cliente elegido ya no está en la rama (cambió el alcance) se limpia; con un solo RIF se toma automáticamente.
  useEffect(() => {
    if (form.patrocinador_tipo !== 'CLIENTE') return;
    const ids = candidates.map(c => c.client_id);
    const one = candidates.length === 1 ? { sponsor_client_id: candidates[0].client_id, sponsor_client_name: candidates[0].legal_name || '' } : null;
    if (form.sponsor_client_id && !ids.includes(form.sponsor_client_id)) set(one || { sponsor_client_id: '', sponsor_client_name: '' });
    else if (!form.sponsor_client_id && one) set(one);
  }, [form.patrocinador_tipo, candidates.map(c => c.client_id).join(',')]); // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <div className="rounded-md border border-slate-200 bg-slate-50/50 p-3 space-y-2" data-testid="dp-sponsor-type-block">
      <Label className="text-xs font-semibold text-slate-800">Tipo de Patrocinio *</Label>
      <div className="flex gap-2 flex-wrap" role="radiogroup">
        {[['CLIENTE', 'Patrocinada por Cliente (Directo)', Building2], ['BANCO', 'Patrocinada por Banco/Ente', Landmark]].map(([k, l, Icon]) => (
          <button key={k} type="button" role="radio" aria-checked={form.patrocinador_tipo === k} data-testid={`dp-sponsor-type-${k.toLowerCase()}`}
            onClick={() => set(k === 'CLIENTE'
              ? { patrocinador_tipo: k, sponsor_bank_id: '', sponsor_bank_name: '', sponsor_processor_id: '', sponsor_processor_name: '' }
              : { patrocinador_tipo: k, sponsor_client_id: '', sponsor_client_name: '' })}
            className={`px-3 py-1.5 rounded-md text-xs font-semibold border-2 flex items-center gap-1.5 transition-colors ${form.patrocinador_tipo === k ? 'bg-indigo-600 text-white border-indigo-700' : 'bg-white text-slate-700 border-slate-200 hover:border-indigo-400'}`}>
            <Icon size={13} /> {l}
          </button>
        ))}
      </div>
      {form.patrocinador_tipo === 'BANCO' && <div className="max-w-sm">{bankSelect}</div>}
      {form.patrocinador_tipo === 'CLIENTE' && <SponsorClientList form={form} set={set} candidates={candidates} />}
    </div>
  );
};

export const DirectParamsCard = ({ form, set, clients, quoteTypes, isPaymentGateway, isScope, clientPicker, bankSelect, onQuoteType, scopeKey }) => {
  const candidates = useMemo(() => sponsorCandidates(form, clients, isScope),
    [form.nivel_cotizacion, form.grupo_economico_id, form.scope_brand_ids, form.scope_tree, form.client_id, clients, isScope]); // eslint-disable-line react-hooks/exhaustive-deps
  const tipologia = isScope ? (form.scope_tree.length ? inferTipologia(form.scope_tree) : '') : (form.client_id ? 'Monotienda' : '');
  return (
    <Card className="border-indigo-100 shadow-sm" data-testid="dp-params-card">
      <CardHeader className="pb-3 bg-gradient-to-r from-indigo-50 to-indigo-50/30 border-b border-indigo-100 rounded-t-lg">
        <div className="flex items-center justify-between gap-2 flex-wrap">
          <CardTitle className="text-base flex items-center gap-2 text-indigo-900">
            <div className="bg-indigo-500 rounded-md p-1.5"><Layers size={14} className="text-white" /></div>
            Parámetros del Proyecto
          </CardTitle>
          {tipologia && (
            <span className="inline-flex items-center gap-1 text-xs font-bold px-2.5 py-1 rounded-full bg-amber-100 text-amber-800 border border-amber-300" data-testid="dp-tipologia-tag">
              <Tag size={12} /> {tipologia.toUpperCase()}
            </span>
          )}
        </div>
        <CardDescription className="text-xs text-indigo-700/70">Define el nivel y las sucursales; la arquitectura del proyecto se calcula automáticamente.</CardDescription>
      </CardHeader>
      <CardContent className="space-y-3 pt-4">
        <div className="grid grid-cols-2 md:grid-cols-4 gap-3">
          <div>
            <Label className="text-xs">Tipo de Proyecto *</Label>
            <Select value={form.quote_type} onValueChange={onQuoteType}>
              <SelectTrigger className="h-10" data-testid="dp-quote-type"><SelectValue /></SelectTrigger>
              <SelectContent>{quoteTypes.map((qt) => <SelectItem key={qt.id} value={qt.id}>{qt.label}</SelectItem>)}</SelectContent>
            </Select>
          </div>
          {form.quote_type === 'GATEWAY' && (
            <>
              <YesNo label="¿Incluye Link de Pago?" value={form.includes_link_pago} onChange={(v) => set({ includes_link_pago: v })} testId="dp-includes-link-pago" />
              <YesNo label="¿Incluye Tokenizador?" value={form.includes_tokenizador} onChange={(v) => set({ includes_tokenizador: v })} testId="dp-includes-tokenizador" />
            </>
          )}
          {isScope && !form.cajas_desglose && (
            <div>
              <Label className="text-xs">Cantidad de Cajas *</Label>
              <Input type="number" min="1" value={form.cantidad_cajas} data-testid="dp-cantidad-cajas"
                onChange={(e) => set({ cantidad_cajas: e.target.value === '' ? '' : Math.max(1, parseInt(e.target.value) || 1) })} />
            </div>
          )}
          {!isScope && (
            <div className="col-span-2">
              <Label className="text-xs">RIF / Razón Social *</Label>
              {clientPicker}
            </div>
          )}
        </div>
        {isScope && (
          <QuoteScopeSelector key={scopeKey} clients={clients} value={form}
            onChange={(sc) => set({ ...sc, client_id: sc.scope_tree[0]?.client_id || '', ...(sc.cajas_desglose ? { cantidad_cajas: sc.total || 0 } : {}) })} />
        )}
        <SponsorBlock form={form} set={set} bankSelect={bankSelect} candidates={candidates} />
      </CardContent>
    </Card>
  );
};
