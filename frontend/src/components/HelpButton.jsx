import { useLocation, Link } from 'react-router-dom';
import { HelpCircle, Download, BookOpen } from 'lucide-react';
import { Popover, PopoverContent, PopoverTrigger } from './ui/popover';
import { manualsForPath } from '../utils/manuals';

export const HelpButton = () => {
  const { pathname } = useLocation();
  const manuals = manualsForPath(pathname);
  if (!manuals.length) return null;
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button type="button" data-testid="screen-help-btn" title="Ayuda de esta pantalla"
          className="fixed right-0 top-1/2 -translate-y-1/2 z-40 flex flex-col items-center gap-1 rounded-l-lg bg-brand-blue-600 hover:bg-brand-blue-700 text-white px-1.5 py-3 shadow-lg transition-colors">
          <HelpCircle size={16} />
          <span className="text-[10px] font-semibold tracking-wide [writing-mode:vertical-rl] rotate-180">Ayuda</span>
        </button>
      </PopoverTrigger>
      <PopoverContent side="left" align="center" className="w-96 p-0" data-testid="screen-help-popover">
        <div className="px-4 py-3 border-b bg-slate-50 rounded-t-md">
          <p className="font-semibold text-slate-900 text-sm flex items-center gap-2"><BookOpen size={15} className="text-brand-blue-600" />Ayuda de esta pantalla</p>
          <p className="text-xs text-slate-500 mt-0.5">Descargue el manual con el paso a paso y las capturas.</p>
        </div>
        <div className="p-3 space-y-2">
          {manuals.map(m => (
            <div key={m.id} className="border border-slate-200 rounded-md p-3" data-testid={`screen-help-item-${m.id}`}>
              <p className="text-sm font-medium text-slate-900">{m.title}</p>
              <p className="text-xs text-slate-500 mt-0.5 line-clamp-2">{m.desc}</p>
              <a href={`/docs/${m.file}`} download={m.file} data-testid={`screen-help-download-${m.id}`}
                className="mt-2 inline-flex items-center gap-1.5 text-xs font-semibold text-white bg-brand-green-600 hover:bg-brand-green-700 rounded px-2.5 py-1.5 transition-colors">
                <Download size={13} />Descargar manual
              </a>
            </div>
          ))}
        </div>
        <div className="px-4 py-2 border-t text-right">
          <Link to="/manuales" className="text-xs text-brand-blue-600 hover:underline" data-testid="screen-help-all-link">Ver todos los manuales</Link>
        </div>
      </PopoverContent>
    </Popover>
  );
};
