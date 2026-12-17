import { useEffect, useState } from 'react';
import { Bar, BarChart, CartesianGrid, Legend, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { Loader2 } from 'lucide-react';
import api from '../../utils/api';

const MONTHS = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun', 'Jul', 'Ago', 'Sep', 'Oct', 'Nov', 'Dic'];
const COLORS = ['#1e40af', '#059669', '#d97706', '#7c3aed', '#dc2626', '#0891b2', '#db2777', '#65a30d', '#475569', '#ea580c'];

export const CertificatesChart = ({ refreshKey }) => {
  const [data, setData] = useState(null);
  useEffect(() => {
    api.get('/integrators-reports/certificates-chart').then(r => setData(r.data)).catch(() => setData({ implementers: [], total: 0 }));
  }, [refreshKey]);
  if (!data) return <div className="h-48 flex items-center justify-center"><Loader2 className="animate-spin text-slate-300" /></div>;
  const thisMonth = new Date().getFullYear() === data.year ? new Date().getMonth() + 1 : 12;
  const rows = MONTHS.slice(0, thisMonth).map((m, i) => Object.fromEntries([['mes', m], ...data.implementers.map(x => [x.name, x.counts[i]])]));
  return (
    <div className="border border-slate-200 rounded-lg p-3" data-testid="certs-chart">
      <div className="flex items-baseline justify-between mb-1">
        <p className="text-sm font-semibold text-slate-700">Emisiones por mes e implementador · {data.year}</p>
        <p className="text-xs text-slate-500" data-testid="certs-chart-total">{data.total} certificado(s) en el año</p>
      </div>
      {!data.total ? <p className="text-xs text-slate-400 py-8 text-center">Sin emisiones en el año en curso.</p> : (
        <ResponsiveContainer width="100%" height={210}>
          <BarChart data={rows} margin={{ top: 6, right: 8, left: -18, bottom: 0 }}>
            <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e2e8f0" />
            <XAxis dataKey="mes" tick={{ fontSize: 11 }} />
            <YAxis allowDecimals={false} tick={{ fontSize: 11 }} />
            <Tooltip contentStyle={{ fontSize: 12 }} />
            <Legend wrapperStyle={{ fontSize: 11 }} />
            {data.implementers.map((x, i) => <Bar key={x.name} dataKey={x.name} stackId="a" fill={COLORS[i % COLORS.length]} />)}
          </BarChart>
        </ResponsiveContainer>
      )}
    </div>
  );
};
