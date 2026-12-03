import { AlertTriangle } from 'lucide-react';

const slug = (t) => String(t).toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[^a-z0-9]+/g, '-').replace(/(^-|-$)/g, '');

export const BillingDiffAlert = ({ diffs }) => {
  if (!diffs?.length) return null;
  const saved = diffs.reduce((a, d) => a + d.saved, 0);
  const recalc = diffs.reduce((a, d) => a + d.recalculated, 0);
  return (
    <div className="mb-3 rounded-lg border border-amber-300 bg-amber-50 p-3" data-testid="billing-diff-alert">
      <div className="flex items-start gap-2 mb-2">
        <AlertTriangle size={16} className="text-amber-600 mt-0.5 shrink-0" />
        <p className="text-xs text-amber-900">
          <strong>Diferencias detectadas:</strong> el total guardado en la cotización no coincide con el recalculado
          con las tarifas y cantidades vigentes. La facturación usará el <strong>monto recalculado</strong>.
        </p>
      </div>
      <table className="w-full text-xs">
        <thead>
          <tr className="text-amber-800">
            <th className="text-left font-medium py-1">Concepto</th>
            <th className="text-right font-medium py-1">Guardado ($)</th>
            <th className="text-right font-medium py-1">Recalculado ($)</th>
            <th className="text-right font-medium py-1">Diferencia ($)</th>
          </tr>
        </thead>
        <tbody>
          {diffs.map((d) => (
            <tr key={d.name} className="border-t border-amber-200" data-testid={`billing-diff-row-${slug(d.name)}`}>
              <td className="py-1 text-slate-800">{d.name}</td>
              <td className="py-1 text-right font-mono text-slate-600">{d.saved.toFixed(2)}</td>
              <td className="py-1 text-right font-mono text-slate-900 font-semibold">{d.recalculated.toFixed(2)}</td>
              <td className="py-1 text-right font-mono text-amber-700">{(d.recalculated - d.saved).toFixed(2)}</td>
            </tr>
          ))}
          <tr className="border-t border-amber-300 font-semibold" data-testid="billing-diff-total">
            <td className="py-1">Total afectado</td>
            <td className="py-1 text-right font-mono">{saved.toFixed(2)}</td>
            <td className="py-1 text-right font-mono">{recalc.toFixed(2)}</td>
            <td className="py-1 text-right font-mono text-amber-700">{(recalc - saved).toFixed(2)}</td>
          </tr>
        </tbody>
      </table>
    </div>
  );
};

export const BankDetailRows = ({ item, rateNum }) => {
  const banks = Object.values(item.banks || {});
  if (!banks.length) return null;
  return banks.map((b) => {
    const bs = b.total_usd * rateNum;
    return (
      <tr key={`${item.name}-${b.bank}`} className="bg-slate-50/60 border-b border-slate-100"
        data-testid={`bank-detail-row-${slug(item.name)}-${slug(b.bank)}`}>
        <td className="pl-8 pr-3 py-1 text-[11px] text-slate-500">↳ {b.bank}</td>
        <td className="px-3 py-1 text-center text-[11px] text-slate-500">{b.quantity}</td>
        <td className="px-3 py-1 text-right font-mono text-[11px] text-slate-600">${b.total_usd.toFixed(2)}</td>
        <td className="px-3 py-1"></td>
        <td className="px-3 py-1"></td>
        <td className="px-3 py-1 text-right font-mono text-[11px] text-slate-600 whitespace-nowrap">
          {rateNum > 0 ? `Bs. ${bs.toFixed(2)}` : '—'}
        </td>
      </tr>
    );
  });
};
