import { CONTACT_PURPOSES, PURPOSE_LABELS } from '../../utils/contactPurposes';

const LEVEL_STYLES = {
  grupo: 'bg-violet-50 text-violet-700 border-violet-200',
  marca: 'bg-amber-50 text-amber-700 border-amber-200',
  principal: 'bg-sky-50 text-sky-700 border-sky-200',
  local: 'bg-emerald-50 text-emerald-700 border-emerald-200',
};

export const ContactLevelCell = ({ c }) => {
  if (!c.level_label) return <span className="text-slate-400">—</span>;
  return (
    <div className="flex flex-col gap-0.5" data-testid="contact-level">
      <span className={`self-start px-1.5 py-0.5 rounded border text-[10px] font-semibold ${LEVEL_STYLES[c.scope] || 'bg-slate-50 text-slate-600 border-slate-200'}`}>
        {c.level_label}
      </span>
      {c.level_name && <span className="text-[10px] text-slate-500 break-words">{c.level_name}</span>}
    </div>
  );
};

export const ContactPurposeBadges = ({ c }) => {
  const p = Array.isArray(c.purposes) ? c.purposes : [];
  if (p.length === 0) return <span className="text-[10px] text-slate-400 italic" data-testid="contact-purposes">Todos los usos</span>;
  return (
    <div className="flex flex-wrap gap-1" data-testid="contact-purposes">
      {p.map((k) => (
        <span key={k} className="px-1.5 py-0.5 rounded bg-slate-100 text-slate-700 text-[10px] font-medium">{PURPOSE_LABELS[k] || k}</span>
      ))}
    </div>
  );
};

export const ContactPurposeFilter = ({ value, onChange }) => (
  <div className="flex flex-wrap items-center gap-1.5 mb-2" data-testid="contact-purpose-filter">
    <span className="text-[10px] font-semibold text-slate-500 uppercase tracking-wide mr-1">Uso:</span>
    {[{ key: 'all', label: 'Todos' }, ...CONTACT_PURPOSES].map((p) => (
      <button key={p.key} type="button" onClick={() => onChange(p.key)}
        className={`px-2 py-0.5 rounded-full border text-[11px] transition-colors ${value === p.key ? 'bg-indigo-600 text-white border-indigo-600' : 'bg-white text-slate-600 border-slate-200 hover:border-indigo-300'}`}
        data-testid={`contact-purpose-filter-${p.key}`}>{p.label}</button>
    ))}
  </div>
);
