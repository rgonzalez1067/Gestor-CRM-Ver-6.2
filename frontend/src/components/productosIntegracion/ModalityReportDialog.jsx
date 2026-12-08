import { useEffect, useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../ui/dialog';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { ChevronDown, ChevronRight, FileText, FileSpreadsheet, Loader2, Layers, Search } from 'lucide-react';
import { toast } from 'sonner';
import api from '../../utils/api';

const slug = (t) => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-');

const downloadPdf = async (modalidad, setBusy, ext = 'pdf') => {
  setBusy(`${modalidad || '__all'}:${ext}`);
  try {
    const r = await api.get(`/productos-integracion/reportes/modalidad/${ext}`, { params: modalidad ? { modalidad } : {}, responseType: 'blob' });
    const a = document.createElement('a');
    a.href = URL.createObjectURL(r.data);
    a.download = `Certificados_por_Modalidad${modalidad ? `_${slug(modalidad)}` : ''}.${ext}`;
    a.click();
  } catch { toast.error(`Error al generar el ${ext === 'xlsx' ? 'Excel' : 'PDF'}`); }
  finally { setBusy(null); }
};

const GroupRow = ({ g, open, onToggle, busy, setBusy, q }) => {
  const apps = q ? g.apps.filter(a => `${a.name} ${a.app_name}`.toLowerCase().includes(q)) : g.apps;
  if (q && !apps.length) return null;
  return (
    <div className="border border-slate-200 rounded-lg overflow-hidden" data-testid={`modality-group-${slug(g.modalidad)}`}>
      <div className="flex items-center gap-3 px-3 py-2 bg-slate-50">
        <button type="button" onClick={onToggle} className="flex items-center gap-2 flex-1 text-left" data-testid={`modality-toggle-${slug(g.modalidad)}`}>
          {open || q ? <ChevronDown size={14} /> : <ChevronRight size={14} />}
          <span className="font-semibold text-slate-800 text-sm">{g.modalidad}</span>
          <span className="text-xs text-slate-500">{g.integradores} integrador(es) · {g.total} aplicativo(s)</span>
        </button>
        <Button size="sm" variant="outline" className="h-7 text-xs" disabled={!!busy} onClick={() => downloadPdf(g.modalidad, setBusy, 'xlsx')} data-testid={`modality-xlsx-${slug(g.modalidad)}`}>
          {busy === `${g.modalidad}:xlsx` ? <Loader2 size={12} className="mr-1 animate-spin" /> : <FileSpreadsheet size={12} className="mr-1 text-emerald-600" />}Excel
        </Button>
        <Button size="sm" variant="outline" className="h-7 text-xs" disabled={!!busy} onClick={() => downloadPdf(g.modalidad, setBusy)} data-testid={`modality-pdf-${slug(g.modalidad)}`}>
          {busy === `${g.modalidad}:pdf` ? <Loader2 size={12} className="mr-1 animate-spin" /> : <FileText size={12} className="mr-1 text-red-600" />}PDF
        </Button>
      </div>
      {(open || q) && (
        <table className="w-full text-xs">
          <thead className="text-[10px] uppercase text-slate-400"><tr>
            <th className="text-left px-3 py-1.5">Integrador</th><th className="text-left px-3 py-1.5">Aplicativo</th>
            <th className="text-left px-3 py-1.5">Medios de Pago Certificados</th><th className="text-left px-3 py-1.5">Implementador</th>
          </tr></thead>
          <tbody>
            {apps.map(a => (
              <tr key={a.integrator_id} className="border-t border-slate-100 align-top">
                <td className="px-3 py-1.5 font-medium text-slate-800">{a.name}</td>
                <td className="px-3 py-1.5 text-slate-600">{a.app_name || '—'}{a.integration_type ? ` · ${a.integration_type}` : ''}</td>
                <td className="px-3 py-1.5 text-slate-600">{a.productos.join(', ') || '—'}</td>
                <td className="px-3 py-1.5 text-slate-500">{a.implementador || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </div>
  );
};

export const ModalityReportDialog = ({ open, onOpenChange }) => {
  const [groups, setGroups] = useState(null);
  const [expanded, setExpanded] = useState({});
  const [busy, setBusy] = useState(null);
  const [q, setQ] = useState('');
  useEffect(() => {
    if (!open) return;
    setGroups(null);
    api.get('/productos-integracion/reportes/modalidad').then(r => setGroups(r.data)).catch(() => { setGroups([]); toast.error('No se pudo cargar el reporte'); });
  }, [open]);
  const total = (groups || []).reduce((a, g) => a + g.total, 0);
  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[88vh] overflow-y-auto" data-testid="modality-report-dialog">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2"><Layers size={18} className="text-brand-blue-600" />Integradores Certificados por Modalidad de Integración</DialogTitle>
        </DialogHeader>
        <div className="flex items-center gap-2">
          <div className="relative flex-1">
            <Search size={14} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <Input className="pl-8 h-8 text-sm" placeholder="Buscar integrador o aplicativo" value={q} onChange={e => setQ(e.target.value)} data-testid="modality-report-search" />
          </div>
          <span className="text-xs text-slate-500" data-testid="modality-report-total">{total} aplicativo(s) certificados</span>
          <Button size="sm" variant="outline" className="h-8 text-xs" disabled={!!busy || !groups?.length} onClick={() => downloadPdf(null, setBusy, 'xlsx')} data-testid="modality-report-xlsx-all">
            {busy === '__all:xlsx' ? <Loader2 size={12} className="mr-1 animate-spin" /> : <FileSpreadsheet size={12} className="mr-1 text-emerald-600" />}Excel completo
          </Button>
          <Button size="sm" variant="outline" className="h-8 text-xs" disabled={!!busy || !groups?.length} onClick={() => downloadPdf(null, setBusy)} data-testid="modality-report-pdf-all">
            {busy === '__all:pdf' ? <Loader2 size={12} className="mr-1 animate-spin" /> : <FileText size={12} className="mr-1 text-red-600" />}PDF completo
          </Button>
        </div>
        {!groups ? <div className="py-10 flex justify-center"><Loader2 className="animate-spin text-slate-400" /></div> : (
          <div className="space-y-2">
            {groups.length === 0 && <p className="text-sm text-slate-400 py-6 text-center">No hay integradores certificados.</p>}
            {groups.map(g => (
              <GroupRow key={g.modalidad} g={g} q={q.trim().toLowerCase()} busy={busy} setBusy={setBusy}
                open={!!expanded[g.modalidad]} onToggle={() => setExpanded(e => ({ ...e, [g.modalidad]: !e[g.modalidad] }))} />
            ))}
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
};
