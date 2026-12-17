import { useCallback, useEffect, useState } from 'react';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../ui/dialog';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Award, Download, FileSpreadsheet, FileText, Loader2, Search } from 'lucide-react';
import { toast } from 'sonner';
import api from '../../utils/api';
import { formatDateTime } from '../../utils/dateFormat';
import { CertificatesChart } from './CertificatesChart';
import { MonthlyReportSettings } from './MonthlyReportSettings';

const STATUS_CLS = { Vigente: 'bg-emerald-50 text-emerald-700', 'Versión anterior': 'bg-slate-100 text-slate-600', Anulado: 'bg-rose-50 text-rose-700' };

const saveBlob = (blob, name) => {
  const a = document.createElement('a');
  a.href = URL.createObjectURL(blob);
  a.download = name;
  a.click();
};

const CertRow = ({ r }) => {
  const [busy, setBusy] = useState(false);
  const open = async () => {
    setBusy(true);
    try {
      const res = await api.get(`/integrators/certificates/${r.certificate_id}/download`, { responseType: 'blob' });
      saveBlob(res.data, `Certificado_${r.integrator}_${r.app_name || ''}.pdf`.replace(/\s+/g, '_'));
    } catch { toast.error('No se pudo descargar el certificado'); } finally { setBusy(false); }
  };
  return (
    <tr className="border-t border-slate-100 align-top hover:bg-slate-50/60" data-testid={`cert-issued-row-${r.certificate_id}`}>
      <td className="px-2 py-1.5 whitespace-nowrap text-slate-600">{formatDateTime(r.issued_at)}</td>
      <td className="px-2 py-1.5"><div className="font-medium text-slate-800">{r.integrator}</div>{r.rif && <div className="text-[10px] text-slate-400">{r.rif}</div>}</td>
      <td className="px-2 py-1.5 text-slate-700">{r.app_name || '—'}<div className="text-[10px] text-slate-400">{[r.integration_type, r.modality, r.component].filter(Boolean).join(' · ')}</div></td>
      <td className="px-2 py-1.5 text-slate-600">{r.products.join(', ') || '—'}</td>
      <td className="px-2 py-1.5 text-slate-500">{r.implementador || '—'}<div className="text-[10px] text-slate-400">{r.origin}</div></td>
      <td className="px-2 py-1.5"><span className={`px-1.5 py-0.5 rounded text-[10px] font-medium ${STATUS_CLS[r.status] || 'bg-slate-100 text-slate-600'}`}>{r.status}</span></td>
      <td className="px-2 py-1.5">
        <Button size="icon" variant="ghost" className="h-7 w-7" title="Descargar certificado" onClick={open} disabled={busy} data-testid={`cert-issued-download-${r.certificate_id}`}>
          {busy ? <Loader2 size={13} className="animate-spin" /> : <Download size={13} />}
        </Button>
      </td>
    </tr>
  );
};

export const CertificatesIssuedDialog = ({ open, onOpenChange, isAdmin }) => {
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');
  const [q, setQ] = useState('');
  const [rows, setRows] = useState(null);
  const [busy, setBusy] = useState(null);
  const params = useCallback(() => Object.fromEntries(Object.entries({ date_from: from, date_to: to }).filter(([, v]) => v)), [from, to]);

  useEffect(() => {
    if (!open) return;
    if (from && to && from > to) { setRows([]); return; }
    setRows(null);
    api.get('/integrators-reports/certificates-issued', { params: params() })
      .then(r => setRows(r.data)).catch(() => { setRows([]); toast.error('No se pudo cargar el reporte'); });
  }, [open, from, to, params]);

  const term = q.trim().toLowerCase();
  const shown = (rows || []).filter(r => !term || `${r.integrator} ${r.rif} ${r.app_name} ${r.implementador}`.toLowerCase().includes(term));
  const download = async (ext) => {
    setBusy(ext);
    try {
      const r = await api.get(`/integrators-reports/certificates-issued/${ext}`, { params: params(), responseType: 'blob' });
      saveBlob(r.data, `Certificados_Emitidos${from ? `_${from}` : ''}${to ? `_${to}` : ''}.${ext}`);
    } catch { toast.error(`Error al generar el ${ext === 'xlsx' ? 'Excel' : 'PDF'}`); } finally { setBusy(null); }
  };

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-6xl max-h-[90vh] overflow-y-auto" data-testid="certs-issued-dialog">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2"><Award size={18} className="text-amber-600" />Certificados Emitidos</DialogTitle>
        </DialogHeader>
        {open && <CertificatesChart />}
        {open && <MonthlyReportSettings isAdmin={isAdmin} />}
        <div className="flex flex-wrap items-end gap-2">
          <label className="text-xs text-slate-500">Desde<Input type="date" className="h-8 text-sm w-40" value={from} max={to || undefined} onChange={e => setFrom(e.target.value)} data-testid="certs-issued-from" /></label>
          <label className="text-xs text-slate-500">Hasta<Input type="date" className="h-8 text-sm w-40" value={to} min={from || undefined} onChange={e => setTo(e.target.value)} data-testid="certs-issued-to" /></label>
          {(from || to) && <Button size="sm" variant="ghost" className="h-8 text-xs" onClick={() => { setFrom(''); setTo(''); }} data-testid="certs-issued-clear">Limpiar fechas</Button>}
          <div className="relative flex-1 min-w-[200px]">
            <Search size={14} className="absolute left-2.5 top-1/2 -translate-y-1/2 text-slate-400" />
            <Input className="pl-8 h-8 text-sm" placeholder="Buscar integrador, RIF, aplicativo o implementador" value={q} onChange={e => setQ(e.target.value)} data-testid="certs-issued-search" />
          </div>
          <span className="text-xs text-slate-500 pb-2" data-testid="certs-issued-total">{shown.length} certificado(s)</span>
          <Button size="sm" variant="outline" className="h-8 text-xs" disabled={!!busy || !rows?.length} onClick={() => download('xlsx')} data-testid="certs-issued-xlsx">
            {busy === 'xlsx' ? <Loader2 size={12} className="mr-1 animate-spin" /> : <FileSpreadsheet size={12} className="mr-1 text-emerald-600" />}Excel
          </Button>
          <Button size="sm" variant="outline" className="h-8 text-xs" disabled={!!busy || !rows?.length} onClick={() => download('pdf')} data-testid="certs-issued-pdf">
            {busy === 'pdf' ? <Loader2 size={12} className="mr-1 animate-spin" /> : <FileText size={12} className="mr-1 text-red-600" />}PDF
          </Button>
        </div>
        {from && to && from > to && <p className="text-xs text-rose-600" data-testid="certs-issued-range-error">La fecha "Desde" no puede ser posterior a "Hasta".</p>}
        {!rows ? <div className="py-10 flex justify-center"><Loader2 className="animate-spin text-slate-400" /></div> : (
          <table className="w-full text-xs">
            <thead className="text-[10px] uppercase text-slate-400 bg-slate-50"><tr>
              {['Emitido', 'Integrador', 'Aplicativo', 'Medios de Pago', 'Implementador / Origen', 'Estado', ''].map(h => <th key={h} className="text-left px-2 py-1.5">{h}</th>)}
            </tr></thead>
            <tbody>
              {shown.map(r => <CertRow key={r.certificate_id} r={r} />)}
              {!shown.length && <tr><td colSpan={7} className="text-center text-slate-400 py-8" data-testid="certs-issued-empty">No hay certificados emitidos en ese rango.</td></tr>}
            </tbody>
          </table>
        )}
      </DialogContent>
    </Dialog>
  );
};
