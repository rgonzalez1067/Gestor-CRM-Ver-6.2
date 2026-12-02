import { useEffect, useMemo, useState } from 'react';
import { toast } from 'sonner';
import { Loader2, Users, ArrowRight } from 'lucide-react';
import api from '../../utils/api';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '../ui/dialog';
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from '../ui/alert-dialog';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { referenteLabel } from './ReferentePicker';

const Row = ({ r, checked, onToggle, badge }) => (
  <label className={`flex items-center gap-3 border rounded-md px-3 py-2 cursor-pointer ${checked ? 'border-amber-400 bg-amber-50' : 'border-slate-200'}`} data-testid={`consolidate-source-${r.referente_id}`}>
    <input type="checkbox" checked={checked} onChange={onToggle} data-testid={`consolidate-source-check-${r.referente_id}`} />
    <span className="text-sm flex-1">{referenteLabel(r)}{!r.estatus && <span className="ml-2 text-[10px] text-slate-400">(inactivo)</span>}</span>
    {badge}
    <span className="text-xs text-slate-500 w-24 text-right">{r.contactos} contacto(s)</span>
  </label>
);

export const ConsolidateReferentesDialog = ({ source, referentes, onClose, onDone }) => {
  const [similar, setSimilar] = useState(null);
  const [sources, setSources] = useState([]);
  const [targetId, setTargetId] = useState('');
  const [q, setQ] = useState('');
  const [deactivate, setDeactivate] = useState(true);
  const [confirm, setConfirm] = useState(false);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    if (!source) return;
    setSimilar(null); setSources([source.referente_id]); setTargetId(''); setQ(''); setDeactivate(true);
    api.get(`/referentes/${source.referente_id}/similar`).then((r) => setSimilar(r.data.items)).catch(() => setSimilar([]));
  }, [source]);

  const byId = useMemo(() => Object.fromEntries(referentes.map((r) => [r.referente_id, r])), [referentes]);
  const candidates = useMemo(() => {
    const s = q.trim().toLowerCase();
    return referentes.filter((r) => r.estatus && !sources.includes(r.referente_id)
      && (!s || referenteLabel(r).toLowerCase().includes(s))).slice(0, 40);
  }, [referentes, sources, q]);
  const toggle = (id) => setSources((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]));
  const totalContacts = sources.reduce((a, id) => a + (byId[id]?.contactos || 0), 0);
  const target = byId[targetId];

  const run = async () => {
    setSaving(true);
    try {
      const { data } = await api.post('/referentes/consolidate', { target_id: targetId, source_ids: sources, deactivate_sources: deactivate });
      toast.success(`${data.contactos_reasignados} contacto(s) pasaron a «${data.destino}»; ${data.referentes_inactivados} referente(s) inactivado(s)`);
      setConfirm(false); onDone();
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Error al consolidar');
    } finally { setSaving(false); }
  };

  return (
    <>
      <Dialog open={!!source} onOpenChange={(o) => !o && onClose()}>
        <DialogContent className="max-w-3xl max-h-[88vh] overflow-y-auto" data-testid="consolidate-referentes-dialog">
          <DialogHeader>
            <DialogTitle className="flex items-center gap-2"><Users size={18} className="text-amber-600" /> Consolidar Referentes</DialogTitle>
            <DialogDescription>Marque el grupo de referentes escritos de formas distintas y elija el referente destino. Todos sus Contactos Iniciales pasarán al destino en una sola operación.</DialogDescription>
          </DialogHeader>
          <div className="grid md:grid-cols-2 gap-5">
            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase text-slate-500">1. Referentes de origen</p>
              {source && <Row r={{ ...source, ...(byId[source.referente_id] || {}) }} checked={sources.includes(source.referente_id)} onToggle={() => toggle(source.referente_id)} badge={<span className="text-[10px] bg-slate-100 text-slate-600 rounded px-1.5">seleccionado</span>} />}
              <p className="text-[11px] text-slate-500 pt-1">Nombres parecidos sugeridos:</p>
              {similar === null && <p className="text-xs text-slate-400"><Loader2 size={12} className="inline animate-spin mr-1" />Buscando similares…</p>}
              {similar?.length === 0 && <p className="text-xs text-slate-400" data-testid="consolidate-no-similar">No se encontraron nombres parecidos. Puede agregar orígenes con la casilla de cada fila en la tabla.</p>}
              <div className="space-y-1.5 max-h-72 overflow-y-auto pr-1" data-testid="consolidate-similar-list">
                {similar?.map((r) => (
                  <Row key={r.referente_id} r={{ ...r, ...(byId[r.referente_id] || {}) }} checked={sources.includes(r.referente_id)} onToggle={() => toggle(r.referente_id)}
                    badge={<span className="text-[10px] bg-amber-100 text-amber-700 rounded px-1.5">{Math.round(r.score * 100)}%</span>} />
                ))}
              </div>
            </div>
            <div className="space-y-2">
              <p className="text-xs font-semibold uppercase text-slate-500">2. Referente destino</p>
              <Input placeholder="Buscar referente destino…" value={q} onChange={(e) => setQ(e.target.value)} className="h-8" data-testid="consolidate-target-search" />
              <div className="space-y-1 max-h-80 overflow-y-auto pr-1" data-testid="consolidate-target-list">
                {candidates.map((r) => (
                  <label key={r.referente_id} className={`flex items-center gap-2 border rounded-md px-3 py-1.5 cursor-pointer text-sm ${targetId === r.referente_id ? 'border-emerald-500 bg-emerald-50' : 'border-slate-200'}`} data-testid={`consolidate-target-${r.referente_id}`}>
                    <input type="radio" name="consolidate_target" checked={targetId === r.referente_id} onChange={() => setTargetId(r.referente_id)} />
                    <span className="flex-1">{referenteLabel(r)}</span>
                    <span className="text-xs text-slate-500">{r.contactos}</span>
                  </label>
                ))}
                {candidates.length === 0 && <p className="text-xs text-slate-400">Sin resultados.</p>}
              </div>
            </div>
          </div>
          <div className="mt-3 rounded-lg bg-slate-50 border border-slate-200 px-3 py-2 text-sm flex flex-wrap items-center gap-2" data-testid="consolidate-summary">
            <b>{sources.length}</b> referente(s) · <b>{totalContacts}</b> contacto(s) <ArrowRight size={14} /> <b>{target ? target.nombre_referente : '— elija destino —'}</b>
          </div>
          <label className="flex items-center gap-2 text-sm text-slate-700 mt-1">
            <input type="checkbox" checked={deactivate} onChange={(e) => setDeactivate(e.target.checked)} data-testid="consolidate-deactivate" />
            Inactivar los referentes de origen (quedan fusionados en el destino)
          </label>
          <DialogFooter>
            <Button variant="outline" onClick={onClose} data-testid="consolidate-cancel">Cancelar</Button>
            <Button disabled={!targetId || sources.length === 0} onClick={() => setConfirm(true)} className="bg-amber-600 hover:bg-amber-700 text-white" data-testid="consolidate-submit">Consolidar</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>
      <AlertDialog open={confirm} onOpenChange={(o) => !o && setConfirm(false)}>
        <AlertDialogContent data-testid="consolidate-confirm-dialog">
          <AlertDialogHeader>
            <AlertDialogTitle>¿Confirma la consolidación?</AlertDialogTitle>
            <AlertDialogDescription>
              {totalContacts} contacto(s) de {sources.length} referente(s) pasarán a «{target?.nombre_referente}».
              {deactivate ? ' Los referentes de origen quedarán inactivos.' : ''} La operación queda registrada en la Bitácora.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel data-testid="consolidate-confirm-cancel">No, revisar</AlertDialogCancel>
            <AlertDialogAction onClick={(e) => { e.preventDefault(); run(); }} disabled={saving} className="bg-amber-600 hover:bg-amber-700" data-testid="consolidate-confirm-ok">
              {saving ? 'Consolidando…' : 'Sí, consolidar'}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </>
  );
};
