"""Manual Operativo — Proyectos Directos (Dic 2026)."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual Operativo · Proyectos Directos', 'Creación de proyectos de implementación sin cotización previa — Versión Diciembre 2026')

d.h1('Control del documento')
d.table(['Elemento', 'Detalle'], [
    ['Ruta', 'Gestión de Implementación › Proyectos Directos'],
    ['Dirigido a', 'Coordinadores de Implementación, Ejecutivos y Administradores'],
    ['Acceso', 'Permiso de edición sobre Proyectos o rol Administrador (si no, se muestra "Acceso restringido")'],
    ['Objetivo', 'Registrar proyectos de implementación que no nacen de una cotización (acuerdos con bancos, reposiciones, clientes corporativos, etc.)'],
], widths=[1.5, 5.0])

d.h1('1. ¿Qué es un Proyecto Directo?')
d.p('Es un proyecto de implementación que se envía directamente al área de operaciones sin pasar por Cotización y Aprobación. Genera el mismo resultado que "Enviar a Implementación" desde una cotización: número de proyecto, Ficha Técnica, Matriz de Implementación, notificaciones y seguimiento en Proyectos.')
d.p('La pantalla trabaja en "carga continua": al crear un proyecto el formulario se reinicia para capturar el siguiente.')
d.img('dp_01_inicio', 'Pantalla Proyecto Directo')
d.p('La cabecera naranja muestra en todo momento: cantidad de cajas, seriales cargados (rojo si no cuadran con las cajas) y el estado del formulario ("Listo" o "N errores").')
d.table(['Sección', 'Contenido', 'Capítulo'], [
    ['Parámetros del Proyecto', 'Tipo de proyecto, alcance (Grupo, Marca o RIF), sucursales, cajas y patrocinio', '2 y 3'],
    ['Detalles de Integración', 'Empresa integradora, aplicativo, técnicos, servidor, impresora fiscal, comunicación, hardware y seriales', '4'],
    ['Reel de Distribución', 'Bancos y productos a implementar', '5'],
    ['Anexos e Instrucciones', 'Documentos de soporte y notas para el Implementador', '6'],
    ['Validación y envío', 'Errores pendientes, modal de asignación y resultado', '7 y 8'],
], widths=[1.8, 3.9, 0.8])

# 2
d.h1('2. Parámetros del Proyecto')
d.h2('2.1 Tipo de Proyecto')
d.img('dp_02_tipo_proyecto', 'Tipos de Proyecto disponibles', 5.6)
d.table(['Tipo', 'Características'], [
    ['VPOS', 'Cajas físicas con Pinpad. Exige alcance por niveles, cajas y seriales.'],
    ['MPOS', 'Igual que VPOS (equipos móviles). Exige seriales.'],
    ['Payment Gateway', 'Sin cajas físicas. Pregunta "¿Incluye Link de Pago?" y "¿Incluye Tokenizador?". Se elige un RIF.'],
    ['Link de Pago', 'Sin cajas físicas. Se elige un RIF.'],
], widths=[1.6, 4.9])
d.h2('2.2 Nivel del proyecto (VPOS / MPOS)')
d.p('Pregunta "¿Cuál es el nivel de la Cotización?": Grupo Económico, Marca o RIF. El nivel determina qué listas se muestran.')
d.img('dp_03_nivel', 'Nivel Marca: lista de Marcas con buscador', 5.8)
d.n('Elija el nivel.')
d.n('Marque el Grupo, la(s) Marca(s) o el/los RIF (cada lista tiene buscador y "Seleccionar todas").')
d.n('Con Grupo o Marca, la columna derecha lista sus RIF; marque los que participan.')
d.h2('2.3 Sucursales y cajas')
d.img('dp_04_alcance_sucursales', 'Marca TODOHOGAR › RIF › Sucursales/Tiendas', 5.8)
d.p('Al marcar un RIF se cargan sus sucursales, todas marcadas por defecto, con las cajas sugeridas desde la ficha del cliente.')
d.img('dp_05_grilla_sucursales', 'Grilla de sucursales con cajas por tienda', 5.8)
d.b('Desglose por tienda: indique las cajas de cada sucursal; el total se calcula solo ("Total Cajas Cotización").')
d.b('Carga global (Nro de Cajas): indique un único total de cajas.')
d.b('Marcar / Desmarcar todas: disponible por Marca y por cada RIF.')
d.b('La etiqueta de tipología (MONOTIENDA, MULTITIENDA, MULTI-RIF…) se calcula automáticamente.')
d.note('note', 'Si el proyecto es de una sola tienda, la Ficha Técnica usa el nombre real de esa sucursal.')
d.p('En Payment Gateway y Link de Pago se elige directamente el RIF / Razón Social en un buscador.')

# 3
d.h1('3. Tipo de Patrocinio')
d.p('Indica quién paga o patrocina la implementación. Es obligatorio.')
d.h2('3.1 Patrocinada por Cliente (Directo)')
d.img('dp_06_patrocinio_cliente', 'Lista de clientes patrocinantes de la rama seleccionada', 5.6)
d.p('Se listan los RIF de la rama elegida arriba: todo el Grupo, los RIF de la Marca o los RIF seleccionados. Elija el Cliente Patrocinante (con buscador si hay más de 6). Si la rama tiene un solo RIF se selecciona automáticamente.')
d.h2('3.2 Patrocinada por Banco/Ente')
d.img('dp_07_patrocinio_banco', 'Banco Patrocinante', 5.6)
d.p('Elija el Banco Patrocinante. Si elige un Procesador, el sistema pide seleccionar el banco que operará la transacción y muestra "Patrocinador: Procesador — Banco".')

# 4
d.h1('4. Detalles de Integración y Hardware')
d.img('dp_08_integracion_hw', 'Detalles de Integración, Hardware y Seriales', 5.8)
d.h2('4.1 Integración')
d.b('Empresa Integradora: integrador que usa el cliente (o "Sin integrador").')
d.b('Aplicativo / Integración: si la empresa tiene un solo aplicativo se completa y bloquea; si tiene varios, es obligatorio elegir.')
d.b('Reel de Contactos Técnicos Responsables: técnicos del integrador para el proyecto ("Agregar Técnico Responsable"); se sugieren los registrados en el aplicativo.')
d.b('Servidor de Instalación * (Multicomercio MSC, Forum, … u "Otra" con texto libre).')
d.b('Modelo Impresora Fiscal (o "Sin impresora fiscal" / "Otro (escribir modelo)").')
d.b('Tipo de Comunicación *: SSL, VPN o No aplica.')
d.h2('4.2 Hardware y Seriales (VPOS / MPOS)')
d.b('Modelo Pinpad: del catálogo de equipos marcados como Bien.')
d.b('Patrocinador de Pinpads: El cliente, Infraestructura o Un Banco (en este caso se elige el banco/procesador).')
d.b('Seriales Pinpad: la cantidad debe ser igual a la Cantidad de Cajas. Formas de carga: Plantilla (descarga el Excel modelo), Cargar Excel, Manual (una fila) o pegar en el cuadro de lote (uno por línea o separados por coma) y "Agregar al lote". "Vaciar" borra todos.')
d.note('tip', 'Cada serial toma el Modelo Pinpad del proyecto si su fila no trae modelo, para que la Matriz de Seriales de la Ficha Técnica muestre el equipo.')

# 5
d.h1('5. Reel de Distribución de Cajas')
d.p('Define qué productos de qué bancos se implementan. Cada fila es Cantidad + Banco + Producto. El catálogo se filtra por banco y por tipo de proyecto.')
d.img('dp_09_reel_selector', 'Selector: número de cajas, banco y productos', 5.8)
d.n('Número de cajas (por producto): se precarga con la Cantidad de Cajas; editable por lote.')
d.n('Elija el Banco: se listan sus productos disponibles con su fase.')
d.n('Marque los productos (o "Seleccionar todos").')
d.n('Pulse "Agregar al Reel". Repita con otros bancos.')
d.img('dp_10_reel_grilla', 'Reel con las filas agregadas y Total grilla', 5.8)
d.p('En la grilla puede ajustar la cantidad de cada fila o eliminarla. "Total grilla" suma todas las filas.')
d.note('note', 'La distribución es independiente de la Cantidad de Cajas: un banco puede tener más productos que cajas físicas. En Payment Gateway y Link de Pago el reel registra combinaciones Banco × Producto digital sin conteo de cajas.')

# 6
d.h1('6. Anexos e Instrucciones para el Implementador')
d.img('dp_12_anexos', 'Anexos del Proyecto', 5.8)
d.b('Anexos (opcional): orden de compra, imágenes, planillas. Arrastre o seleccione varios archivos (PDF, imágenes, Word, Excel, CSV; máximo 10 MB cada uno). Se guardan en el proyecto y se envían al equipo de Implementación con la Ficha Técnica.')
d.b('Instrucciones para el Implementador (opcional, máximo 500 caracteres): notas internas, por ejemplo horarios de instalación.')

# 7
d.h1('7. Validación y envío a Implementación')
d.p('El sistema valida el formulario en tiempo real. Mientras haya errores, el botón "Enviar a Implementación" está deshabilitado y el recuadro rojo lista lo que falta:')
d.img('dp_13_errores_envio', 'Errores pendientes', 5.6)
d.table(['Validación', 'Cómo resolverla'], [
    ['Selecciona el Nivel / al menos un RIF / una sucursal', 'Complete el alcance en Parámetros'],
    ['<Sucursal>: indica la cantidad de cajas', 'Escriba las cajas de esa tienda en la grilla'],
    ['Seriales Pinpad cargados (n) ≠ Cantidad de Cajas', 'Cargue o elimine seriales hasta cuadrar'],
    ['Patrocinio: selecciona Banco o Cliente Patrocinante', 'Complete el Tipo de Patrocinio'],
    ['Agrega al menos una fila a la grilla', 'Agregue bancos y productos al Reel'],
    ['Debes seleccionar el Servidor de Instalación / Tipo de Comunicación', 'Complete Detalles de Integración'],
    ['Escribe el modelo de la impresora fiscal', 'Si eligió "Otro", escriba el modelo'],
], widths=[3.3, 3.2])
d.h2('7.1 Modal de asignación')
d.p('Al pulsar "Enviar a Implementación" el sistema consulta la ficha del cliente:')
d.b('Escenario A — Implementador asignado: "Según la ficha del cliente, este proyecto será asignado automáticamente a <Implementador> y pasará al área de operaciones como Asignado." Botones Cancelar / Confirmar y Enviar.')
d.b('Escenario B — Sin implementador: "El cliente no tiene un Implementador asignado en su ficha. El proyecto se enviará con estatus Por Asignar." Botón Aceptar.')
d.note('tip', 'Para que los proyectos lleguen asignados, defina el Implementador en la ficha del cliente (o en su Marca o Grupo, ya que se hereda).')

# 8
d.h1('8. Resultado')
d.b('Se suben los anexos y se crea el proyecto con número PRY-AAAA-MM-NNN-XXX.')
d.b('Aparece el banner verde "Proyecto … creado correctamente", indicando si se envió el correo a los destinatarios configurados (evento de Proyecto Directo en Otras Acciones) y cuántos anexos se adjuntaron. El botón "Ver Proyecto" abre el detalle.')
d.b('El formulario se reinicia para una nueva captura.')
d.img('dp_14_proyecto_creado', 'Detalle del proyecto creado en Proyectos', 6.2)
d.p('Desde el detalle se gestiona igual que cualquier proyecto: Ficha Técnica, Matriz de Implementación, Reporte de Avance, notificaciones, alertas y cambio de estatus.')

d.h1('9. Buenas prácticas')
for t in ['Verifique que el cliente, su Marca y su Grupo estén bien registrados antes de crear el proyecto.',
          'Use el nivel más alto que corresponda (Grupo o Marca) cuando el proyecto abarque varias razones sociales.',
          'Confirme las cajas por tienda con el cliente; deben cuadrar con los seriales.',
          'Adjunte la orden de compra o carta del banco como soporte.',
          'Escriba instrucciones claras de horario y contacto para el Implementador.']:
    d.b(t)

d.h1('10. Preguntas frecuentes')
for q, a in [
    ('El botón Enviar a Implementación está gris.', 'Hay errores pendientes: revise el recuadro rojo o el contador de la cabecera.'),
    ('No aparece el cliente patrocinante que busco.', 'Solo se listan los RIF de la rama seleccionada en el alcance. Amplíe el alcance o cambie de nivel.'),
    ('No aparece un producto del banco.', 'El producto no está disponible para el tipo de proyecto elegido en el catálogo del banco.'),
    ('El proyecto quedó Por Asignar.', 'El cliente no tiene Implementador en su ficha. Asígnelo desde el detalle del proyecto.'),
    ('No se envió el correo.', 'No hay destinatarios configurados para el evento de Proyecto Directo en Otras Acciones.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Operativo_Proyectos_Directos_Dic2026.docx'))
