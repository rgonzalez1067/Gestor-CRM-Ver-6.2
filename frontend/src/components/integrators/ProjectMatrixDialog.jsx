import { Dialog, DialogContent, DialogHeader, DialogTitle } from '../ui/dialog';
import { Puzzle } from 'lucide-react';
import { AppMatrixTab } from './apps/AppMatrixTab';

// Matriz de Productos del proyecto (mismo componente del Directorio de Integradores).
// Los cambios quedan en borrador hasta pulsar "Confirmar Cambios"; Cancelar/cerrar los descarta.
export const ProjectMatrixDialog = ({ app, products, locked, onClose, onSaved }) => (
  <Dialog open={!!app} onOpenChange={(o) => { if (!o) onClose(); }}>
    <DialogContent className="max-w-5xl max-h-[88vh] overflow-y-auto" data-testid="project-matrix-dialog">
      <DialogHeader>
        <DialogTitle className="flex items-center gap-2 text-base">
          <Puzzle size={18} className="text-violet-600" />
          Matriz de Productos del Proyecto — <span className="text-slate-600 font-medium">{app?.name}{app?.app_name ? ` · ${app.app_name}` : ''}</span>
        </DialogTitle>
      </DialogHeader>
      {app && (
        <AppMatrixTab key={app.integrator_id} app={app} products={products} editable locked={locked} startEditing
          confirmLabel="✔ Confirmar Cambios" onCancel={onClose} onSaved={() => { onSaved(); onClose(); }} />
      )}
    </DialogContent>
  </Dialog>
);
