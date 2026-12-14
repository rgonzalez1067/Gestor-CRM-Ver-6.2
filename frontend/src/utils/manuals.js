// Catálogo de manuales descargables (public/docs) y su relación con las pantallas.
export const MANUALS = [
  { id: 'integradores', title: 'Manual de Usuario · Gestión de Integradores', desc: 'Directorio de Integradores, Proyectos de Integración, certificación, plantillas y Productos para Integración. Incluye las novedades de esta versión.', file: 'Manual_Usuario_Integradores_Dic2026.docx', tag: 'Implementación' },
  { id: 'proyectos-integracion', title: 'Manual Operativo · Proyectos de Integración', desc: 'Paso a paso del ciclo completo: apertura, seguimiento, bitácora, matriz con Confirmar Cambios, edición, suspensión, cierre y certificación.', file: 'Manual_Operativo_Proyectos_Integracion_Dic2026.docx', tag: 'Implementación' },
  { id: 'proyectos-directos', title: 'Manual Operativo · Proyectos Directos', desc: 'Creación de proyectos sin cotización: alcance, sucursales, patrocinio, integración, seriales, reel de bancos/productos, anexos y envío.', file: 'Manual_Operativo_Proyectos_Directos_Dic2026.docx', tag: 'Implementación' },
  { id: 'proyectos', title: 'Manual Operativo · Módulo de Proyectos', desc: 'Bandeja, asignaciones, Ficha Técnica, Matriz de Implementación, notificaciones, reportes de avance, bitácora y cambios de estado.', file: 'Manual_Operativo_Proyectos_Dic2026.docx', tag: 'Implementación' },
  { id: 'cotizaciones', title: 'Manual de Ventas · Cotizaciones', desc: 'Paso a paso: crear la cotización, enviarla al cliente, aprobarla, facturar, cobrar y enviar a Implementación.', file: 'Manual_Ventas_Cotizaciones_Dic2026.docx', tag: 'Ventas' },
  { id: 'equipos-reparaciones', title: 'Manual de Ventas · Equipos y Reparaciones', desc: 'Cotizaciones de Equipos y Accesorios, recepción en taller, diagnóstico, cotización de reparación, aprobación, reparación y entrega.', file: 'Manual_Ventas_Equipos_Reparaciones_Dic2026.docx', tag: 'Ventas' },
  { id: 'ventas', title: 'Manual del Equipo de Ventas · Jerarquía de Clientes', desc: 'Grupos Económicos, Marcas, RIF y Tiendas: qué se define en cada nivel y cómo se hereda hacia abajo.', file: 'Manual_Ventas_Jerarquia_Clientes_Dic2026.docx', tag: 'Ventas' },
  { id: 'api', title: 'API Externa · Contacto Inicial v1.1', desc: 'Guía de conexión para aliados (Parte A) y anexo técnico interno (Parte B). Quite la Parte B antes de compartirlo.', file: 'API_Externa_Contacto_Inicial_v1.1.docx', tag: 'Técnico' },
  { id: 'mejoras', title: 'Mejoras Gestión de Proyectos Oct–Nov 2026', desc: 'Resumen de mejoras del módulo de Proyectos.', file: 'Mejoras_Gestion_Proyectos_Oct-Nov_2026.docx', tag: 'Implementación' },
];

export const ROUTE_MANUALS = [
  ['/integrators', ['proyectos-integracion', 'integradores']],
  ['/catalogs/productos-integracion', ['integradores']],
  ['/direct-projects', ['proyectos-directos']],
  ['/projects', ['proyectos']],
  ['/quotes', ['cotizaciones', 'equipos-reparaciones']],
  ['/taller', ['equipos-reparaciones']],
  ['/grupos-economicos', ['ventas']],
  ['/marcas', ['ventas']],
  ['/clients', ['ventas']],
  ['/initial-contacts', ['api']],
];

export const manualsForPath = (path) => {
  const hit = ROUTE_MANUALS.find(([p]) => path === p || path.startsWith(`${p}/`) || (p === '/taller' && path.startsWith('/taller')));
  return hit ? hit[1].map(id => MANUALS.find(m => m.id === id)).filter(Boolean) : [];
};
