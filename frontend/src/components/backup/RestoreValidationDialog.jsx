import { useEffect, useMemo, useState } from 'react';
import { Loader2, CheckCircle2, AlertTriangle, XCircle } from 'lucide-react';
import api from '../../utils/api';
import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../ui/dialog';
import { Button } from '../ui/button';

const STATUS = {
  ok: { label: 'Completa', cls: 'bg-emerald-50 text-emerald-700 border-emerald-200' },
  incompleta: { label: 'Incompleta', cls: 'bg-amber-50 text-amber-700 border-amber-200' },
  faltante: { label: 'No restaurada', cls: 'bg-rose-50 text-rose-700 border-rose-200' },
  excedente: { label: 'Más registros', cls: 'bg-sky-50 text-sky-700 border-sky-200' },
  omitida: { label: 'No seleccionada', cls: 'bg-slate-50 text-slate-500 border-slate-200' },
  variable: { label: 'Cambia sola', cls: 'bg-slate-50 text-slate-500 border-slate-200' },
};
const ORDER = ['faltante', 'incompleta', 'excedente', 'ok', 'omitida', 'variable'];

export const RestoreValidationDialog = ({ open, onClose, jobId }) => {
  const [data, setData] = useState(null);
  const [err, setErr] = useState(null);
  const [onlyIssues, setOnlyIssues] = useState(true);

  useEffect(() => {
    if (!open) return;
    setData(null); setErr(null);
    api.get('/admin/full-backup/restore-validation', { params: jobId ? { job_id: jobId } : {} })
      .then((r) => setData(r.data))
      .catch((e) => setErr(e.response?.data?.detail || e.message));
  }, [open, jobId]);

  const rows = useMemo(() => {
    const list = (data?.collections || []).filter((r) => !onlyIssues || ['faltante', 'incompleta', 'excedente'].includes(r.status));
    return list.sort((a, b) => ORDER.indexOf(a.status) - ORDER.indexOf(b.status) || a.name.localeCompare(b.name));
  }, [data, onlyIssues]);

  return (
    <Dialog open={open} onOpenChange={(o) => !o && onClose()}>
      <DialogContent className="max-w-3xl max-h-[85vh] overflow-y-auto" data-testid="restore-validation-dialog">
        <DialogHeader><DialogTitle>Validación de la restauración</DialogTitle></DialogHeader>
        {!data && !err && <div className="py-10 text-center text-slate-500"><Loader2 className="animate-spin inline mr-2" size={16} />Comparando colecciones…</div>}
        {err && <p className="text-sm text-rose-600" data-testid="restore-validation-error">{err}</p>}
        {data && (
          <div className="space-y-3 text-sm">
            <div className={`rounded-lg border p-3 flex items-start gap-2 ${data.all_ok ? 'bg-emerald-50 border-emerald-200 text-emerald-800' : 'bg-amber-50 border-amber-200 text-amber-800'}`} data-testid="restore-validation-verdict">
              {data.all_ok ? <CheckCircle2 size={18} className="mt-0.5" /> : <AlertTriangle size={18} className="mt-0.5" />}
              <div>
                <p className="font-semibold">{data.all_ok ? 'Todas las colecciones del respaldo están completas.' : `${data.totals.faltante} colección(es) sin restaurar y ${data.totals.incompleta} incompleta(s).`}</p>
                <p className="text-xs opacity-80">
                  Estado del proceso: <b>{data.job_status}</b>{data.current_collection ? ` · última colección procesada: ${data.current_collection}` : ''}
                  {data.error ? ` · error: ${data.error}` : ''}
                </p>
              </div>
            </div>
            <div className="grid grid-cols-3 sm:grid-cols-6 gap-2 text-center">
              {ORDER.map((k) => (
                <div key={k} className={`rounded-lg border py-1.5 ${STATUS[k].cls}`} data-testid={`restore-validation-total-${k}`}>
                  <div className="text-lg font-bold">{data.totals[k]}</div>
                  <div className="text-[10px] uppercase tracking-wide">{STATUS[k].label}</div>
                </div>
              ))}
            </div>
            <label className="flex items-center gap-2 text-xs text-slate-600">
              <input type="checkbox" checked={onlyIssues} onChange={(e) => setOnlyIssues(e.target.checked)} data-testid="restore-validation-only-issues" />
              Mostrar solo colecciones con diferencias
            </label>
            <table className="w-full text-xs border border-slate-200 rounded-lg overflow-hidden" data-testid="restore-validation-table">
              <thead className="bg-slate-50 text-slate-500">
                <tr><th className="text-left px-2 py-1.5">Colección</th><th className="text-right px-2">En el respaldo</th><th className="text-right px-2">En la base</th><th className="text-right px-2">Diferencia</th><th className="px-2">Estado</th></tr>
              </thead>
              <tbody>
                {rows.length === 0 && <tr><td colSpan={5} className="text-center py-4 text-slate-400">Sin diferencias.</td></tr>}
                {rows.map((r) => (
                  <tr key={r.name} className="border-t border-slate-100" data-testid={`restore-validation-row-${r.name}`}>
                    <td className="px-2 py-1 font-mono">{r.name}</td>
                    <td className="px-2 text-right">{r.expected.toLocaleString()}</td>
                    <td className="px-2 text-right">{r.actual.toLocaleString()}</td>
                    <td className={`px-2 text-right ${r.difference < 0 ? 'text-rose-600' : r.difference > 0 ? 'text-sky-600' : 'text-slate-400'}`}>{r.difference > 0 ? '+' : ''}{r.difference.toLocaleString()}</td>
                    <td className="px-2 text-center"><span className={`inline-block border rounded px-1.5 py-0.5 ${STATUS[r.status].cls}`}>{STATUS[r.status].label}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
            {data.excluded_masters?.length > 0 && (
              <p className="text-xs text-slate-500 flex gap-1.5" data-testid="restore-validation-masters">
                <XCircle size={14} className="shrink-0 mt-0.5" />
                No vienen en el Respaldo Total y se restauran aparte desde sus respaldos de grupo: {data.excluded_masters.join(', ')}.
              </p>
            )}
            <div className="flex justify-end"><Button variant="outline" size="sm" onClick={onClose} data-testid="restore-validation-close">Cerrar</Button></div>
          </div>
        )}
      </DialogContent>
    </Dialog>
  );
};
