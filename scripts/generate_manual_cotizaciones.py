"""Manual de Ventas — Cotizaciones paso a paso (Dic 2026)."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual de Ventas · Cotizaciones', 'Creación, envío, aprobación y paso a Implementación — Versión Diciembre 2026')

d.h1('Control del documento')
d.table(['Elemento', 'Detalle'], [
    ['Ruta', 'Gestión Comercial › Cotizaciones'],
    ['Dirigido a', 'Ejecutivos de Ventas (Pyme y Corporativo), Gerencia Comercial y Administración'],
    ['Alcance', 'Cotizaciones de Implementación (VPOS, MPOS, Payment Gateway, Link de Pago); se mencionan Equipos y Reparaciones'],
], widths=[1.6, 4.9])

d.h1('1. Flujo de una cotización')
d.table(['Paso', 'Estado', 'Acción del menu', 'Responsable'], [
    ['1', 'Borrador', 'Crear y Guardar Cotización', 'Ejecutivo'],
    ['2', 'Enviada', 'Enviar al Cliente', 'Ejecutivo'],
    ['3', 'Aprobada', 'Aprobación', 'Ejecutivo / Gerencia'],
    ['4', 'Facturada', 'Factura / Proforma', 'Administración'],
    ['5', 'Pagada', 'Cobranza', 'Administración'],
    ['6', 'Enviada a Imple', 'Enviar a Implementación', 'Ejecutivo / Administración'],
], widths=[0.5, 1.4, 2.4, 2.2])
d.p('Cada fila de la lista muestra este avance con un indicador de pasos (círculos verdes = completados).')
d.note('warn', 'Si intenta una acción saltando un paso (por ejemplo, Enviar a Implementación con la cotización solo Aprobada), el sistema muestra "Alerta de Flujo Irregular" y exige Motivo de la Excepción y Compromiso de Regularización. Esas cotizaciones quedan marcadas como irregulares hasta regularizarse.')

# 2 Lista
d.h1('2. Pantalla de Cotizaciones')
d.img('q_01_lista', 'Cotizaciones')
d.h2('2.1 Indicadores')
d.img('q_02_kpis', 'Indicadores', 6.2)
d.p('Cotizaciones Totales, En Borrador, Enviadas, Aprobadas, Facturadas y Pagadas (según los filtros).')
d.h2('2.2 Filtros Rápidos')
d.img('q_03_filtros', 'Filtros Rápidos', 6.0)
d.p('Cliente, Grupo Económico, Estado, Categoría (Implementación, Equipos, Reparación), Segmento (Pyme/Corp), rango de fechas y Sucursal.')
d.h2('2.3 Fila de la cotización')
d.img('q_04_fila', 'Fila: número, categoría, segmento, tipo, cliente, total, estado y acciones', 6.2)
d.p('Número COT-AAAA-MM-NNN-SEDE, categoría, segmento con iniciales del creador, tipo, cliente (enlace a su ficha), total USD de inversión inicial, pasos del flujo, fecha, botón Anexos y menú de acciones (⋯).')

# 3 Crear
d.h1('3. Crear una cotización de Implementación')
d.n('Pulse el botón verde "Implementaciones" y elija Clientes Pymes o Clientes Corporativos (define la sede y las plantillas).')
d.img('q_05_nuevo_menu', 'Menú Nueva Implementación: Pymes o Corporativos')
d.p('Los botones "Equipos y Accesorios" y "Reparaciones" abren sus propios asistentes.')
d.h2('3.1 Parámetros de la Cotización')
d.img('q_06_wizard_inicio', 'Inicio: Tipo de Cotización', 5.2)
d.n('Tipo de Cotización: VPOS (Cajas), MPOS, MPOS (Imple + POS), Payment Gateway o Link de Pago/Tokenizador.')
d.img('q_07_tipos', 'Tipos de cotización')
d.n('Modelo de Precios: Modelo Convencional u Outsourcing.')
d.img('q_08_modelo_precios', 'Modelo de Precios y campos de parámetros')
d.n('Nro de Cajas y Bancos/Entes: cantidades base para el cálculo.')
d.h2('3.2 Nivel de la cotización y sucursales')
d.img('q_09_alcance', 'Nivel RIF con sus sucursales y cajas', 5.8)
d.n('"¿Cuál es el nivel de la Cotización?": Grupo Económico, Marca o RIF.')
d.n('Marque el/los RIF (buscador y Seleccionar/Quitar todas).')
d.n('Revise las sucursales (todas marcadas por defecto) y sus cajas. Modo "Desglose por tienda" o "Carga global (Nro de Cajas)". Use Marcar/Desmarcar todas por Marca o por RIF.')
d.n('La tipología (Monotienda, Multitienda, Multi-RIF) y el Total de Cajas se calculan solos.')
d.note('tip', 'Las características heredadas del cliente (ejecutivo, integrador, aplicativo, segmento) se toman de la jerarquía Grupo > Marca > RIF. Ver el Manual de Jerarquía de Clientes.')
d.h2('3.3 Opciones comerciales')
d.img('q_11_parametros', 'Pinpads, comunicación, patrocinio, IVA y Servicio Express', 5.8)
d.table(['Campo', 'Efecto'], [
    ['¿Requiere Configuración de PinPads?', 'Sí agrega "Configuración dispositivo (Pinpad o POS)" en el Setup'],
    ['Tipo de Comunicación', 'SSL, VPN o No aplica (la comunicación backend usa tarifa Outsourcing)'],
    ['Tipo de Patrocinio *', 'Patrocinada por Banco/Ente (abre la lista de Bancos y Procesadores) o por Cliente'],
    ['¿Cliente exento de IVA?', 'Sí omite el IVA en cotización y facturación'],
    ['¿Servicio Express?', 'Sí agrega el concepto "Servicio Express" al Setup'],
], widths=[2.3, 4.2])
d.img('q_10_banco_patrocinante', 'Selección de Banco o Procesador patrocinante', 4.0)
d.h2('3.4 Detalles de Integración y Hardware')
d.img('q_12_integracion', 'Empresa Integradora, aplicativo, Pinpad y entidad patrocinadora', 6.0)
d.p('Empresa Integradora * (el aplicativo se completa si tiene uno; si tiene varios se elige), Modelo de Pinpad y Entidad Patrocinadora (opcionales).')
d.h2('3.5 Selección de Medios de Pago')
d.img('q_13_productos', 'Banco y medios de pago')
d.n('Elija el Banco.')
d.n('Abra "Medios de pago", marque los productos (o "Seleccionar Todo") y pulse "Agregar a Cotización". Repita por cada banco.')
d.note('warn', 'Si el aplicativo del integrador no tiene certificado un medio de pago, el sistema advierte y lo marca "Pendiente por certificación del Integrador".')
d.h2('3.6 Set Up — Puesta en Marcha (Inversión Inicial)')
d.img('q_14_banco_producto', 'Set Up generado con conceptos base y medios de pago', 5.0)
d.p('Conceptos base (Suscripción PDV/Banco, Configuración dispositivo, Configuración PDV en MServer, Configuración Medio de Pago/Banco) y una línea por medio de pago. Por línea: cajas, bancos, tarifa y total; botones para duplicar o eliminar.')
d.img('q_15_setup', 'Subtotal y Descuento Setup', 5.0)
d.b('Descuento Setup (%): se aplica sobre el subtotal.')
d.b('Al eliminar un ítem del Setup se elimina también su recurrente relacionado.')
d.h2('3.7 Recurrentes')
d.img('q_16_recurrentes', 'Recurrentes Básicos y Otros Recurrentes', 5.0)
d.p('Recurrentes Básicos (derecho de uso de plataforma y recurrentes por medio de pago) y Otros Recurrentes (comunicación backend, procesamiento). Tarifa mensual editable, Descuento Recurrente (%) y Subtotal Recurrente Neto.')
d.h2('3.8 Totales, resumen y guardado')
d.img('q_17_totales', 'Cliente en Producción y Total General', 5.0)
d.b('¿Este cliente ya se encuentra en producción?: Sí/No.')
d.b('TOTAL GENERAL (Setup + Recurrente) en USD.')
d.img('q_18_resumen_guardar', 'Resumen ejecutivo, características y botones finales', 5.0)
d.b('Resumen de Bancos / Productos / Cantidad de cajas y Total de Terminales Virtuales.')
d.b('Características particulares del proyecto (texto enriquecido que se imprime en el PDF).')
d.b('¿Incluir Costos Recurrentes en el PDF?: Sí/No.')
d.b('Previsualizar PDF, Exportar PDF y Guardar Cotización (queda en Borrador).')

# 4 Menu
d.h1('4. Menú de acciones (⋯)')
d.img('q_19_menu_borrador', 'Menú de una cotización en Borrador')
d.table(['Grupo', 'Acción', 'Uso'], [
    ['—', 'Modificar Cotización', 'Editar, o crear una versión modificada si ya fue enviada (se conservan descuentos)'],
    ['Comercial', 'Enviar al Cliente', 'Envía el PDF a los contactos de la ficha'],
    ['Comercial', 'Aprobación', 'Registra la aprobación del cliente'],
    ['Financiero', 'Factura / Proforma', 'Instrucción de facturación (tasa BCV, conceptos, detalle por banco)'],
    ['Financiero', 'Cobranza', 'Registra el pago'],
    ['Financiero', 'Cierre Administrativo', 'Cierre especial por Administración'],
    ['—', 'Enviar a Implementación', 'Crea el proyecto en el módulo Proyectos'],
    ['—', 'Eliminar Cotización', 'Borra la cotización (con confirmación)'],
], widths=[1.1, 1.9, 3.5])
d.p('Las acciones no disponibles para el estado actual aparecen deshabilitadas.')
d.img('q_20_menu_enviada', 'Menú de una cotización Enviada')

# 5 Enviar
d.h1('5. Enviar al Cliente')
d.img('q_22_enviar_cliente', 'Seleccionar Destinatarios', 4.4)
d.n('Elija "Enviar al Cliente".')
d.n('Marque los contactos de la ficha del cliente (se filtran por su uso: Cotizaciones de Imple y Equipos). Si no hay contactos con correo puede continuar y agregarlos manualmente.')
d.n('Pulse "Continuar", personalice el mensaje, agregue CC o adjuntos y envíe.')
d.p('La cotización pasa a Enviada y el envío queda en su bitácora de flujo.')

# 6 Aprobación
d.h1('6. Aprobación')
d.img('q_23_aprobacion', 'Personalizar Comunicación de la Aprobación', 5.0)
d.n('Elija "Aprobación" en una cotización Enviada.')
d.n('Escriba un mensaje personalizado (opcional, máx. 1500 caracteres), destinatarios adicionales (CC) y adjuntos (PDF, imágenes, Excel; máx. 10 MB en total), por ejemplo la orden de compra del cliente.')
d.n('Pulse "Continuar" y confirme. La cotización pasa a Aprobada y se notifica a los destinatarios configurados.')
d.note('note', 'Si el total guardado difiere del recalculado, la ventana de aprobación muestra una advertencia con ambos montos para revisarlos antes de aprobar. Si la cotización ya estaba aprobada, el sistema lo informa sin duplicar la aprobación.')

# 7 Facturación y cobro
d.h1('7. Factura / Proforma y Cobranza')
d.b('Factura / Proforma: Administración registra la Instrucción de Facturación (tasa Bs./$ BCV y su fuente, conceptos Hardware y Software / Consultoría, montos en $ y Bs., detalle de cada medio de pago por banco). La cotización pasa a Facturada.')
d.b('Cobranza: se registra el pago recibido y la cotización pasa a Pagada.')

# 8 Imple
d.h1('8. Enviar a Implementación')
d.img('q_21_menu_aprobada', 'Menú de una cotización Aprobada')
d.p('Desde una cotización Pagada (flujo regular) elija "Enviar a Implementación": se crea el proyecto con su Ficha Técnica y se notifica a Implementación. Según la ficha del cliente, el proyecto queda Asignado al Implementador o Por Asignar.')
d.img('q_24_enviar_impl', 'Alerta de Flujo Irregular', 4.2)
d.p('Si la cotización aún no está Pagada, aparece la Alerta de Flujo Irregular: escriba el Motivo de la Excepción y la fecha de Compromiso de Regularización, y pulse "Confirmar Acción". Si la cotización ya fue enviada a Implementación, el sistema lo informa y no crea un proyecto duplicado.')

d.h1('9. Buenas prácticas')
for t in ['Verifique la jerarquía del cliente (Grupo, Marca, RIF y tiendas) antes de cotizar.',
          'Use el nivel Grupo o Marca para cotizaciones que abarcan varias razones sociales.',
          'Revise la advertencia de certificación de medios de pago con el integrador.',
          'Use Previsualizar PDF antes de enviar.',
          'Respete el flujo; si debe saltar un paso, documente el motivo y cumpla el compromiso.']:
    d.b(t)

d.h1('10. Preguntas frecuentes')
for q, a in [
    ('No puedo enviar al cliente: no hay contactos.', 'Agregue contactos con correo y uso "Cotizaciones de Imple y Equipos" en la ficha del cliente, o agréguelos manualmente.'),
    ('La acción aparece en gris.', 'No corresponde al estado actual; complete el paso anterior.'),
    ('Mi cotización aparece como irregular.', 'Se ejecutó una acción fuera de flujo; complete el paso faltante antes de la fecha de compromiso.'),
    ('Eliminé un ítem del Setup y desapareció un recurrente.', 'Es lo esperado: el recurrente relacionado se elimina junto con su ítem de Setup.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Ventas_Cotizaciones_Dic2026.docx'))
