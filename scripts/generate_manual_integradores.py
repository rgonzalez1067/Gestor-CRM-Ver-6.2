"""Manual de Usuario — Módulo Integradores + Productos para Integración (Dic 2026)."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual de Usuario · Gestión de Integradores', 'Directorio, Proyectos de Integración, Certificación y Productos para Integración — Versión Diciembre 2026')

d.h1('Control del documento')
d.table(['Elemento', 'Detalle'], [
    ['Módulo', 'Gestión de Implementación › Integradores  ·  Catálogos › Productos para Integración'],
    ['Versión del sistema', 'Diciembre 2026'],
    ['Dirigido a', 'Gerentes y Coordinadores de Implementación, Implementadores, Gestores de Integradores y Administradores'],
    ['Convenciones', 'NUEVO = función agregada en esta versión · MEJORADO = función existente con cambios relevantes'],
], widths=[1.7, 4.8])

d.h1('Novedades de esta versión')
d.p('Resumen de las funciones nuevas y mejoradas. Cada una se explica en detalle en su sección y se marca con la etiqueta correspondiente.')
d.table(['Tipo', 'Función', 'Qué cambia', 'Sección'], [
    ['NUEVO', 'Directorio de Integradores', 'Las Empresas Integradoras (padre) agrupan sus Aplicativos (hijos). Ficha de empresa con RIF escaneado y Reel de Contactos Corporativos.', '3'],
    ['NUEVO', 'Ficha del Aplicativo', 'Pestañas Datos Técnicos, Matriz de Productos, Contactos Técnicos y Certificados con histórico y Expediente Digital.', '3.4'],
    ['MEJORADO', 'Proyectos de Integración', 'Solo proyectos activos (sin certificados); filtro rápido por Tipo de Proyecto; KPIs con iconos; Acciones fijas a la izquierda; sin columnas Categoría y Cert.', '4'],
    ['NUEVO', 'Matriz con "Confirmar Cambios"', 'Los cambios de la matriz son un borrador hasta pulsar Confirmar Cambios; Cancelar los descarta. Todo cambio confirmado queda en la auditoría.', '4.4'],
    ['NUEVO', 'Transiciones S → P y R → C', 'El Implementador puede retirar un producto solicitado (S → P) o decidir no recertificar (R → C). Esos productos no se imprimen en el certificado.', '4.4'],
    ['MEJORADO', 'Cierre de Proyecto', 'Selector múltiple de destinatarios principales (Para), envío correcto por SMTP, certificado solo con los productos del proyecto.', '4.9'],
    ['NUEVO', 'Reemisión con justificación', 'Toda reemisión de certificado exige una justificación que queda en la Bitácora. Cambios de datos clave (nombre del aplicativo, empresa, componente/versión) marcan el certificado como desactualizado.', '3.4.4'],
    ['NUEVO', 'Suspender / Reactivar', 'Suspensión con justificación obligatoria y nuevo permiso especial "Suspender/Reactivar Proyectos de Integración".', '4.10'],
    ['NUEVO', 'Mantenimiento del Directorio', 'Eliminar empresas vacías, reconstruir certificados históricos y cargar certificados en lote (ZIP).', '3.5'],
    ['NUEVO', 'Reportes de Productos para Integración', 'Certificados por Modalidad e Integradores certificados por producto, ambos en PDF y Excel.', '6'],
], widths=[0.8, 1.6, 3.4, 0.7])

d.h1('1. Acceso al módulo')
d.p('Menú lateral › Gestión de Implementación › Integradores. La pantalla "Gestión de Integradores" tiene dos partes:')
d.b('Barra de opciones superior (botones Resumen, Plantillas, Certificado, Vaciar BD, Comunicación Masiva, Importar, Excel, PDF y Nuevo Proyecto de Integración).')
d.b('Dos pestañas de trabajo: Directorio de Integradores y Proyectos de Integración.')
d.note('note', 'Los botones visibles dependen de su perfil. Las funciones restringidas se indican en cada sección y en el capítulo 7 (Permisos).')

# ---------------- 2. Barra de opciones
d.h1('2. Barra de opciones (menú superior)')
d.img('int_20_barra', 'Barra de opciones del módulo Integradores', 6.3)
d.p('Cada botón se describe por separado a continuación.')

d.h2('2.1 Resumen')
d.p('Abre el "Resumen de Integraciones": una lista consolidada de todos los aplicativos agrupada por Fase, por Producto o por Modalidad (selector "Agrupar por"). Cada grupo muestra el total y, por aplicativo, el nombre del integrador, el aplicativo, la fase y la modalidad.')
d.img('int_22_resumen', 'Resumen de Integraciones agrupado por Fase')
d.p('Uso típico: preparar la reunión semanal de seguimiento o responder cuántos integradores están en Negociación, Desarrollo o Certificación.')

d.h2('2.2 Plantillas')
d.p('Lleva a la pantalla "Comunicaciones a Integradores", donde se administran las plantillas de correo y los documentos de comunicación que luego se usan en Notificar y en Comunicación Masiva. Se explica en el capítulo 5.')

d.h2('2.3 Certificado')
d.p('Configura la plantilla PDF de certificado de cada Implementador. Al cerrar un Proyecto de Integración, el sistema estampa los datos del proyecto sobre la plantilla del Implementador asignado en la ficha.')
d.img('int_23_certificado', 'Certificados por Implementador')
d.n('Seleccione el Implementador.')
d.n('Elija el archivo PDF de la plantilla (solo .pdf).')
d.n('Pulse "Guardar Certificado". La tabla inferior muestra las plantillas cargadas con su fecha; puede descargarlas o eliminarlas.')
d.note('tip', 'Para reemplazar una plantilla, seleccione el mismo Implementador y cargue el nuevo PDF.')

d.h2('2.4 Vaciar BD (solo Administrador)')
d.p('Elimina todos los integradores que no tengan cotizaciones ni proyectos asociados. Es irreversible: exige escribir exactamente BORRAR TODO. Si existen integradores con asociaciones, el sistema pregunta si desea forzar la eliminación en cascada.')
d.img('int_26_vaciar', 'Confirmación de Vaciar Base de Datos', 4.2)
d.note('warn', 'Use esta opción solo para limpiezas planificadas y con un Respaldo Total reciente.')

d.h2('2.5 Comunicación Masiva')
d.p('Envío de un mismo correo a muchos destinatarios en copia oculta. Al pulsarlo se elige el canal:')
d.b('A Integradores: envío masivo a los integradores registrados (con filtros y plantilla).')
d.b('A Bancos/Entes: envío a contactos de instituciones financieras.')
d.img('int_24_comunicacion_masiva', 'Selección del canal de Comunicación Masiva', 4.2)
d.p('Requiere ser Administrador o tener el permiso especial "Comunicación Masiva a Integradores".')

d.h2('2.6 Importar (solo Administrador)')
d.p('Asistente de 3 pasos para cargar o actualizar integradores desde Excel: 1) Plantilla — descargue la plantilla modelo con columnas y ejemplos válidos; 2) Archivo — cargue el Excel completado; 3) Procesar — revise el resultado (creados, actualizados, errores).')
d.img('int_25_importar', 'Asistente de Importación')

d.h2('2.7 Excel y PDF')
d.p('Exportan el listado visible de la pestaña activa respetando los filtros aplicados. Útil para enviar el estatus de proyectos a la gerencia.')

d.h2('2.8 Nuevo Proyecto de Integración')
d.p('Asistente guiado para abrir un proyecto. Consta de dos pasos:')
d.n('Identificación del Integrador: escriba para buscar un integrador existente (búsqueda predictiva) o regístrelo como nuevo.')
d.n('Naturaleza del Proyecto: elija el tipo — Nuevo Integrador, Nuevo Componente (nuevo aplicativo de una empresa existente), Ampliación (agregar productos a un aplicativo vigente) o Ambiente de Prueba.')
d.img('int_21_nuevo_proyecto', 'Asistente Nuevo Proyecto de Integración — paso 1')
d.p('En el asistente también se seleccionan:')
d.b('El aplicativo de la empresa (lista A–Z) o "Otro aplicativo (nuevo)", con aviso si parece duplicado.')
d.b('Los contactos: lista buscable de todo el ecosistema del integrador; puede marcar varios y agregar nuevos. El primero es el Responsable principal.')
d.b('En Ampliación: la matriz de productos a solicitar, marcando S (Solicitado) o R (Recertificación).')
d.p('Al crear el proyecto se envía la notificación de "Nuevo Proyecto de Integración" a los destinatarios configurados en Otras Acciones, con la tabla de contactos del integrador.')

# ---------------- 3. Directorio
d.h1('3. Directorio de Integradores  [NUEVO]')
d.p('Pestaña que organiza la información en dos niveles: la Empresa Integradora (persona jurídica o natural, con RIF y dirección fiscal) y sus Aplicativos (cada solución que se integra con Mega Soft).')
d.img('int_01_directorio', 'Directorio de Integradores')

d.h2('3.1 Lista de empresas')
d.b('Buscador: por empresa, RIF o nombre de aplicativo.')
d.b('Filtro "Fichas incompletas": muestra empresas migradas sin RIF, dirección o contacto.')
d.b('Filtro de certificación: Todas / Con certificado / Sin certificado, con contador de aplicativos.')
d.b('Columnas: RIF, Nombre/Razón Social (con etiqueta "Ficha incompleta" si aplica), Contacto Principal, número de Aplicativos y botón Ficha.')
d.b('Botón (+) a la izquierda: despliega los aplicativos de la empresa.')
d.b('Papelera: solo aparece en empresas sin aplicativos (requiere permiso "Eliminar Empresas y Aplicativos").')

d.h2('3.2 Aplicativos de una empresa')
d.img('int_02_directorio_expandido', 'Empresa desplegada con sus aplicativos')
d.p('Para cada aplicativo se ve: nombre, tipo de integración, modalidad, estatus de homologación, versión e implementador. Etiquetas especiales:')
d.b('"Certificado cargado": el aplicativo tiene al menos un certificado en su histórico.')
d.b('"Certificado desactualizado": cambió un dato clave o la matriz después de emitido el certificado; debe reemitirse.')
d.p('Acciones por aplicativo: Ver ficha (ojo), Editar (lápiz), Mover a otra empresa, Eliminar (validado: no permite borrar si tiene cotizaciones, proyectos o certificados asociados y muestra la lista). "Agregar Aplicativo" crea un nuevo aplicativo para esa empresa.')

d.h2('3.3 Ficha de la Empresa Integradora')
d.img('int_03_ficha_empresa', 'Ficha de la Empresa Integradora', 4.6)
d.b('Tipo de Persona: Jurídica o Natural.')
d.b('Razón Social y RIF (únicos en el sistema).')
d.b('Dirección Fiscal.')
d.b('Documento RIF escaneado (PDF/JPG/PNG) con vista previa y descarga.')
d.b('Reel de Contactos Corporativos: nombre, teléfono, correo y rol fijo (Contacto Principal, Responsable Técnico, Contacto Administrativo, Contacto Comercial). Mínimo un contacto.')
d.note('note', 'Cambiar la Razón Social actualiza el nombre de todos sus aplicativos y marca sus certificados como desactualizados para reemisión.')
d.p('Para registrar una empresa nueva use "Nueva Empresa Integradora" en la cabecera del directorio:')
d.img('int_09_nueva_empresa', 'Nueva Empresa Integradora', 4.6)

d.h2('3.4 Ficha del Aplicativo  [NUEVO]')
d.p('Se abre con el ojo o con el nombre del aplicativo. Si el aplicativo está Certificado o Cerrado aparece un aviso de bloqueo: solo quien tenga el permiso "Modificar Aplicativos Certificados" puede cambiar la matriz o los datos técnicos, indicando un motivo (mínimo 10 caracteres) que queda en la Bitácora y la auditoría.')
d.h3('3.4.1 Datos Técnicos')
d.img('int_04_app_datos', 'Ficha del Aplicativo — Datos Técnicos')
d.p('Nombre del aplicativo, tipo de integración, modalidad/protocolo, fase, componente/versión, gestor, categoría, ticket, comercios relacionados, contacto principal, implementador, coordinador, tipo de integrador, estatus, componente y versión certificados, fecha y autor de la certificación.')
d.h3('3.4.2 Matriz de Productos')
d.img('int_05_app_matriz', 'Ficha del Aplicativo — Matriz de Productos')
d.p('Muestra cada Producto para Integración con su estado y contadores por estado. Con "Modificar matriz" se entra en modo edición (ver tabla de estados en el capítulo 8).')
d.h3('3.4.3 Contactos Técnicos')
d.img('int_06_app_contactos', 'Ficha del Aplicativo — Contactos Técnicos')
d.p('Contacto principal/responsable del integrador y directorio de técnicos del aplicativo (los técnicos registrados en proyectos se agregan aquí como sugerencias).')
d.h3('3.4.4 Certificados e Expediente Digital  [NUEVO]')
d.img('int_07_app_certificados', 'Ficha del Aplicativo — Histórico de Certificados')
d.p('Histórico de certificados con número, fecha, productos incluidos, origen (Cierre automático, Re-emisión, Carga manual) y estado (Vigente, Versión anterior, Desactualizado, Reemplazado, Anulado). Acciones por certificado: ver en línea, descargar, abrir el Expediente Digital (carpeta con el PDF y anexos, cada consulta queda auditada) y cambiar estado.')
d.p('Botones superiores (permiso "Gestionar Certificados"):')
d.b('Cargar certificado (PDF): incorpora al histórico un certificado emitido fuera del sistema.')
d.b('Re-emitir certificado: genera un nuevo certificado. Es obligatorio escribir una justificación (mínimo 10 caracteres), que se guarda en la Bitácora del proyecto y en la auditoría. [NUEVO]')
d.note('tip', 'La reemisión se habilita cuando hay productos nuevos certificados, cuando el certificado está desactualizado o cuando cambió el componente/versión.')

d.h2('3.5 Mantenimiento del Directorio  [NUEVO]')
d.img('int_08_mantenimiento', 'Herramientas de mantenimiento', 5.0)
d.b('Eliminar empresas vacías: borra empresas sin aplicativos (el número entre paréntesis indica cuántas hay).')
d.b('Reconstruir certificados: regenera certificados históricos con la plantilla del implementador y la fecha original.')
d.b('Cargar certificados (ZIP): asocia en lote PDFs a cada aplicativo según el nombre del archivo (empresa + aplicativo).')
d.p('Requiere el permiso "Eliminar Empresas y Aplicativos" o "Gestionar Certificados", según la herramienta.')

# ---------------- 4. Proyectos
d.h1('4. Proyectos de Integración  [MEJORADO]')
d.p('Pestaña de trabajo diario del equipo de Implementación. Muestra solo los proyectos en curso: los aplicativos Certificados ya no aparecen aquí (se consultan en el Directorio).')
d.img('int_10_proyectos', 'Vista Proyectos de Integración')

d.h2('4.1 Indicadores (KPIs)')
d.table(['Indicador', 'Significado'], [
    ['Total Activos', 'Proyectos en curso visibles con los filtros actuales'],
    ['En Ejecución', 'Proyectos con estatus En proceso'],
    ['Sin Implementador', 'Proyectos que aún no tienen Implementador asignado'],
    ['Suspendidos', 'Proyectos detenidos con justificación (pueden reactivarse)'],
], widths=[1.8, 4.7])
d.note('note', 'Se eliminaron el KPI "Certificados", los filtros "Con/Sin certificado" y el selector "Solo Proyectos / Ver todos".')

d.h2('4.2 Filtro rápido por Tipo de Proyecto  [NUEVO]')
d.p('Botones con contador: Todos, Ampliación, Nuevo Integrador, Nuevo Componente y Ambiente de Prueba. Al pulsar uno, la grilla y los KPIs se recalculan.')
d.img('int_11_proyectos_filtro_tipo', 'Filtro aplicado: Ampliación')
d.p('Filtros adicionales: buscador (nombre, aplicativo, gestor), Tipo de Integración, Estatus, Tipo, Modalidad y Gestor. "Limpiar" restablece todos.')

d.h2('4.3 Grilla y columna de Acciones')
d.p('Columnas: Acciones (fija a la izquierda al desplazarse), Integrador con etiqueta de tipo de proyecto, Tipo de Integración, Tipo, Aplicativo, Modalidad, Gestor, Implementador y Último Contacto. Las filas se colorean según el tipo de proyecto.')
d.img('int_12_acciones', 'Iconos de la columna Acciones', 3.0)
d.table(['Icono', 'Acción', 'Sección'], [
    ['Pieza de rompecabezas', 'Matriz de Productos del Proyecto', '4.4'],
    ['Documento morado', 'Reporte Histórico', '4.5'],
    ['Libro', 'Bitácora', '4.6'],
    ['Sobre', 'Notificar / Comunicación al Integrador', '4.7'],
    ['Lápiz', 'Editar Proyecto de Integración', '4.8'],
    ['Candado', 'Cerrar Proyecto (certificar)', '4.9'],
    ['Pausa / Play', 'Suspender / Reactivar', '4.10'],
    ['Papelera', 'Eliminar', '4.11'],
], widths=[1.7, 3.2, 1.0])

d.h2('4.4 Matriz de Productos del Proyecto  [NUEVO]')
d.img('int_13_matriz', 'Matriz de Productos con Confirmar Cambios')
d.p('La matriz se abre con el mismo diseño del Directorio y directamente en modo edición. Arriba se ven los contadores por estado.')
d.n('Pulse un producto para cambiar su estado: P → S (solicitar), S → P (retirar la solicitud), C → R (recertificar) o R → C (no recertificar).')
d.n('El pie indica cuántos productos se modificaron.')
d.n('Pulse "✔ Confirmar Cambios" para guardar. Con "Cancelar", Esc o la X se descartan todos los cambios.')
d.note('warn', 'Nada se guarda hasta pulsar Confirmar Cambios. Cada confirmación queda en la auditoría (MATRIZ_PRODUCTOS_ACTUALIZADA) con el estado anterior y el nuevo de cada producto.')
d.note('note', 'Los productos que el Implementador pasa de S a P, o de R a C, no se imprimen en el certificado de cierre.')

d.h2('4.5 Reporte Histórico')
d.img('int_14_historico', 'Reporte Histórico del proyecto')
d.p('Línea de tiempo de solo lectura con todas las gestiones de la Bitácora: fecha (Hito Temporal), interlocutor, acción y compromiso con su fecha límite. Los compromisos vencidos se marcan en rojo (VENCIDO) y los cumplidos en verde (CUMPLIDO). Incluye anotaciones automáticas: reemisiones de certificado, suspensiones y avisos de apertura. El buscador filtra por descripción, interlocutor o compromiso.')

d.h2('4.6 Bitácora')
d.img('int_15_bitacora', 'Bitácora del proyecto')
d.p('Registro de gestiones. Para agregar una: describa la gestión, indique la persona contactada (escriba o seleccione del reel), la fecha de gestión, y opcionalmente el compromiso establecido y su fecha límite; pulse "Registrar Gestión". El historial inferior muestra cada gestión con fecha y autor. Registrar una gestión actualiza el "Último Contacto" del proyecto.')

d.h2('4.7 Notificar (Comunicación al Integrador)')
d.img('int_16_notificar', 'Comunicación al Integrador')
d.n('A la izquierda elija una plantilla; se cargan Asunto y Cuerpo.')
d.n('Revise los destinatarios (agregue más con "Agregar destinatario" o escriba para buscar usuarios internos).')
d.n('Inserte variables ({{nombre_integrador}}, {{rif}}, {{aplicativo}}, {Firma_Notificacion_Global}, etc.) y use "Vista Previa".')
d.n('Adjunte documentos del repositorio ("Documentos de Comunicación") o archivos externos con "Subir archivo".')
d.n('Pulse Enviar. El envío queda en la Bitácora.')
d.note('warn', 'Si algún documento del repositorio no se encuentra en el almacenamiento, el envío se cancela para no mandar un correo sin anexos. Vuelva a cargar el documento en Plantillas › Documentos de Comunicación.')

d.h2('4.8 Editar Proyecto de Integración')
d.img('int_17_editar', 'Editar Proyecto de Integración', 4.8)
d.p('Permite actualizar: tipo de integración y de integrador, nombre del aplicativo, modalidad, categoría, gestor, estatus, correo de contacto, número de ticket, coordinador, implementador, fecha de inicio, nombre del proyecto, observaciones y contactos.')
d.note('note', 'Para suspender use la acción Suspender (no el campo Estatus). Cambiar nombre del aplicativo o componente/versión de un aplicativo certificado marca su certificado como desactualizado.')

d.h2('4.9 Cerrar Proyecto y emitir certificado  [MEJORADO]')
d.img('int_18_cierre', 'Cierre de Proyecto — Datos Técnicos', 4.6)
d.n('Paso 1 · Datos Técnicos: indique Componente y Versión del Componente; "Vista Previa" muestra el certificado que se generará.')
d.n('Paso 2 · Destinatarios: en "Para" seleccione uno o varios contactos del aplicativo y de la Empresa Integradora (botón Seleccionar todos); agregue correos en copia (CC). El Responsable se precarga con el primer destinatario.')
d.n('Pulse "Cerrar y Certificar": se emite el certificado, se envía un único correo (Para + CC) con el PDF y se guarda en el Expediente Digital.')
d.p('Reglas del certificado de cierre:')
d.b('Solo incluye los productos seleccionados al abrir el proyecto o agregados después por el Implementador.')
d.b('No incluye productos que ya estaban Certificados antes del proyecto (en Ampliaciones).')
d.b('No incluye los productos retirados (S → P) ni los no recertificados (R → C).')
d.p('Requiere ser Administrador o tener el permiso "Cerrar Proyecto de Integración".')

d.h2('4.10 Suspender y Reactivar  [NUEVO]')
d.img('int_19_suspender', 'Suspender Proyecto de Integración', 4.6)
d.p('Suspender pide una justificación (10 a 1000 caracteres) que queda en la Bitácora. El proyecto pasa a "Suspendido", sigue visible con el KPI Suspendidos y muestra el botón Reactivar (vuelve a "En proceso"). Ambas acciones disparan su notificación configurada en Otras Acciones.')
d.p('Requiere ser Administrador o tener el nuevo permiso especial "Suspender/Reactivar Proyectos de Integración".')

d.h2('4.11 Eliminar')
d.p('Elimina el proyecto previa confirmación. El sistema impide borrar registros con cotizaciones, proyectos o certificados asociados y muestra cuáles son.')

# ---------------- 5. Plantillas
d.h1('5. Plantillas y Documentos de Comunicación')
d.img('int_27_plantillas', 'Comunicaciones a Integradores')
d.p('Se accede con el botón Plantillas. Tiene dos pestañas:')
d.b('Plantillas: plantillas de correo con editor enriquecido. Tipo Comunicación (exige asunto) o Fusión (documentos con encabezado, pie, portada, tipo y tamaño de letra). Variables disponibles: nombre_integrador, razon_social, rif, email, telefono, contacto, estado, aplicativo, fase, empresa_integradora, contactos_integrador, productos_certificados, medios_pago_certificados, fecha_actual, entre otras. Admite bloques condicionales {{#si}}…{{/si}}.')
d.b('Documentos de Comunicación: repositorio de archivos reutilizables (cronogramas, procedimientos) que se adjuntan con un clic en Notificar.')

# ---------------- 6. Productos
d.h1('6. Catálogos › Productos para Integración')
d.p('Catálogo maestro de los productos que un integrador puede certificar. Los productos activos forman las columnas de la Matriz de Productos de todos los aplicativos.')
d.img('pi_01_catalogo', 'Catálogo Productos para Integración')
d.h2('6.1 Grilla')
d.b('Orden, Código y Nombre del producto.')
d.b('Medio de Pago Asociado: vincula el producto con un Medio de Pago del cotizador. Si un vendedor agrega ese medio de pago con un aplicativo que no lo tiene certificado, el cotizador muestra una advertencia y lo marca "Pendiente por certificación del Integrador".')
d.b('Certificados (C) y Pendientes (P): cuántos aplicativos tienen el producto en cada estado (ordenables).')
d.b('Activo: interruptor; los inactivos dejan de mostrarse en la matriz.')
d.h2('6.2 Integradores certificados por producto  [MEJORADO]')
d.img('pi_02_hover_certificados', 'Detalle al pasar el cursor sobre Certificados (C)')
d.p('Al pasar el cursor sobre el número de Certificados (C) se listan los integradores y aplicativos que tienen el producto certificado, con botones para exportar en PDF y en Excel (mismo formato).')
d.h2('6.3 Reporte Certificados por Modalidad  [NUEVO]')
d.img('pi_03_reporte_modalidad', 'Integradores Certificados por Modalidad de Integración')
d.p('Botón "Certificados por Modalidad". Agrupa los aplicativos certificados por Modalidad de Integración (Rest, PG Modalidad Universal, MPOS, Web Tokenizador, etc.) con totales de integradores y aplicativos. Permite buscar y exportar cada modalidad o el reporte completo en Excel y PDF.')
d.h2('6.4 Crear o editar un producto')
d.img('pi_04_editar_producto', 'Editar Producto', 4.2)
d.p('Campos: Código, Orden (posición en la matriz), Nombre, Medio de Pago Asociado, Descripción y Activo. Use "Nuevo Producto" para crear uno; la papelera lo elimina previa confirmación.')

# ---------------- 7. Permisos
d.h1('7. Permisos especiales del módulo')
d.p('Se asignan por usuario en Gestión de Seguridad › Permisos de Usuarios. El Administrador tiene todos.')
d.table(['Permiso especial', 'Habilita'], [
    ['Crear Integrador', 'Botón Nuevo Proyecto de Integración'],
    ['Comunicación Masiva a Integradores', 'Botón Comunicación Masiva'],
    ['Cerrar Proyecto de Integración', 'Candado de cierre y emisión del certificado'],
    ['Suspender/Reactivar Proyectos de Integración  [NUEVO]', 'Botones Suspender y Reactivar'],
    ['Modificar Aplicativos Certificados', 'Editar matriz y datos técnicos de aplicativos Certificados/Cerrados (con motivo)'],
    ['Gestionar Certificados', 'Re-emitir, cargar PDF manual, cambiar estado de certificados'],
    ['Eliminar Empresas y Aplicativos', 'Papeleras del Directorio y Mantenimiento'],
    ['Vaciar BD / Importar', 'Reservados al Administrador en pantalla'],
], widths=[2.8, 3.7])

# ---------------- 8. Glosario
d.h1('8. Estados de la Matriz y estatus del proyecto')
d.table(['Letra', 'Estado', 'Significado'], [
    ['C', 'Certificado', 'Producto certificado vigente'],
    ['P', 'Pendiente', 'Producto disponible, no solicitado ni certificado'],
    ['S', 'Solicitado', 'Solicitado en el proyecto; al cerrar pasa a C y se imprime en el certificado'],
    ['R', 'Recertificación', 'Producto ya certificado que se volverá a certificar en el proyecto'],
    ['N/A', 'No aplica', 'El producto no aplica a este aplicativo'],
], widths=[0.7, 1.4, 4.4])
d.p('Estatus del proyecto: En proceso, Suspendido, Certificado y Cerrado. Tipos de proyecto: Nuevo Integrador, Nuevo Componente, Ampliación y Ambiente de Prueba.')

d.h1('9. Preguntas frecuentes')
for q, a in [
    ('¿Por qué no veo un integrador en Proyectos de Integración?', 'Porque ya está Certificado. Búsquelo en el Directorio de Integradores.'),
    ('Cambié la matriz y al reabrirla no está el cambio.', 'No pulsó "Confirmar Cambios". Cancelar o cerrar la ventana descarta el borrador.'),
    ('El certificado no incluye un producto que estaba en la matriz.', 'Solo se imprimen los productos del proyecto. Si estaba certificado antes, o se pasó de S a P o de R a C, no se imprime.'),
    ('¿Dónde veo quién cambió la matriz?', 'En Pistas de Auditoría (MATRIZ_PRODUCTOS_ACTUALIZADA) y, para cambios con motivo, en la Bitácora.'),
    ('No puedo suspender un proyecto.', 'Necesita el permiso "Suspender/Reactivar Proyectos de Integración" o ser Administrador.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Usuario_Integradores_Dic2026.docx'))
