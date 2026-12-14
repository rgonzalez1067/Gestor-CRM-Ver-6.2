"""Manual Operativo — Proyectos de Integración (Dic 2026)."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual Operativo · Proyectos de Integración', 'Guía paso a paso del ciclo de vida de un Proyecto de Integración — Versión Diciembre 2026')

d.h1('Control del documento')
d.table(['Elemento', 'Detalle'], [
    ['Ruta', 'Gestión de Implementación › Integradores › pestaña Proyectos de Integración'],
    ['Dirigido a', 'Implementadores, Coordinadores, Gestores de Integradores y Gerencia de Implementación'],
    ['Objetivo', 'Explicar la operación diaria: abrir, dar seguimiento, gestionar la matriz, suspender, cerrar y certificar un proyecto'],
    ['Convenciones', 'NUEVO = función agregada en esta versión · MEJORADO = función con cambios relevantes'],
], widths=[1.5, 5.0])

d.h1('Ciclo de vida de un Proyecto de Integración')
d.table(['Etapa', 'Qué se hace', 'Quién', 'Capítulo'], [
    ['1. Apertura', 'Se identifica al integrador y se define la naturaleza del proyecto', 'Gestor / Coordinador', '2'],
    ['2. Seguimiento', 'Se ubican los proyectos, se registran gestiones y se notifica al integrador', 'Implementador', '3 y 4'],
    ['3. Matriz de Productos', 'Se marcan los productos a certificar o recertificar', 'Implementador', '5'],
    ['4. Ajustes', 'Se actualizan datos técnicos, responsables y contactos', 'Implementador / Coordinador', '6'],
    ['5. Pausa', 'Se suspende con justificación y se reactiva cuando corresponde', 'Usuario con permiso', '7'],
    ['6. Cierre', 'Se emite el certificado, se envía al integrador y se archiva', 'Usuario con permiso', '8'],
    ['7. Post-cierre', 'El aplicativo pasa al Directorio; reemisiones si cambian datos', 'Gestión de Certificados', '9'],
], widths=[1.2, 2.9, 1.5, 0.9])
d.note('note', 'Un proyecto en estatus "En proceso" o "Suspendido" aparece en Proyectos de Integración. Al certificarse sale de esta vista y se consulta en el Directorio de Integradores.')

# 2. Apertura
d.h1('2. Apertura: Nuevo Proyecto de Integración')
d.p('Botón verde "Nuevo Proyecto de Integración" (requiere el permiso "Crear Integrador"). El asistente tiene dos pasos: 1. Identificación del Integrador y 2. Naturaleza del Proyecto.')
d.h2('2.1 Paso 1 · Identificación del Integrador')
d.n('Escriba el nombre del integrador. El sistema busca mientras escribe y muestra las coincidencias.')
d.n('Si el integrador existe, pulse su nombre en la lista: pasará al Paso 2.')
d.img('w_01_busqueda', 'Búsqueda predictiva del integrador', 5.2)
d.n('Si no existe, aparece el aviso "No existe un integrador llamado…" con el botón "Registrar como Nuevo Integrador".')
d.img('w_02_no_existe', 'Integrador no encontrado', 5.2)
d.h2('2.2 Caso A · Nuevo Integrador')
d.img('w_03_alta_nuevo', 'Alta de Nuevo Integrador', 5.0)
d.p('Complete los campos obligatorios:')
d.table(['Campo', 'Descripción'], [
    ['Tipo de Integración *', 'PG (Payment Gateway), VPOS, MPOS, etc.'],
    ['Tipo de Integrador *', 'Integrador, Comercio, Desarrollador, etc.'],
    ['Nombre del Aplicativo *', 'Nombre comercial de la solución (ej. PaymentHub v3)'],
    ['Modalidad de Integración', 'Rest, PG Modalidad Universal, Web Tokenizador, etc.'],
    ['Contactos del Integrador *', 'Al menos un contacto con nombre; teléfono, correo y rol. El primero (estrella) es el Responsable principal. "Registrar contacto nuevo" agrega más filas.'],
], widths=[1.9, 4.6])
d.p('Pulse "Crear Integrador". Se crea la Empresa Integradora, su aplicativo y el proyecto de tipo Nuevo Integrador, y se envía la notificación de apertura a los destinatarios configurados en Otras Acciones.')
d.h2('2.3 Paso 2 · Naturaleza del Proyecto (integrador existente)')
d.img('w_04_paso2', 'Paso 2 — panel del integrador y bifurcación', 5.2)
d.p('El panel superior (solo lectura) muestra los Tipos de Integración vigentes y los Aplicativos Certificados del integrador. Luego se elige una de tres opciones:')
d.h3('Caso B · Ampliación de tipo vigente')
d.img('w_05_ampliacion', 'Ampliación: integración a ampliar y Productos a Certificar', 5.4)
d.n('Seleccione la integración vigente a ampliar (obligatorio si hay más de una).')
d.n('En "Productos a Certificar" pulse los productos: P → S para solicitarlos, C → R para recertificarlos. Es opcional; el Implementador puede definirlos después.')
d.n('Opcionalmente agregue contactos y pulse "Guardar Ampliación".')
d.h3('Caso C · Nuevo Tipo de Integración (Nuevo Componente)')
d.img('w_06_nuevo_tipo', 'Nuevo Tipo de Integración', 5.0)
d.p('Para un nuevo aplicativo o tipo de la misma empresa. Elija Tipo de Integración, Tipo de Integrador, el aplicativo (lista de los existentes o "Otro aplicativo (nuevo)" — con aviso si parece duplicado) y la Modalidad. En Contactos puede marcar contactos existentes de la empresa (lista buscable) o registrar nuevos. Pulse "Crear Nuevo Tipo".')
d.h3('Caso D · Asignación de Ambiente de Prueba')
d.img('w_07_ambiente_prueba', 'Ambiente de Prueba', 5.0)
d.p('Seleccione la integración y defina Fecha de Inicio y Fecha Final. El proyecto mostrará un contador de días hábiles restantes; al llegar a 0 se dispara la acción "Vencimiento de Ambiente de Pruebas". Pulse "Asignar Ambiente de Prueba".')

# 3. Ubicar
d.h1('3. Ubicar y priorizar proyectos  [MEJORADO]')
d.img('int_10_proyectos', 'Vista Proyectos de Integración')
d.h2('3.1 Indicadores')
d.img('o_01_kpis', 'Indicadores superiores', 6.0)
d.table(['KPI', 'Cómo usarlo'], [
    ['Total Activos', 'Carga total de proyectos en curso según los filtros aplicados'],
    ['En Ejecución', 'Proyectos En proceso: su trabajo pendiente'],
    ['Sin Implementador', 'Proyectos por asignar: el Coordinador debe asignarlos desde Editar'],
    ['Suspendidos', 'Proyectos en pausa: revise periódicamente si deben reactivarse'],
], widths=[1.6, 4.9])
d.h2('3.2 Filtros y búsqueda')
d.img('o_02_filtros', 'Barra de filtros y filtro rápido por Tipo de Proyecto', 6.2)
d.b('Buscador: nombre del integrador, aplicativo o gestor.')
d.b('Tipo Int., Estatus, Tipo, Modalidad y Gestor: listas desplegables combinables.')
d.b('Tipo de Proyecto [NUEVO]: Todos, Ampliación, Nuevo Integrador, Nuevo Componente, Ambiente de Prueba. Cada botón muestra su contador.')
d.b('Limpiar: restablece todos los filtros.')
d.img('o_03_filtro_estatus', 'Filtro Estatus: Todos, En proceso, Suspendido')
d.p('Ejemplo: escribir "Steam" en el buscador deja solo ese proyecto y los KPIs se recalculan.')
d.img('o_04_busqueda', 'Resultado de la búsqueda')
d.h2('3.3 Lectura de la grilla')
d.b('Acciones: primera columna, fija al desplazarse horizontalmente.')
d.b('Integrador: nombre y etiqueta de color del tipo de proyecto (AMPLIACIÓN, NUEVO INTEGRADOR, NUEVO COMPONENTE, AMBIENTE DE PRUEBA). La fila toma el color del tipo.')
d.b('T. Int., Tipo, Aplicativo, Modalidad, Gestor, Implementador y Últ. Contacto (fecha de la última gestión de Bitácora).')
d.img('int_12_acciones', 'Iconos de Acciones de cada fila', 3.0)

# 4. Seguimiento
d.h1('4. Seguimiento diario')
d.h2('4.1 Registrar una gestión en la Bitácora')
d.img('o_07_bitacora_llena', 'Bitácora con una nueva gestión', 5.2)
d.n('Pulse el icono de libro (Bitácora).')
d.n('En "Nueva gestión" describa lo realizado.')
d.n('Persona contactada: escriba el nombre o elija del reel de contactos.')
d.n('Fecha de gestión: hoy por defecto.')
d.n('Opcional: Compromiso establecido y Fecha límite compromiso.')
d.n('Pulse "Registrar Gestión". La gestión aparece en el Historial y actualiza la columna Últ. Contacto.')
d.note('tip', 'Registre cada contacto con el integrador. Los compromisos con fecha límite se resaltan VENCIDO o CUMPLIDO en el Reporte Histórico.')
d.h2('4.2 Consultar el Reporte Histórico')
d.img('int_14_historico', 'Reporte Histórico', 5.2)
d.p('Icono de documento morado. Línea de tiempo de solo lectura con todas las gestiones, incluidas las automáticas (suspensiones, reemisiones de certificado, avisos de apertura). Use el buscador para filtrar por texto, interlocutor o compromiso.')
d.h2('4.3 Notificar al integrador')
d.img('o_08_notificar', 'Comunicación al Integrador', 5.8)
d.n('Pulse el sobre (Notificar). Los Destinatarios se precargan con el contacto del proyecto; agregue más con "Agregar destinatario".')
d.n('Elija una plantilla en la columna izquierda (se cargan Asunto y Cuerpo) o escriba el mensaje.')
d.n('Inserte variables con un clic ({{nombre_integrador}}, {{rif}}, {{aplicativo}}, {Firma_Notificacion_Global}…) y revise con "Vista Previa".')
d.n('Adjunte documentos del repositorio (columna izquierda) o archivos propios con "Subir archivo".')
d.n('Pulse "Enviar". El envío queda registrado en la Bitácora.')
d.note('note', 'Las plantillas y documentos del repositorio se administran en el botón Plantillas de la barra superior.')

# 5. Matriz
d.h1('5. Matriz de Productos del Proyecto  [NUEVO]')
d.p('Icono de pieza de rompecabezas. La matriz se abre ya en modo edición, con el mismo diseño del Directorio. Arriba se muestran los contadores: C Certificado, P Pendiente, N/A No Aplica, S Solicitado y R Recertificación.')
d.img('o_05_matriz_inicial', 'Matriz al abrir (sin cambios)')
d.h2('5.1 Cambiar estados')
d.table(['Estado actual', 'Al pulsar', 'Uso'], [
    ['P Pendiente', 'S Solicitado', 'Agregar el producto al proyecto'],
    ['S Solicitado', 'P Pendiente', 'Retirar un producto solicitado (no se certificará)'],
    ['C Certificado', 'R Recertificación', 'Volver a certificar un producto existente'],
    ['R Recertificación', 'C Certificado', 'Decidir no recertificar (se mantiene certificado, no se imprime)'],
    ['N/A', '—', 'No editable desde el proyecto'],
], widths=[1.6, 1.6, 3.3])
d.img('o_06_matriz_cambios', 'Matriz con 2 cambios pendientes de confirmar')
d.p('Los productos modificados se resaltan con borde amarillo, los contadores se actualizan y el pie indica "N producto(s) modificado(s)".')
d.h2('5.2 Confirmar o descartar')
d.b('"✔ Confirmar Cambios": guarda la matriz. Solo se habilita si hay cambios.')
d.b('"Cancelar", Esc o la X: descartan todos los cambios. Al reabrir, la matriz está como antes.')
d.note('warn', 'Nada se guarda hasta pulsar Confirmar Cambios. Cada confirmación queda en Pistas de Auditoría (MATRIZ_PRODUCTOS_ACTUALIZADA) con el estado anterior y nuevo de cada producto y el usuario que la realizó.')
d.h2('5.3 Efecto en el certificado')
d.b('Se imprimen los productos en S (y los R recertificados) al cerrar el proyecto.')
d.b('No se imprimen los productos que ya estaban Certificados antes del proyecto, ni los retirados (S → P), ni los no recertificados (R → C).')

# 6. Editar
d.h1('6. Editar el Proyecto de Integración')
d.p('Icono de lápiz. El formulario tiene tres bloques:')
d.img('o_09_editar_1', 'Editar — Datos del integrador y Gestión de Implementación', 4.8)
d.table(['Bloque', 'Campos'], [
    ['Datos del integrador', 'Empresa Integradora (solo lectura), Tipo de Integración, Tipo de Integrador, Nombre del Aplicativo'],
    ['Gestión de Implementación', 'Modalidad, Categoría, Gestor Asignado, Estatus, Correo de Contacto, Nro de Ticket'],
    ['Seguimiento del Proyecto', 'Coordinador, Implementador, Fecha de Inicio, Nombre del Proyecto, Observaciones, Comercios relacionados, Versión Componente'],
    ['Contacto Principal y Responsables', 'Nombre, teléfono y correo del contacto principal; ¿negociaría su interfaz?; Responsables Técnicos (Agregar responsable)'],
], widths=[1.9, 4.6])
d.img('o_10_editar_2', 'Editar — Seguimiento, contacto principal y responsables técnicos', 4.6)
d.p('Pulse "Actualizar" para guardar.')
d.note('tip', 'Asigne el Implementador aquí: es quien recibe el proyecto y cuya plantilla de certificado se usará al cerrar.')

# 7. Suspender
d.h1('7. Suspender y Reactivar  [NUEVO]')
d.img('o_14_suspender_lleno', 'Suspender Proyecto de Integración', 4.8)
d.n('Pulse el icono de pausa (amarillo).')
d.n('Escriba la justificación (mínimo 10, máximo 1000 caracteres; el contador lo indica).')
d.n('Pulse "Suspender proyecto". La justificación queda en la Bitácora y se envía la notificación de suspensión configurada.')
d.img('o_15_fila_suspendida', 'Proyecto suspendido: el botón cambia a Reactivar (play verde)', 6.2)
d.p('Para reactivar pulse el icono play verde y confirme: el proyecto vuelve a "En proceso" y se notifica.')
d.p('Requiere ser Administrador o tener el permiso especial "Suspender/Reactivar Proyectos de Integración" (Gestión de Seguridad › Permisos de Usuarios).')

# 8. Cierre
d.h1('8. Cierre y Certificación  [MEJORADO]')
d.p('Icono de candado. Requiere ser Administrador o tener el permiso "Cerrar Proyecto de Integración". Antes de cerrar verifique: matriz confirmada, Implementador asignado con plantilla de certificado cargada (botón Certificado) y contactos con correo.')
d.h2('8.1 Paso 1 · Datos Técnicos')
d.img('o_11_cierre_paso1', 'Cierre de Proyecto — Datos Técnicos', 4.4)
d.p('Escriba Componente y Versión del Componente (obligatorios) y pulse "Vista Previa".')
d.h2('8.2 Paso 2 · Vista Previa del Certificado')
d.p('Se muestra el PDF del certificado con los productos que se imprimirán. Revise razón social, aplicativo, componente, versión y productos. Use "Modificar" para volver al paso 1 o "Aprobar Vista Previa" para continuar.')
d.h2('8.3 Paso 3 · Comunicación y Anexos')
d.img('o_13_cierre_destinatarios', 'Destinatarios principales, anexos y copias', 4.4)
d.n('Destinatario(s) Principal(es) — Para: marque uno o varios contactos del aplicativo y de la Empresa Integradora ("Quitar todos" / "Seleccionar todos"). Puede agregar otro correo en el campo inferior.')
d.n('Anexos complementarios (opcional): documentos adicionales al certificado.')
d.n('Destinatarios adicionales (CC): correos o usuarios internos en copia.')
d.n('Pulse "Cerrar y Certificar".')
d.h2('8.4 Resultado')
d.b('El aplicativo pasa a Certificado y sale de la vista de proyectos.')
d.b('Los productos S y R pasan a C en la matriz.')
d.b('Se envía un único correo (Para + CC) con el certificado y los anexos.')
d.b('El certificado queda en el Histórico de Certificados y en el Expediente Digital del aplicativo (Directorio).')

# 9. Post-cierre
d.h1('9. Después del cierre')
d.p('El aplicativo se consulta en Directorio de Integradores › empresa › Ver ficha.')
d.img('int_07_app_certificados', 'Histórico de Certificados del aplicativo')
d.b('Re-emitir certificado: exige justificación (mínimo 10 caracteres) que queda en la Bitácora del proyecto y en la auditoría.')
d.b('Certificado desactualizado: se marca automáticamente si cambia la razón social, el nombre del aplicativo, el componente/versión o la matriz.')
d.b('Para certificar nuevos productos de un aplicativo certificado, abra un nuevo proyecto de Ampliación (capítulo 2.3).')

d.h1('10. Lista de verificación del Implementador')
for t in ['Proyecto con Implementador y Coordinador asignados.',
          'Contactos del integrador con correo válido.',
          'Gestiones registradas en Bitácora con compromisos y fechas.',
          'Matriz de Productos revisada y "Confirmar Cambios" pulsado.',
          'Plantilla de certificado del Implementador cargada.',
          'Componente y versión confirmados con el integrador.',
          'Vista previa del certificado revisada antes de enviar.']:
    d.b(t)

d.h1('11. Preguntas frecuentes')
for q, a in [
    ('No encuentro un proyecto.', 'Revise los filtros (botón Limpiar) y el filtro de Tipo de Proyecto. Si ya fue certificado, está en el Directorio.'),
    ('Cambié la matriz y no se guardó.', 'Debe pulsar "Confirmar Cambios". Cerrar la ventana descarta el borrador.'),
    ('La vista previa del certificado da error.', 'El Implementador asignado no tiene plantilla de certificado. Cárguela con el botón Certificado.'),
    ('El certificado no muestra un producto.', 'Solo se imprimen los productos del proyecto (S o R). Los retirados o no recertificados no se imprimen.'),
    ('No veo el botón Suspender o Cerrar.', 'Requieren permisos especiales. Solicítelos al Administrador.'),
    ('¿Quién cambió la matriz?', 'Pistas de Auditoría › acción MATRIZ_PRODUCTOS_ACTUALIZADA.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Operativo_Proyectos_Integracion_Dic2026.docx'))
