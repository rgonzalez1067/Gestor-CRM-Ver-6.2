import { useEffect, useState } from 'react';
import { Button } from '../ui/button';
import { Input } from '../ui/input';
import { Switch } from '../ui/switch';
import { Loader2, Mail, Send, X } from 'lucide-react';
import { toast } from 'sonner';
import api from '../../utils/api';
import { formatDateTime } from '../../utils/dateFormat';

const EMAIL = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const BASE = '/integrators-reports/certificates-monthly';

export const MonthlyReportSettings = ({ isAdmin }) => {
  const [cfg, setCfg] = useState(null);
  const [draft, setDraft] = useState('');
  const [busy, setBusy] = useState(null);
  useEffect(() => { api.get(`${BASE}/settings`).then(r => setCfg(r.data)).catch(() => setCfg(null)); }, []);
  if (!cfg) return null;

  const save = async (next) => {
    setBusy('save');
    try { const r = await api.put(`${BASE}/settings`, next); setCfg(r.data); toast.success('Envío mensual actualizado'); }
    catch (e) { toast.error(e.response?.data?.detail || 'No se pudo guardar'); } finally { setBusy(null); }
  };
  const add = () => {
    const list = draft.split(/[,;\s]+/).map(e => e.trim().toLowerCase()).filter(Boolean);
    const bad = list.filter(e => !EMAIL.test(e));
    if (bad.length) return toast.error(`Correo inválido: ${bad.join(', ')}`);
    setDraft('');
    save({ enabled: cfg.enabled, recipients: [...new Set([...cfg.recipients, ...list])] });
  };
  const sendNow = async () => {
    setBusy('send');
    try {
      const r = await api.post(`${BASE}/send-now`);
      toast[r.data.ok ? 'success' : 'warning'](r.data.ok ? `Reporte de ${r.data.month} enviado (${r.data.total} certificados)` : `Envío no confirmado (${r.data.status})`);
      setCfg(c => ({ ...c, last_result: r.data, last_sent_at: r.data.sent_at }));
    } catch (e) { toast.error(e.response?.data?.detail || 'No se pudo enviar'); } finally { setBusy(null); }
  };
  const last = cfg.last_result;

  return (
    <div className="border border-blue-100 bg-blue-50/40 rounded-lg p-3 space-y-2" data-testid="monthly-report-settings">
      <div className="flex items-center gap-2 flex-wrap">
        <Mail size={15} className="text-blue-700" />
        <p className="text-sm font-semibold text-slate-700">Envío automático mensual</p>
        <span className="text-xs text-slate-500">Día 1 de cada mes, 7:00 a. m. · reporte del mes anterior con PDF y Excel adjuntos</span>
        <div className="ml-auto flex items-center gap-2">
          <Switch checked={cfg.enabled} disabled={!isAdmin || !!busy} onCheckedChange={v => save({ enabled: v, recipients: cfg.recipients })} data-testid="monthly-report-enabled" />
          <span className={`text-xs font-medium ${cfg.enabled ? 'text-emerald-700' : 'text-slate-400'}`} data-testid="monthly-report-status">{cfg.enabled ? 'Activo' : 'Inactivo'}</span>
          {isAdmin && (
            <Button size="sm" variant="outline" className="h-7 text-xs" disabled={!!busy || !cfg.recipients.length} onClick={sendNow} data-testid="monthly-report-send-now">
              {busy === 'send' ? <Loader2 size={12} className="mr-1 animate-spin" /> : <Send size={12} className="mr-1" />}Enviar ahora
            </Button>
          )}
        </div>
      </div>
      <div className="flex flex-wrap items-center gap-1.5">
        {cfg.recipients.map(e => (
          <span key={e} className="inline-flex items-center gap-1 bg-white border border-slate-200 rounded-full px-2 py-0.5 text-xs text-slate-700" data-testid={`monthly-recipient-${e}`}>
            {e}
            {isAdmin && <button type="button" onClick={() => save({ enabled: cfg.enabled && cfg.recipients.length > 1, recipients: cfg.recipients.filter(x => x !== e) })} className="text-slate-400 hover:text-rose-600" data-testid={`monthly-recipient-remove-${e}`}><X size={11} /></button>}
          </span>
        ))}
        {!cfg.recipients.length && <span className="text-xs text-slate-400">Sin destinatarios.</span>}
        {isAdmin && (
          <div className="flex items-center gap-1">
            <Input className="h-7 text-xs w-64 bg-white" placeholder="correo@empresa.com (separe varios con coma)" value={draft}
              onChange={e => setDraft(e.target.value)} onKeyDown={e => e.key === 'Enter' && add()} data-testid="monthly-recipient-input" />
            <Button size="sm" className="h-7 text-xs" disabled={!draft.trim() || !!busy} onClick={add} data-testid="monthly-recipient-add">Agregar</Button>
          </div>
        )}
      </div>
      {last && (
        <p className="text-[11px] text-slate-500" data-testid="monthly-report-last">
          Último envío: {formatDateTime(last.sent_at)} · mes {last.month} · {last.total} certificado(s) ·{' '}
          <span className={last.ok ? 'text-emerald-700' : 'text-amber-700'}>{last.ok ? 'enviado' : last.status}</span>
        </p>
      )}
    </div>
  );
};
