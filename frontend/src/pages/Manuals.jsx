import { Sidebar } from '../components/Sidebar';
import { Button } from '../components/ui/button';
import { BookOpen, Download, FileText } from 'lucide-react';

const DOCS = [
  { id: 'integradores', title: 'Manual de Usuario · Gestión de Integradores', desc: 'Directorio de Integradores, Proyectos de Integración, certificación, plantillas y Productos para Integración. Incluye las novedades de esta versión.', file: 'Manual_Usuario_Integradores_Dic2026.docx', tag: 'Implementación' },
  { id: 'proyectos-integracion', title: 'Manual Operativo · Proyectos de Integración', desc: 'Paso a paso del ciclo completo: apertura, seguimiento, bitácora, matriz con Confirmar Cambios, edición, suspensión, cierre y certificación.', file: 'Manual_Operativo_Proyectos_Integracion_Dic2026.docx', tag: 'Implementación' },
  { id: 'proyectos-directos', title: 'Manual Operativo · Proyectos Directos', desc: 'Creación de proyectos sin cotización: alcance, sucursales, patrocinio, integración, seriales, reel de bancos/productos, anexos y envío.', file: 'Manual_Operativo_Proyectos_Directos_Dic2026.docx', tag: 'Implementación' },
  { id: 'proyectos', title: 'Manual Operativo · Módulo de Proyectos', desc: 'Bandeja, asignaciones, Ficha Técnica, Matriz de Implementación, notificaciones, reportes de avance, bitácora y cambios de estado.', file: 'Manual_Operativo_Proyectos_Dic2026.docx', tag: 'Implementación' },
  { id: 'cotizaciones', title: 'Manual de Ventas · Cotizaciones', desc: 'Paso a paso: crear la cotización, enviarla al cliente, aprobarla, facturar, cobrar y enviar a Implementación.', file: 'Manual_Ventas_Cotizaciones_Dic2026.docx', tag: 'Ventas' },
  { id: 'ventas', title: 'Manual del Equipo de Ventas · Jerarquía de Clientes', desc: 'Grupos Económicos, Marcas, RIF y Tiendas: qué se define en cada nivel y cómo se hereda hacia abajo.', file: 'Manual_Ventas_Jerarquia_Clientes_Dic2026.docx', tag: 'Ventas' },
  { id: 'api', title: 'API Externa · Contacto Inicial v1.1', desc: 'Guía de conexión para aliados (Parte A) y anexo técnico interno (Parte B). Quite la Parte B antes de compartirlo.', file: 'API_Externa_Contacto_Inicial_v1.1.docx', tag: 'Técnico' },
  { id: 'mejoras', title: 'Mejoras Gestión de Proyectos Oct–Nov 2026', desc: 'Resumen de mejoras del módulo de Proyectos.', file: 'Mejoras_Gestion_Proyectos_Oct-Nov_2026.docx', tag: 'Implementación' },
];

const DocCard = ({ doc }) => (
  <div className="bg-white border border-slate-200 rounded-lg p-5 flex items-start gap-4 hover:border-brand-blue-300 transition-colors" data-testid={`manual-card-${doc.id}`}>
    <div className="h-11 w-11 rounded-lg bg-blue-50 text-brand-blue-600 flex items-center justify-center shrink-0"><FileText size={22} /></div>
    <div className="flex-1 min-w-0">
      <div className="flex items-center gap-2 mb-1">
        <h2 className="font-semibold text-slate-900">{doc.title}</h2>
        <span className="text-[10px] px-2 py-0.5 rounded-full bg-slate-100 text-slate-600 font-medium">{doc.tag}</span>
      </div>
      <p className="text-sm text-slate-500">{doc.desc}</p>
      <p className="text-xs text-slate-400 mt-1">Word (.docx)</p>
    </div>
    <Button asChild className="bg-brand-green-600 hover:bg-brand-green-700 shrink-0" data-testid={`manual-download-${doc.id}`}>
      <a href={`/docs/${doc.file}`} download={doc.file}><Download size={15} className="mr-1.5" />Descargar</a>
    </Button>
  </div>
);

export default function Manuals() {
  return (
    <div className="flex page-fixed-shell bg-slate-50">
      <Sidebar />
      <main className="flex-1 overflow-y-auto" data-testid="manuals-page">
        <div className="max-w-4xl mx-auto p-6 lg:p-8">
          <h1 className="text-3xl font-bold text-slate-900 font-manrope flex items-center gap-3 mb-1"><BookOpen className="text-brand-blue-600" size={28} />Manuales y Documentos</h1>
          <p className="text-sm text-slate-500 mb-6">Pulse Descargar para guardar el documento en su equipo.</p>
          <div className="space-y-3">{DOCS.map(d => <DocCard key={d.id} doc={d} />)}</div>
        </div>
      </main>
    </div>
  );
}
