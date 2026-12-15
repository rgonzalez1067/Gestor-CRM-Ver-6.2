import { useRef } from 'react';
import * as XLSX from 'xlsx';
import { Button } from '../../ui/button';
import { FileSpreadsheet, Download } from 'lucide-react';
import { toast } from 'sonner';
import { CONTACT_ROLES } from '../ContactRoleSelect';
import { emptyCompanyContact } from './CompanyContactsReel';

const HEADERS = ['Nombre', 'Teléfono', 'Email', 'Rol'];
const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
const norm = (s) => String(s ?? '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase().trim();
const pickCol = (row, ...names) => {
  const key = Object.keys(row).find(k => names.includes(norm(k)));
  return key ? String(row[key] ?? '').trim() : '';
};
const matchRole = (r) => CONTACT_ROLES.find(x => norm(x) === norm(r)) || r;
const keyOf = (c) => norm(c.email) || `${norm(c.full_name)}|${norm(c.phone)}`;

const downloadTemplate = () => {
  const ws = XLSX.utils.aoa_to_sheet([HEADERS]);
  ws['!cols'] = [{ wch: 30 }, { wch: 16 }, { wch: 32 }, { wch: 26 }];
  const roles = XLSX.utils.aoa_to_sheet([
    ['Complete la hoja "Contactos": una fila por contacto. "Nombre" es obligatorio.'],
    ['Ejemplo:', 'María Pérez', '0414-1234567', 'maria@empresa.com', 'Contacto Principal'],
    [], ['Roles válidos'], ...CONTACT_ROLES.map(r => [r]),
  ]);
  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Contactos');
  XLSX.utils.book_append_sheet(wb, roles, 'Instrucciones');
  XLSX.writeFile(wb, 'Plantilla_Contactos_Integrador.xlsx');
};

export const CompanyContactsExcel = ({ contacts, onChange }) => {
  const inputRef = useRef(null);
  const importFile = async (e) => {
    const f = e.target.files?.[0];
    e.target.value = '';
    if (!f) return;
    try {
      const wb = /\.csv$/i.test(f.name) ? XLSX.read(await f.text(), { type: 'string' }) : XLSX.read(await f.arrayBuffer());
      const rows = XLSX.utils.sheet_to_json(wb.Sheets[wb.SheetNames[0]], { defval: '' });
      const parsed = rows.map(r => ({
        ...emptyCompanyContact(),
        full_name: pickCol(r, 'nombre', 'nombre completo', 'contacto'),
        phone: pickCol(r, 'telefono', 'tlf', 'celular'),
        email: pickCol(r, 'email', 'correo', 'correo electronico'),
        role: matchRole(pickCol(r, 'rol', 'cargo')),
      })).filter(c => c.full_name);
      if (!parsed.length) { toast.error('El archivo no tiene contactos. Use la plantilla (columna "Nombre" obligatoria)'); return; }
      const current = contacts.filter(c => c.full_name.trim());
      const seen = new Set(current.map(keyOf));
      const added = [];
      let dupes = 0;
      parsed.forEach(c => { const k = keyOf(c); if (seen.has(k)) dupes += 1; else { seen.add(k); added.push(c); } });
      const badEmails = added.filter(c => c.email && !EMAIL_RE.test(c.email)).length;
      onChange([...current, ...added].length ? [...current, ...added] : [emptyCompanyContact()]);
      toast.success(`${added.length} contacto(s) importado(s)${dupes ? ` · ${dupes} duplicado(s) omitido(s)` : ''}`);
      if (badEmails) toast.warning(`${badEmails} contacto(s) con email inválido: corríjalos antes de guardar`);
    } catch { toast.error('No se pudo leer el archivo. Use un Excel (.xlsx, .xls) o CSV'); }
  };
  return (
    <div className="flex items-center gap-2">
      <input ref={inputRef} type="file" accept=".xlsx,.xls,.csv" className="hidden" onChange={importFile} data-testid="company-contacts-excel-input" />
      <Button type="button" size="sm" variant="ghost" className="text-slate-500" onClick={downloadTemplate} data-testid="company-contacts-template-btn">
        <Download size={14} className="mr-1" /> Plantilla
      </Button>
      <Button type="button" size="sm" variant="outline" className="text-emerald-700 border-emerald-300 hover:bg-emerald-50" onClick={() => inputRef.current?.click()} data-testid="company-contacts-import-btn">
        <FileSpreadsheet size={14} className="mr-1" /> Importar Excel
      </Button>
    </div>
  );
};
