import { Popover, PopoverContent, PopoverTrigger } from './ui/popover';
import { GitBranch } from 'lucide-react';

export const ConditionalSyntaxHint = () => (
  <Popover>
    <PopoverTrigger asChild>
      <button type="button" className="inline-flex items-center gap-1 text-xs text-sky-700 hover:underline mt-1" data-testid="conditional-syntax-hint">
        <GitBranch size={12} /> Texto condicional (ej. ocultar el patrocinador si es el mismo comercio)
      </button>
    </PopoverTrigger>
    <PopoverContent className="w-[460px] text-xs space-y-2" data-testid="conditional-syntax-popover">
      <p className="font-semibold text-slate-700">Bloques condicionales (Asunto y Cuerpo)</p>
      <p><code className="bg-slate-100 px-1 rounded">{'{{#si_distinto Var1 Var2}}'} … {'{{/si_distinto}}'}</code> se muestra solo si las dos variables son <b>diferentes</b>.</p>
      <p><code className="bg-slate-100 px-1 rounded">{'{{#si_igual Var1 Var2}}'} … {'{{/si_igual}}'}</code> se muestra solo si son <b>iguales</b>.</p>
      <p><code className="bg-slate-100 px-1 rounded">{'{{#si Var1}}'} … {'{{/si}}'}</code> se muestra solo si la variable tiene valor.</p>
      <p className="text-slate-500">Compara sin distinguir mayúsculas, acentos ni espacios. Escriba los nombres de las variables sin llaves.</p>
      <p className="font-semibold text-slate-700 pt-1">Ejemplo</p>
      <code className="block bg-slate-100 p-2 rounded break-words">
        {'Proyecto {Nombre_Fantasia}{{#si_distinto Nombre_Fantasia Patrocinador}} — Patrocinador: {Patrocinador}{{/si_distinto}}'}
      </code>
      <p className="text-slate-500">Si el comercio es su propio patrocinante el título queda: "Proyecto Farmatodo".</p>
    </PopoverContent>
  </Popover>
);
