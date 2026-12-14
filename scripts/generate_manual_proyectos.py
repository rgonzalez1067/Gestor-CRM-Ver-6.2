"""Manual Operativo — Módulo de Proyectos (Dic 2026)."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual Operativo · Módulo de Proyectos', 'Bandeja, Ficha Técnica, Matriz de Implementación, notificaciones, reportes de avance y cambios de estado — Versión Diciembre 2026')

d.h1('Control del documento')
d.table(['Elemento', 'Detalle'], [
    ['Ruta', 'Gestión de Implementación › Proyectos'],
    ['Dirigido a', 'Implementadores, Coordinadores, Gerencia de Implementación y Ejecutivos'],
    ['Origen de los proyectos', 'Cotizaciones enviadas a Implementación y Proyectos Directos (manual aparte)'],
], widths=[1.8, 4.7])

d.h1('1. Ciclo de vida y estados')
d.table(['Estado', 'Cómo se llega', 'Significado'], [
    ['Por asignar', 'Automático al crear el proyecto sin Implementador en la ficha del cliente', 'Espera asignación técnica'],
    ['Asignado', 'Automático al asignar Implementador', 'El Implementador debe iniciar la gestión'],
    ['En Gestión', 'Automático al iniciar la gestión del Implementador', 'Implementación en curso'],
    ['Congelado', 'Manual (solo desde En Gestión)', 'Pausa temporal; se reactiva a En Gestión'],
    ['Configurado en espera del Cliente', 'Manual', 'Todo listo del lado de Mega Soft; depende del cliente'],
    ['Suspendido', 'Manual', 'Detenido por decisión del cliente o del banco'],
    ['Implementado parcial', 'Manual', 'Parte de las tiendas/productos en producción'],
    ['Culminado', 'Manual', 'Implementación terminada'],
    ['Anulado', 'Manual', 'Proyecto cancelado'],
], widths=[1.9, 2.6, 2.0])
d.note('note', 'Suspendido, Implementado parcial, Culminado y Anulado se ocultan por defecto en la bandeja (filtro "Activos (ocultar cerrados)"). Culminado, Suspendido y Anulado muestran un recordatorio rojo para cerrar el Ticket en el portal.')

# 2 Bandeja
d.h1('2. Bandeja de Proyectos')
d.img('pr_01_lista', 'Bandeja de Proyectos')
d.h2('2.1 Mini tablero de avance operativo')
d.p('Dos tarjetas superiores: Avance Físico (cajas configuradas sobre cajas asignadas) y Avance Digital PVV (puntos de venta virtuales: cajas × bancos × productos). Debajo, la barra de Avance Global del portafolio filtrado.')
d.h2('2.2 Contadores por estado')
d.img('pr_02_kpis', 'Contadores por estado', 6.2)
d.p('Total, Por Asignar, Asignado, En Gestión, Congelados, Suspendido, Implementado Parcial, Culminado y Anulados. Pulse un contador para filtrar la bandeja por ese estado; al pasar el cursor se ve el desglose de avance (al día, medio, crítico).')
d.h2('2.3 Filtros')
d.img('pr_03_filtros', 'Barra de filtros', 6.2)
d.b('Buscador por cliente, RIF, razón social, grupo o número de proyecto (con sugerencias).')
d.b('Estado (Activos por defecto), Tipo de proyecto, Cobro (Todos / Cobrado / Pendiente), Avance (Al día, Medio, Crítico, Congelado).')
d.b('Chat sin leer, Patrocinador, Integrador y rango de fechas. "Limpiar" restablece todo.')
d.b('Responsable del Avance: chips Cliente, Banco, Imple y Sin responsable para ver de quién depende el avance.')
d.h2('2.4 Fila del proyecto')
d.img('pr_05_fila', 'Fila de un proyecto', 6.2)
d.p('Muestra cliente y número (PRY-AAAA-MM-NNN-XXX), ticket, tipo (VPOS, MPOS, Gateway…), etiquetas Directo / Multitienda, Responsable del Avance, sede, estado, fecha de envío a Imple y último contacto, Implementador, Generador (vendedor) y Patrocinador.')
d.img('pr_04_acciones_fila', 'Acciones de la fila', 2.4)
d.table(['Icono', 'Acción'], [
    ['Ojo', 'Abrir el Detalle del proyecto'],
    ['Globo', 'Chat del proyecto (con indicador de no leídos)'],
    ['$', 'Cobro recurrente (rojo si está pendiente)'],
    ['Flechas', 'Reasignar Implementador'],
    ['Persona +', 'Asignar Implementador'],
    ['Documento', 'Descargar la Ficha Técnica (PDF)'],
    ['Bandera', 'Compromisos gerenciales'],
    ['Lápiz', 'Edición Maestra (Super-Admin)'],
    ['Papelera', 'Enviar a la Papelera'],
], widths=[1.4, 5.1])

d.h2('2.5 Asignar o reasignar Implementador')
d.img('pr_06_asignar', 'Reasignar Proyecto', 4.2)
d.n('Pulse el icono de asignar / reasignar.')
d.n('Revise el Responsable Actual y elija el Nuevo Implementador.')
d.n('Indique Fecha y Motivo de la Reasignación (obligatorios).')
d.n('Pulse "Reasignar Proyecto". Queda en el historial de asignaciones y se notifica al nuevo responsable.')
d.h2('2.6 Reasignación Masiva')
d.img('pr_07_reasignacion_masiva', 'Reasignación Masiva de Proyectos', 4.6)
d.p('Para Coordinador, Gerente o Administrador. Elija el Implementador Origen, los proyectos y el Implementador Destino. El original queda registrado en el historial y los proyectos pasan a En proceso / reasignado.')
d.h2('2.7 Compromisos gerenciales')
d.img('pr_11_compromiso', 'Compromisos del proyecto', 4.6)
d.p('Alertas que la gerencia deja al Implementador: escriba el compromiso, la fecha límite opcional y pulse "Crear". El Implementador los ve como banner en el detalle del proyecto.')

d.h2('2.8 Herramientas de la cabecera')
d.h3('Reporte de Seguimiento')
d.img('pr_08_reporte_seguimiento', 'Reporte de Seguimiento de Proyectos')
d.p('Filtre por Implementador, Generador, fechas de envío, tipo, estado y tipo de retraso; pulse "Aplicar filtros". Muestra % de avance, días sin gestión y tipo de retraso, con resumen de críticos/medios/al día. Exporta a PDF o Excel.')
d.h3('Plantillas')
d.img('pr_09_plantillas', 'Gestionar Plantillas de Correo')
d.p('Plantillas de las notificaciones de proyectos (Nuevo Proyecto, Notificación al Cliente, al Banco, etc.): nombre, asunto y cuerpo con editor enriquecido y variables ({Nombre_Cliente}, {Rif_Cliente}, {Matriz_Contactos_Facturacion}, {Firma_Notificacion_Global}…), con Vista Previa.')
d.h3('Reporte Carga (PDF), Reporte Ediciones Maestras y Papelera')
d.b('Reporte Carga (PDF): carga de trabajo por Implementador.')
d.b('Reporte Ediciones Maestras: auditoría de cambios hechos con Edición Maestra.')
d.img('pr_10_papelera', 'Papelera de Proyectos', 5.0)
d.p('Los proyectos eliminados quedan aquí con fecha y motivo hasta que un Administrador los restaure o vacíe la papelera.')
d.h3('Edición Maestra (Super-Admin)')
d.img('pr_12_edicion_maestra', 'Edición Maestra', 5.0)
d.p('Sobrescritura directa de datos del proyecto (cliente, ticket, sede, servidor, integrador, aplicativo, montos, estado, tipo, patrocinador, generador, bancos y productos). Reconstruye las estructuras relacionadas y queda auditada.')

# 3 Detalle
d.h1('3. Detalle del Proyecto')
d.img('pd_01_detalle', 'Detalle para Implementación del Proyecto')
d.h2('3.1 Cabecera')
d.img('pd_02_cabecera', 'Cabecera y tarjetas de datos')
d.b('Estado actual y botón "Cambiar Estado"; etiqueta de tipología (Monotienda, Multitienda…).')
d.b('Fecha estimada de entrada en producción (muestra cuenta regresiva en la bandeja).')
d.b('Botones: Reporte de Avance, Otras Notificaciones, Mis Alertas y Ficha Técnica.')
d.h2('3.2 Tarjetas de datos')
d.table(['Tarjeta', 'Contenido'], [
    ['Datos del Proyecto', 'Tipo, Responsable del Avance, Ticket, N° de proyecto, cotización origen, cliente y sucursal, Grupo Económico, Nombre de Fantasía'],
    ['Implementación', 'Empresa integradora y aplicativo (editables), técnicos responsables, Nro de Cajas, Nro de PVV, modelo y patrocinador de Pinpad, patrocinador de la implementación, Implementador (con historial), servidor y tipo de comunicación'],
    ['Seriales (Implementación)', 'Seriales de equipos instalados: escriba separados por coma y pulse +, o cárguelos desde Excel'],
], widths=[1.8, 4.7])
d.h3('Responsable del Avance')
d.img('pd_19_responsable_avance', 'Responsable del Avance', 2.4)
d.p('Indique de quién depende el siguiente paso: Cliente, Banco o Imple. Alimenta los filtros de la bandeja y los reportes de retraso.')
d.img('pd_16_seriales', 'Seriales de Implementación', 2.6)

d.h2('3.3 Ficha Técnica')
d.p('Botón "Ficha Técnica" (detalle) o icono de documento (bandeja). Genera el PDF con: datos del cliente y sucursal(es), contactos consolidados de toda la jerarquía sin duplicados (Grupo > Marca > RIF > Tienda), integrador y técnicos, servidor y comunicación, matriz de bancos/productos, seriales de Pinpad y matriz de seguimiento. Es el documento de referencia del Implementador y se adjunta a las notificaciones.')

# 4 Matriz
d.h1('4. Matriz de Implementación')
d.img('pd_05_matriz', 'Matriz de Implementación')
d.p('Filas: cada Banco / Producto del proyecto. Columnas: las cuatro fases Recibido, Configurado, Testeado y En Producción, más la columna Notificaciones (envíos realizados / programados).')
d.b('En cada celda indique la cantidad procesada sobre la esperada (cajas o PVV). El círculo marca la fase completa.')
d.b('"Llenar fase" completa toda una fase de un banco con un clic.')
d.b('El avance del proyecto (% y barra) se calcula con estas cantidades y se refleja en la bandeja y en el tablero.')
d.b('En proyectos multitienda la matriz se muestra por tienda.')
d.h2('4.1 Actualización Masiva')
d.img('pd_06_actualizacion_masiva', 'Actualización Masiva de Estatus', 4.8)
d.n('Pulse "Actualización Masiva".')
d.n('Marque las fases a completar (Recibido, Configurado, Testeado, En Producción).')
d.n('Elija los Bancos/Entes y los Medios de Pago de cada banco.')
d.n('Escriba el Motivo / Justificación.')
d.n('Revise el Resumen y pulse "Aplicar cambios". Queda registrado en la Bitácora.')

# 5 Notificaciones
d.h1('5. Notificaciones')
d.h2('5.1 Notificación de Avance (Cliente)')
d.img('pd_09_notif_avance', 'Notificaciones — Cliente')
d.n('Destinatarios del proyecto: contactos de toda la jerarquía del cliente con su Nivel y Uso; filtre por uso (Taller, Imple y Equipos, Facturación, Implementación) y marque los destinatarios. La estrella marca el preferido.')
d.n('Historial de envíos: cada envío numerado (Primer Envío, Primer Recordatorio…).')
d.n('Próximo envío: plantilla sugerida según la secuencia, destinatarios principales (Para) y adicionales (CC); puede guardar grupos de CC.')
d.n('Adjunte archivos, imágenes o la Matriz y pulse enviar. Queda en Bitácora con "Ver Correo".')
d.h2('5.2 Notificación Única (Cliente y Banco)')
d.img('pd_10_notif_unica', 'Notificaciones — Cliente + Banco')
d.p('Un solo correo al cliente y a los contactos del banco patrocinante (columna derecha). Misma mecánica de destinatarios, historial y próximo envío.')
d.h2('5.3 Otras Notificaciones')
d.img('pd_12_otras_notif', 'Otras Notificaciones', 5.4)
d.p('Correo libre (ad hoc): elija destinatarios del cliente y del banco, agregue correos, escriba asunto y mensaje, use plantillas y vista previa, adjunte y envíe.')
d.h2('5.4 Mis Alertas')
d.img('pd_13_mis_alertas', 'Mis Alertas', 4.6)
d.p('Alertas personales del Implementador sobre el proyecto (recordatorios). La gerencia las ve en modo supervisión.')

# 6 Reporte de avance
d.h1('6. Reporte de Estatus / Avance')
d.img('pd_07_reporte_avance', 'Reporte de Estatus / Avance del Proyecto')
d.p('Botón "Reporte de Avance". Encabezado con cliente, ticket, proyecto, cotización, integrador, aplicativo, Implementador y fecha de asignación. Filtre por Banco, Producto o Tienda y pulse "Vista previa". Muestra el avance por fase (Recibido, Configurado, Testeado, En Producción) y el detalle por banco y producto; se exporta en PDF para enviarlo al cliente o al banco.')

# 7 Bitácora
d.h1('7. Bitácora de Seguimiento')
d.img('pd_15_bitacora', 'Registrar una gestión', 6.2)
d.n('Fecha de Ejecución y Observación / Detalle de la Gestión.')
d.n('Evidencia (opcional): imagen, PDF o correo .eml; arrastre, seleccione o pegue con Ctrl+V.')
d.n('Opcional: "Actualizar estado de avance del proyecto a AL DÍA" (requiere evidencia).')
d.n('Pulse "Guardar Gestión".')
d.img('pd_15b_bitacora_lista', 'Historial de la Bitácora', 6.2)
d.p('Pestañas Lista y Galería (evidencias). Las notificaciones enviadas aparecen automáticamente con el botón "Ver Correo".')

# 8 Cambiar estado
d.h1('8. Cambiar el Estado del Proyecto')
d.img('pd_03_cambiar_estado', 'Cambiar Estado: opciones disponibles', 4.2)
d.n('Pulse "Cambiar Estado". Solo se muestran las transiciones válidas para el estado actual (por ejemplo, Congelar solo desde En Gestión; Reactivar solo desde estados cerrados o congelados).')
d.n('Elija el Nuevo Estado.')
d.n('Indique Fecha del Cambio y Comentario de Justificación (obligatorio); anexo opcional.')
d.n('Pulse "Confirmar Cambio". Queda en Bitácora y, en Culminado / Suspendido / Anulado, aparece el recordatorio de cerrar el Ticket.')
d.img('pd_04_estado_seleccionado', 'Cambio a "Configurado en espera del Cliente" con justificación', 3.6)

d.h1('9. Proyectos de Payment Gateway / Link de Pago')
d.img('pd_18_detalle_gateway', 'Detalle de un proyecto Payment Gateway')
d.p('Mismo detalle y herramientas; la matriz trabaja con combinaciones Banco × Producto digital (PVV) en lugar de cajas físicas.')

d.h1('10. Buenas prácticas')
for t in ['Registre cada gestión en la Bitácora con evidencia; mantiene el proyecto "al día".',
          'Mantenga el Responsable del Avance actualizado (Cliente, Banco o Imple).',
          'Actualice la matriz el mismo día del avance; use Actualización Masiva para cambios grandes.',
          'Defina la fecha estimada de producción y use la secuencia de notificaciones sugerida.',
          'Justifique claramente cada cambio de estado y cierre el Ticket cuando el sistema lo recuerde.']:
    d.b(t)

d.h1('11. Preguntas frecuentes')
for q, a in [
    ('No veo un proyecto culminado.', 'El filtro por defecto oculta los cerrados. Cambie el filtro de Estado.'),
    ('No aparece la opción Congelar.', 'Solo se puede congelar desde En Gestión.'),
    ('Un contacto no aparece en la notificación.', 'Revise el filtro de Uso y que el contacto tenga correo en la ficha del cliente.'),
    ('El avance no cambia.', 'Las cantidades de la matriz deben guardarse; verifique las fases de cada banco/producto.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Operativo_Proyectos_Dic2026.docx'))
