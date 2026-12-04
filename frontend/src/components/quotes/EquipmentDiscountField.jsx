import { Input } from '../ui/input';

export const calcEquipmentDiscount = (type, value, subtotal) => {
  const v = parseFloat(value) || 0;
  return type === 'percent'
    ? Math.max(0, Math.min(100, v)) * subtotal / 100
    : Math.max(0, Math.min(subtotal, v));
};

export const EquipmentDiscountField = ({ type, value, onTypeChange, onValueChange, subtotal, discountUSD, original }) => (
  <div className="rounded-lg border border-amber-200 bg-amber-50 p-3" data-testid="edit-equip-discount">
    <div className="flex items-center justify-between mb-2">
      <span className="text-sm font-bold text-amber-900">Descuento (opcional)</span>
      {original > 0 && (
        <span className="text-[11px] text-amber-700" data-testid="edit-equip-discount-original">
          Versión original: −${original.toFixed(2)}
        </span>
      )}
    </div>
    <div className="flex items-center gap-2">
      <div className="flex rounded-md border border-amber-300 overflow-hidden">
        {[['percent', '%'], ['amount', 'Monto $']].map(([val, label]) => (
          <button key={val} type="button" onClick={() => onTypeChange(val)}
            className={`px-3 py-1.5 text-xs font-semibold ${type === val ? 'bg-amber-500 text-white' : 'text-amber-700 hover:bg-amber-100'}`}
            data-testid={`edit-discount-type-${val}`}>{label}</button>
        ))}
      </div>
      <Input type="number" min={0} max={type === 'percent' ? 100 : subtotal} step="0.01" value={value}
        onChange={(e) => onValueChange(e.target.value)} className="w-32 text-sm text-right bg-white"
        placeholder={type === 'percent' ? '0 — 100' : `0 — ${subtotal.toFixed(2)}`} data-testid="edit-discount-input" />
      {discountUSD > 0 && <span className="text-xs font-semibold text-amber-800">= −${discountUSD.toFixed(2)} USD</span>}
    </div>
    <p className="text-[10px] text-amber-700 mt-1.5">El descuento se resta del subtotal antes de calcular el IVA. No puede superar el subtotal.</p>
  </div>
);
