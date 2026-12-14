"""Manual de Ventas — Equipos y Reparaciones (Dic 2026)."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual de Ventas · Equipos y Reparaciones', 'Cotizaciones de Equipos y Accesorios, Gestión de Taller y Cotizaciones de Reparación — Versión Diciembre 2026')

d.h1('Control del documento')
d.table(['Elemento', 'Detalle'], [
    ['Rutas', 'Gestión Comercial › Cotizaciones (botones Equipos y Accesorios / Reparaciones) · Gestión de Taller › Recepción de Equipos, Consulta de Taller y Auditoría de Taller'],
    ['Dirigido a', 'Ejecutivos de Ventas, Operaciones de Taller, Logística y Administración'],
    ['Relacionado', 'Manual de Ventas · Cotizaciones (flujo general, envío al cliente y aprobación)'],
], widths=[1.5, 5.0])

d.h1('1. Flujos')
d.h2('1.1 Cotización de Equipos y Accesorios')
d.table(['Paso', 'Estado', 'Acción', 'Responsable'], [
    ['1', 'Borrador', 'Crear la cotización (3 pasos)', 'Ejecutivo'],
    ['2', 'Enviada', 'Enviar al Cliente', 'Ejecutivo'],
    ['3', 'Aprobada', 'Aprobación', 'Ejecutivo / Gerencia'],
    ['4', '—', 'Logística: preasignar seriales del almacén', 'Logística'],
    ['5', 'Facturada', 'Factura / Proforma', 'Administración'],
    ['6', 'Pagada', 'Cobranza', 'Administración'],
    ['7', 'Entregada', 'Entrega (descarga los seriales del inventario)', 'Logística'],
], widths=[0.5, 1.2, 3.2, 1.6])
d.h2('1.2 Reparación en Taller')
d.table(['Paso', 'Estado cotización', 'Estado del equipo en taller', 'Acción'], [
    ['1', '—', 'Recibido', 'Recepción de Equipos'],
    ['2', 'Borrador', 'Cotizado', 'Crear Cotización de Reparación vinculando los equipos recibidos'],
    ['3', 'Enviada', 'Cotizado', 'Enviar al Cliente'],
    ['4', 'Aprobada', 'En reparación', 'Aprobación'],
    ['5', 'Reparada', 'En reparación', 'Reparación completada (preparación de factura)'],
    ['6', 'Facturada / Pagada', 'En reparación', 'Factura / Cobranza'],
    ['7', 'Entregada', 'Entregado', 'Entrega al cliente'],
], widths=[0.5, 1.5, 1.7, 2.8])
d.note('warn', 'Igual que en Implementación, ejecutar una acción saltando un paso abre la "Alerta de Flujo Irregular" y exige Motivo de la Excepción y Compromiso de Regularización.')

# 2 Equipos
d.h1('2. Crear una cotización de Equipos y Accesorios')
d.n('En Cotizaciones pulse el botón azul "Equipos y Accesorios" y elija Clientes Pymes o Clientes Corporativos.')
d.img('e_01_menu', 'Botón Equipos y Accesorios')
d.h2('2.1 Paso 1 · Identificación del Cliente')
d.img('e_01b_buscar_cliente', 'Búsqueda del cliente por RIF o nombre')
d.n('Abra el selector "Cliente *" y escriba el RIF o el nombre.')
d.n('Elija el cliente. Se muestran su razón social, RIF y dirección.')
d.img('e_02_paso1', 'Cliente seleccionado', 5.6)
d.n('Pulse "Siguiente".')
d.h2('2.2 Paso 2 · Tipo de Cotización')
d.img('e_03_paso2', 'Categorías de ítems', 5.6)
d.table(['Categoría', 'Contenido'], [
    ['Equipos Verifone', 'Pinpad P200 en Windows/Linux, licencias y garantías'],
    ['Equipos Morefun', 'Soluciones móviles en Android (POS)'],
    ['Accesorios', 'Periféricos y complementos (mouses, cables, teclados)'],
], widths=[1.8, 4.7])
d.p('Elija la categoría (se marca "Seleccionado: …") y pulse "Siguiente".')
d.h2('2.3 Paso 3 · Selección de Productos')
d.img('e_04_paso3', 'Catálogo de productos de la categoría', 5.6)
d.n('Busque el producto y pulse "Agregar". Puede agregar varios.')
d.n('En "Productos Seleccionados" ajuste Cantidad y Precio Unitario; el Total por línea se calcula solo. La papelera elimina la línea.')
d.img('e_05_items', 'Productos seleccionados con Subtotal y Total', 5.6)
d.n('Descuento (opcional): por porcentaje (%) o monto ($). Se resta del subtotal y no puede superarlo.')
d.n('Características particulares del Proyecto (opcional): texto enriquecido que se imprime en el PDF.')
d.img('e_06_totales', 'Descuento y características particulares', 5.6)
d.n('Pulse "Confirmar y Generar PDF". Revise el resumen (cliente, RIF, tipo, ítems y total) y pulse "Generar Cotización".')
d.img('e_07_confirmar', 'Confirmar Cotización', 4.0)
d.p('La cotización queda en Borrador con categoría "Equipos". Continúe con Enviar al Cliente y Aprobación como se explica en el Manual de Cotizaciones.')

d.h2('2.4 Menú de acciones de una cotización de Equipos')
d.img('e_08_menu_equipos', 'Menú de acciones: Comercial, Logística, Financiero y Entrega')
d.table(['Acción', 'Uso'], [
    ['Modificar Cotización', 'Edita la cotización (en las modificaciones se conservan y pueden agregarse descuentos)'],
    ['Enviar al Cliente / Aprobación', 'Etapa comercial'],
    ['Logística · Preasignar seriales', 'Elige el Almacén de Origen y reserva los seriales requeridos por modelo; notifica con mensaje personalizado y CC'],
    ['Factura / Proforma · Cobranza', 'Etapa financiera'],
    ['Marcar como Entregada', 'Registra la entrega: método (Entrega Personalizada con nombre, cédula y teléfono del receptor, o Envío por encomienda con courier y oficina de destino), seriales y observaciones. El nro. de factura queda como referencia de salida del inventario'],
    ['Eliminar Cotización', 'Con confirmación'],
], widths=[2.2, 4.3])
d.img('e_10_entrega', 'Entrega solicitada sin completar el pago: Alerta de Flujo Irregular', 4.0)

# 3 Taller
d.h1('3. Gestión de Taller')
d.h2('3.1 Recepción de Equipos')
d.p('Menú Gestión de Taller › Recepción de Equipos. Registra la llegada física de equipos del cliente; al confirmar, ingresan con estatus "Recibido" y se notifica al cliente y al taller.')
d.img('r_05_recepcion_vacia', 'Recepción de Equipos')
d.n('Cliente: busque por nombre o RIF (mínimo 2 caracteres) y selecciónelo.')
d.n('Equipos a recibir: elija el modelo (POS / Pinpad) y escriba los seriales (Enter para agregar; varios separados por coma) o cárguelos desde Excel. "Agregar modelo" añade otro bloque.')
d.n('Por cada serial indique Tapa, Cable y el Diagnóstico Previo (o "Otro" con la falla).')
d.n('Detalles de la recepción para Operaciones (opcional): instrucciones que se incluyen en la notificación.')
d.img('r_06_recepcion_llena', 'Recepción con cliente, modelo, seriales y detalles')
d.n('Pulse "Revisar y confirmar", verifique el resumen y "Confirmar recepción de equipos". Se genera la Nota de Recepción en PDF (descargable).')
d.note('note', 'Confirmar recepciones requiere permiso de Edición Total. El menú muestra un contador naranja con los equipos Recibidos pendientes por cotizar.')

d.h2('3.2 Consulta de Taller')
d.img('r_08_consulta_taller', 'Consulta de Taller')
d.b('Indicadores: Total, En Reparación, Entregados y Alerta (+15 días en taller).')
d.b('Filtros: búsqueda por serial, cliente, modelo o cotización; estatus; rango de fechas. Exportar Excel.')
d.b('Columnas: serial, modelo, cliente, cotización de origen, estatus, fecha de ingreso y días en taller (rojo con alerta si supera 15 días).')
d.img('r_10_historial', 'Detalle del Equipo (pulse el serial)', 3.8)
d.img('r_09_cambiar_estatus', 'Corregir Estatus / Cotización del Equipo (lápiz)', 3.6)
d.p('El lápiz permite corregir el estatus y la cotización asociada (debe ser del mismo cliente, activa o del Histórico) con motivo opcional. Queda auditado.')

d.h2('3.3 Auditoría de Taller')
d.img('r_11_auditoria', 'Auditoría de Taller')
d.p('Compara el estatus de cada equipo con el estado de su cotización. Filtre por resultado (Solo Inconsistencias / Solo Consistentes), estatus, texto y fechas, pulse "Consultar" y exporte a Excel. Ejemplo de inconsistencia: equipo "En reparación" vinculado a una cotización que no existe en Cotizaciones ni en el Histórico.')

# 4 Reparación
d.h1('4. Crear una cotización de Reparación')
d.n('En Cotizaciones pulse el botón naranja "Reparaciones".')
d.h2('4.1 Paso 1 · Cliente')
d.img('r_00_buscar_cliente', 'Búsqueda del cliente')
d.img('r_01_paso1', 'Cliente seleccionado', 5.6)
d.p('Elija el cliente que entregó los equipos y pulse "Siguiente".')
d.h2('4.2 Paso 2 · Información de la Reparación')
d.img('r_02_equipos_recibidos', 'Información de la Reparación', 5.6)
d.b('Descripción de la falla (opcional).')
d.b('Fecha estimada de entrega.')
d.b('Origen de los equipos: "Equipos en Taller" (vincular equipos ya recibidos) o "Carga manual / Excel" (modelos y seriales manuales).')
d.img('r_03_seleccion', 'Equipos recibidos del cliente vinculados', 5.6)
d.p('Con "Equipos en Taller" se listan los equipos del cliente en estatus Recibido; márquelos o use "Seleccionar todos". Si no hay, regístrelos primero en Recepción de Equipos o use la carga manual. Pulse "Siguiente".')
d.h2('4.3 Paso 3 · Servicios de reparación')
d.img('r_03b_paso3', 'Catálogo de servicios de reparación', 5.6)
d.n('Agregue los servicios (Servicio Técnico Básico POS/Pinpad, Reprogramación Contactless, etc.).')
d.n('Ajuste cantidad y precio; los iconos de la línea permiten asociar modelos y seriales al servicio.')
d.img('r_04_totales', 'Servicios seleccionados y total', 5.6)
d.n('Agregue descuento o características particulares si aplica y pulse "Confirmar y Generar PDF".')
d.p('La cotización queda en Borrador con categoría "Reparaciones" y los equipos vinculados pasan a "Cotizado".')

d.h2('4.4 Seguimiento de la reparación')
d.b('Enviar al Cliente y Aprobación: igual que las demás cotizaciones. Al aprobar, los equipos pasan a "En reparación".')
d.b('Reparación completada (cotización Aprobada): abre la Preparación de Factura con los conceptos de reparación, tasa Bs./$ (BCV) de referencia y comprobante de pago/anticipo opcional si el cliente pagó por adelantado. La cotización pasa a Reparada y se notifica a Administración.')
d.b('Factura / Proforma y Cobranza: etapa financiera.')
d.b('Entrega: registra la devolución de los equipos al cliente; pasan a "Entregado" en Consulta de Taller.')
d.b('Cierre Administrativo: cierre especial de Administración cuando corresponda.')

d.h1('5. Buenas prácticas')
for t in ['Registre siempre la recepción antes de cotizar una reparación: así el equipo queda trazable desde su ingreso.',
          'Vincule los equipos en taller a la cotización en lugar de cargarlos manualmente.',
          'Revise a diario la alerta de equipos con más de 15 días en taller.',
          'Use la Auditoría de Taller para detectar equipos con cotizaciones inexistentes o estatus inconsistentes.',
          'En equipos nuevos, preasigne seriales antes de facturar para garantizar disponibilidad.']:
    d.b(t)

d.h1('6. Preguntas frecuentes')
for q, a in [
    ('No aparecen equipos en "Equipos en Taller".', 'El cliente no tiene equipos en estatus Recibido. Regístrelos en Recepción de Equipos o use la carga manual.'),
    ('No puedo confirmar una recepción.', 'Requiere permiso de Edición Total en Gestión de Taller.'),
    ('El descuento no se aplica.', 'No puede superar el subtotal; revise el tipo (% o $).'),
    ('Un equipo figura en reparación pero su cotización no existe.', 'Corríjalo con el lápiz de Consulta de Taller indicando la cotización correcta.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Ventas_Equipos_Reparaciones_Dic2026.docx'))
