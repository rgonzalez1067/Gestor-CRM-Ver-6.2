import { useEffect, useState } from 'react';
import { toast } from 'sonner';
import { Loader2, Network, RefreshCw } from 'lucide-react';
import api from '../../utils/api';
import { Button } from '../ui/button';

const ITEMS = [
  ['grupos_economicos', 'Grupos Económicos'],
  ['marcas', 'Marcas'],
  ['referentes', 'Referentes'],
  ['productos_integracion', 'Productos para Integración'],
];
const PENDING = [
  ['rif_sin_marca', 'RIF sin Marca'],
  ['contactos_sin_referente', 'Contactos sin Referente'],
  ['integradores_sin_linea_base', 'Aplicativos sin línea base de certificación'],
];

export const StructuresRebuildCard = () => {
  const [data, setData] = useState(null);
  const [busy, setBusy] = useState(false);

  const load = () => api.get('/admin/structures/status').then((r) => setData(r.data)).catch(() => {});
  useEffect(() => { load(); }, []);

  const rebuild = async () => {
    setBusy(true);
    try {
      const { data: r } = await api.post('/admin/structures/rebuild', {}, { timeout: 600000 });
      toast.success(`Estructuras reconstruidas. Marcas creadas: ${r.steps?.marcas?.brands_created ?? 0}`);
      load();
    } catch (e) {
      toast.error(e.response?.data?.detail || 'No se pudo reconstruir');
    } finally {
      setBusy(false);
    }
  };

  const p = data?.pending || {};
  return (
    <div className="bg-white border border-slate-200 rounded-xl p-5" data-testid="structures-rebuild-card">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="font-semibold text-slate-800 flex items-center gap-2"><Network size={16} className="text-teal-600" /> Estructuras derivadas</h3>
          <p className="text-xs text-slate-500 mt-1 max-w-2xl">
            Marcas, jerarquía de sucursales, Referentes y línea base de Productos para Integración se calculan a partir de los clientes,
            contactos iniciales e integradores. Se reconstruyen solas al terminar una restauración; use este botón si restauró por partes.
          </p>
        </div>
        <Button size="sm" onClick={rebuild} disabled={busy} className="bg-teal-600 hover:bg-teal-700 text-white shrink-0" data-testid="structures-rebuild-btn">
          {busy ? <Loader2 size={14} className="mr-1 animate-spin" /> : <RefreshCw size={14} className="mr-1" />} Reconstruir ahora
        </Button>
      </div>
      <div className="grid grid-cols-2 md:grid-cols-4 gap-2 mt-4">
        {ITEMS.map(([k, l]) => (
          <div key={k} className="rounded-lg border border-slate-200 px-3 py-2" data-testid={`structures-count-${k}`}>
            <div className="text-lg font-bold text-slate-800">{(p[k] ?? '—').toLocaleString?.('es') ?? p[k]}</div>
            <div className="text-[11px] text-slate-500">{l}</div>
          </div>
        ))}
      </div>
      <div className="flex flex-wrap gap-2 mt-3 text-xs">
        {PENDING.map(([k, l]) => (
          <span key={k} className={`rounded-full border px-2.5 py-1 ${p[k] ? 'bg-amber-50 border-amber-200 text-amber-800' : 'bg-emerald-50 border-emerald-200 text-emerald-700'}`} data-testid={`structures-pending-${k}`}>
            {l}: <b>{p[k] ?? '—'}</b>
          </span>
        ))}
      </div>
      {data?.last_run?.ran_at && (
        <p className="text-[11px] text-slate-400 mt-2" data-testid="structures-last-run">
          Última reconstrucción: {new Date(data.last_run.ran_at).toLocaleString('es')} ({data.last_run.reason})
        </p>
      )}
    </div>
  );
};
