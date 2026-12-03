import { useRef, useState } from 'react';
import { toast } from 'sonner';
import { Download, Upload, Loader2, ShieldCheck } from 'lucide-react';
import api from '../../utils/api';
import { Button } from '../ui/button';
import { Dialog, DialogContent, DialogDescription, DialogFooter, DialogHeader, DialogTitle } from '../ui/dialog';
import { AlertDialog, AlertDialogAction, AlertDialogCancel, AlertDialogContent, AlertDialogDescription, AlertDialogFooter, AlertDialogHeader, AlertDialogTitle } from '../ui/alert-dialog';

const MODULE = 'user-permissions';

export const UsersBackupActions = ({ onRestored }) => {
  const [busy, setBusy] = useState(null);
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [mode, setMode] = useState('upsert');
  const [confirm, setConfirm] = useState(false);
  const inputRef = useRef(null);

  const backup = async () => {
    setBusy('backup');
    try {
      const { data } = await api.get(`/admin/migration/${MODULE}/export`);
      const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
      const a = document.createElement('a');
      a.href = URL.createObjectURL(blob);
      a.download = `respaldo_usuarios_${new Date().toISOString().slice(0, 16).replace(/[:T]/g, '-')}.json`;
      a.click(); URL.revokeObjectURL(a.href);
      toast.success(`Respaldo descargado: ${data.collections?.users?.documents?.length ?? 0} usuario(s) y ${data.collections?.profiles?.documents?.length ?? 0} perfil(es)`);
    } catch (e) {
      toast.error(e.response?.data?.detail || 'No se pudo generar el respaldo');
    } finally { setBusy(null); }
  };

  const pick = async (f) => {
    if (!f) return;
    setFile(f); setPreview(null); setMode('upsert'); setBusy('preview');
    const fd = new FormData(); fd.append('file', f);
    try {
      const { data } = await api.post(`/admin/migration/${MODULE}/import-preview`, fd);
      setPreview(data);
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Archivo no válido');
      setFile(null);
    } finally { setBusy(null); if (inputRef.current) inputRef.current.value = ''; }
  };

  const apply = async () => {
    setBusy('apply');
    const fd = new FormData(); fd.append('file', file); fd.append('mode', mode);
    try {
      const { data } = await api.post(`/admin/migration/${MODULE}/import-apply`, fd);
      toast.success(`Usuarios restaurados: ${data.inserted ?? 0} creados, ${data.updated ?? 0} actualizados${data.deleted ? `, ${data.deleted} eliminados` : ''}`);
      setConfirm(false); setFile(null); setPreview(null); onRestored?.();
    } catch (e) {
      toast.error(e.response?.data?.detail || 'Error al restaurar');
    } finally { setBusy(null); }
  };

  const bd = preview?.breakdown || {};
  return (
    <>
      <Button variant="outline" onClick={backup} disabled={!!busy} data-testid="users-backup-btn">
        {busy === 'backup' ? <Loader2 size={16} className="mr-2 animate-spin" /> : <Download size={16} className="mr-2" />} Respaldar usuarios
      </Button>
      <Button variant="outline" onClick={() => inputRef.current?.click()} disabled={!!busy} data-testid="users-restore-btn">
        {busy === 'preview' ? <Loader2 size={16} className="mr-2 animate-spin" /> : <Upload size={16} className="mr-2" />} Restaurar usuarios
      </Button>
      <input ref={inputRef} type="file" accept=".json,application/json" className="hidden" onChange={(e) => pick(e.target.files?.[0])} data-testid="users-restore-input" />

      <Dialog open={!!preview} onOpenChange={(o) => { if (!o) { setPreview(null); setFile(null); } }}>
        <DialogContent className="max-w-lg" data-testid="users-restore-dialog">
          <DialogHeader>
            <DialogTitle>Restaurar usuarios y perfiles</DialogTitle>
            <DialogDescription>{file?.name}</DialogDescription>
          </DialogHeader>
          <div className="space-y-3 text-sm">
            <table className="w-full text-xs border border-slate-200 rounded" data-testid="users-restore-preview">
              <thead className="bg-slate-50 text-slate-500"><tr><th className="text-left px-2 py-1">Colección</th><th className="px-2">En archivo</th><th className="px-2">Nuevos</th><th className="px-2">Actualizan</th></tr></thead>
              <tbody>
                {['profiles', 'users'].map((k) => (
                  <tr key={k} className="border-t border-slate-100">
                    <td className="px-2 py-1">{k === 'users' ? 'Usuarios' : 'Perfiles'}</td>
                    <td className="px-2 text-center">{bd[k]?.total_in_file ?? bd[k]?.total ?? '—'}</td>
                    <td className="px-2 text-center">{bd[k]?.to_create ?? '—'}</td>
                    <td className="px-2 text-center">{bd[k]?.to_update ?? '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
            <div className="space-y-2">
              {[['upsert', 'Agregar y actualizar', 'Crea los usuarios que faltan y actualiza los existentes. No borra a nadie.'],
                ['replace', 'Réplica exacta', 'Deja usuarios y perfiles idénticos al respaldo: elimina los que no estén en el archivo.']].map(([v, l, d]) => (
                <label key={v} className={`flex gap-2 border rounded-md p-2.5 cursor-pointer ${mode === v ? 'border-blue-500 bg-blue-50' : 'border-slate-200'}`} data-testid={`users-restore-mode-${v}`}>
                  <input type="radio" name="users_restore_mode" checked={mode === v} onChange={() => setMode(v)} />
                  <span><b>{l}</b><span className="block text-xs text-slate-500">{d}</span></span>
                </label>
              ))}
            </div>
            <p className="text-xs text-emerald-700 flex gap-1.5"><ShieldCheck size={14} className="shrink-0 mt-0.5" />
              Su usuario de administrador está protegido: no cambian su clave, rol, perfil ni permisos, y nunca se elimina.</p>
          </div>
          <DialogFooter>
            <Button variant="outline" onClick={() => { setPreview(null); setFile(null); }} data-testid="users-restore-cancel">Cancelar</Button>
            <Button onClick={() => setConfirm(true)} className="bg-blue-600 hover:bg-blue-700 text-white" data-testid="users-restore-continue">Restaurar</Button>
          </DialogFooter>
        </DialogContent>
      </Dialog>

      <AlertDialog open={confirm} onOpenChange={(o) => !o && setConfirm(false)}>
        <AlertDialogContent data-testid="users-restore-confirm">
          <AlertDialogHeader>
            <AlertDialogTitle>¿Confirma la restauración de usuarios?</AlertDialogTitle>
            <AlertDialogDescription>
              Modo: <b>{mode === 'replace' ? 'Réplica exacta (se eliminan los usuarios que no están en el respaldo)' : 'Agregar y actualizar'}</b>. Los usuarios restaurados conservan la clave que tenían en el respaldo.
            </AlertDialogDescription>
          </AlertDialogHeader>
          <AlertDialogFooter>
            <AlertDialogCancel data-testid="users-restore-confirm-cancel">No, revisar</AlertDialogCancel>
            <AlertDialogAction onClick={(e) => { e.preventDefault(); apply(); }} disabled={busy === 'apply'} className="bg-blue-600 hover:bg-blue-700" data-testid="users-restore-confirm-ok">
              {busy === 'apply' ? 'Restaurando…' : 'Sí, restaurar'}
            </AlertDialogAction>
          </AlertDialogFooter>
        </AlertDialogContent>
      </AlertDialog>
    </>
  );
};
