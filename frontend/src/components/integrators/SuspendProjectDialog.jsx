import { useState } from 'react';
import { toast } from 'sonner';
import { Loader2, PauseCircle } from 'lucide-react';
import api from '../../utils/api';
import { Button } from '../ui/button';
import { Textarea } from '../ui/textarea';
import { Dialog, DialogContent, DialogFooter, DialogHeader, DialogTitle } from '../ui/dialog';

const MIN = 10;

export const SuspendProjectDialog = ({ target, onClose, onDone }) => {
  const [reason, setReason] = useState('');
  const [saving, setSaving] = useState(false);
  const valid = reason.trim().length >= MIN;

  const close = () => { if (!saving) { setReason(''); onClose(); } };
  const submit = async () => {
    setSaving(true);
    try {
      await api.post(`/integrators/${target.integrator_id}/suspend`, { reason: reason.trim() });
      toast.success('Proyecto suspendido. La justificación quedó registrada en la Bitácora.');
      setReason(''); onDone();
    } catch (err) {
      toast.error(err.response?.data?.detail || 'Error al suspender el proyecto');
    } finally {
      setSaving(false);
    }
  };

  return (
    <Dialog open={!!target} onOpenChange={(o) => !o && close()}>
      <DialogContent className="max-w-lg" data-testid="suspend-project-dialog">
        <DialogHeader>
          <DialogTitle className="flex items-center gap-2"><PauseCircle size={18} className="text-amber-500" /> Suspender Proyecto de Integración</DialogTitle>
        </DialogHeader>
        <div className="space-y-2 text-sm">
          <p className="text-slate-600">
            <span className="font-semibold">{target?.name}</span>{target?.app_name ? ` — ${target.app_name}` : ''} pasará a estatus
            <span className="font-semibold text-red-600"> "Suspendido"</span> y saldrá de la vista de proyectos activos.
          </p>
          <label className="text-xs font-semibold text-slate-700">Justificación de la suspensión <span className="text-red-500">*</span></label>
          <Textarea rows={4} maxLength={1000} value={reason} onChange={(e) => setReason(e.target.value)}
            placeholder="Explique el motivo de la suspensión. Quedará registrado en la Bitácora para auditorías."
            data-testid="suspend-reason-input" />
          <div className="flex justify-between text-xs">
            <span className={valid ? 'text-slate-400' : 'text-amber-600'}>Mínimo {MIN} caracteres</span>
            <span className="text-slate-400" data-testid="suspend-reason-counter">{reason.length}/1000</span>
          </div>
        </div>
        <DialogFooter>
          <Button variant="outline" onClick={close} disabled={saving} data-testid="suspend-cancel-btn">Cancelar</Button>
          <Button onClick={submit} disabled={!valid || saving} className="bg-amber-600 hover:bg-amber-700 text-white" data-testid="suspend-confirm-btn">
            {saving && <Loader2 size={14} className="mr-1 animate-spin" />}Suspender proyecto
          </Button>
        </DialogFooter>
      </DialogContent>
    </Dialog>
  );
};
