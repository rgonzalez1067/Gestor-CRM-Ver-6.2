"""Manual para el Equipo de Ventas — Jerarquía de Clientes y herencia de información."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from manual_lib import M

g.OUT = '/app/frontend/public/docs'
d = M('Manual del Equipo de Ventas · Jerarquía de Clientes', 'Grupos Económicos, Marcas, RIF y Tiendas — cómo se hereda la información — Versión Diciembre 2026')

d.h1('Objetivo')
d.p('Este manual explica cómo se organiza un cliente en Gestor en cuatro niveles y por qué es tan importante registrar bien la información en el nivel correcto: lo que se define arriba se hereda automáticamente hacia abajo y alimenta cotizaciones, proyectos, fichas técnicas, notificaciones y reportes.')

d.h1('1. Los cuatro niveles')
d.img('v_00_diagrama', 'Jerarquía de Clientes', 6.4)
d.table(['Nivel', 'Qué representa', 'Dónde se gestiona', 'Ejemplo'], [
    ['1. Grupo Económico', 'El conglomerado o holding que agrupa varias marcas y empresas', 'Clientes › Grupo Económico', 'Casiolandia'],
    ['2. Marca (Nombre de Fantasía)', 'El nombre comercial con el que el público conoce el negocio', 'Clientes › Marca o Nombre Fantasía', 'CUBITT MARGARITA'],
    ['3. RIF / Razón Social', 'La empresa legal que firma, factura y paga (tiene RIF)', 'Clientes › Razón Social', 'J-00011548-6 DISTRIBUIDORA ROWER, C.A.'],
    ['4. Tienda (Sucursal)', 'Cada punto de venta físico del RIF, con su dirección y cajas', 'Dentro de la ficha del RIF › Sucursales', 'CUBITT SAMBIL ACUARIO'],
], widths=[1.4, 2.2, 1.6, 1.4])
d.p('Reglas de pertenencia:')
d.b('Un Grupo Económico puede tener muchas Marcas.')
d.b('Una Marca pertenece a un solo Grupo Económico (o a ninguno, si no hay un grupo claro).')
d.b('Un RIF pertenece a una Marca; al asignarle la Marca, el sistema toma automáticamente el Grupo Económico de esa Marca y usa la Marca como Nombre de Fantasía.')
d.b('Una Tienda pertenece a un RIF y hereda su Marca y su Grupo; no se le asignan por separado.')

d.h1('2. ¿Qué se hereda?')
d.p('Cada nivel tiene la sección "Características Comerciales y de Implementación". Lo que se define en un nivel se hereda a todos los niveles inferiores, campo por campo:')
d.table(['Característica', 'Para qué se usa'], [
    ['Segmento (Pymes, Corporativo, Emprendedor, Mixto)', 'Sede y equipo comercial que atiende, reportes de ventas. Si nadie lo define, el RIF queda como Pymes.'],
    ['Categoría Comercial', 'Clasificación del negocio para reportes y estrategias.'],
    ['Ejecutivo Propietario', 'Vendedor dueño de la cuenta; define visibilidad y asignaciones.'],
    ['Coordinador', 'Coordinador de Implementación que recibirá los proyectos.'],
    ['Implementador', 'Implementador sugerido para los proyectos del cliente.'],
    ['Integrador', 'Empresa integradora que usa el cliente.'],
    ['Aplicativo', 'Solución del integrador instalada (el cotizador valida si tiene certificados los medios de pago que se cotizan).'],
    ['Impresora Fiscal', 'Modelo de impresora fiscal del cliente.'],
    ['Tipo de Servicio (VPOS, MPOS, Payment Gateway, Link de Pago)', 'Servicios que usa o le interesan al cliente.'],
], widths=[2.6, 3.9])

d.h2('2.1 Cómo funciona la herencia')
d.n('Grupo Económico → Marca: la Marca toma los valores del Grupo que ella no haya definido.')
d.n('Marca → RIF: el RIF toma los valores de su Marca (que ya incluyen los del Grupo).')
d.n('RIF → Tienda: cada Tienda toma los valores de su RIF.')
d.p('En cada campo aparece la opción "Heredar: <valor> (<nivel>)". Si deja "Heredar", el nivel adopta el valor de arriba. Si elige otro valor, ese nivel lo sobrescribe solo para ese campo, y desde ahí hacia abajo se hereda el nuevo valor.')
d.note('tip', 'Si un dato aplica a todo el grupo (por ejemplo, el Ejecutivo Propietario o el Integrador), defínalo una sola vez en el Grupo Económico. Así todas las marcas, RIF y tiendas quedan alineadas sin cargar nada más.')
d.note('warn', 'Cambiar un valor en un nivel superior actualiza automáticamente a todos los niveles inferiores que lo estén heredando. Los niveles que lo sobrescribieron conservan su propio valor.')

d.h2('2.2 Ejemplo práctico')
d.table(['Nivel', 'Ejecutivo Propietario definido', 'Valor efectivo'], [
    ['Grupo Casiolandia', 'Melissa García', 'Melissa García'],
    ['Marca CUBITT MARGARITA', 'Heredar', 'Melissa García (del Grupo)'],
    ['RIF DISTRIBUIDORA ROWER', 'Heredar', 'Melissa García (del Grupo)'],
    ['Tienda CUBITT SAMBIL', 'Pedro Pérez', 'Pedro Pérez (propio)'],
], widths=[2.2, 2.2, 2.1])
d.p('Si mañana el Grupo cambia a otro ejecutivo, la Marca, el RIF y todas las tiendas que heredan cambian solas; la tienda CUBITT SAMBIL mantiene a Pedro Pérez.')

d.h1('3. Contactos por nivel')
d.p('Cada nivel tiene su propio bloque de contactos (Contactos Corporativos en Grupo, Contactos de la Marca, Contactos del RIF y de cada Tienda). Cada contacto lleva un rol y su Perfilamiento de Procesos:')
d.table(['Proceso', 'Dónde se usa el contacto'], [
    ['Cotizaciones de Taller', 'Destinatarios de cotizaciones de reparación'],
    ['Cotizaciones de Imple y Equipos', 'Destinatarios de cotizaciones de implementación y equipos'],
    ['Facturación', 'Envío de facturas y temas de cobro'],
    ['Implementación', 'Ficha Técnica del proyecto y notificaciones del equipo de Implementación'],
], widths=[2.4, 4.1])
d.p('Cómo se usan los contactos de la jerarquía:')
d.b('En las notificaciones de Proyectos se muestran todos los contactos del árbol (Tienda, RIF, Marca y Grupo) con su Nivel y su Uso, y se pueden filtrar por proceso.')
d.b('En la Ficha Técnica del proyecto los contactos se consolidan sin duplicados: si una misma persona (mismo correo, o mismo nombre y teléfono) aparece en varios niveles, se muestra una sola vez con la etiqueta del nivel más alto (Grupo > Marca > RIF > Tienda).')
d.b('Si un nivel no tiene contactos propios, se usan los del nivel más cercano hacia arriba que sí los tenga.')
d.note('tip', 'Cargue al gerente general o al responsable de compras en el Grupo Económico, al responsable de la marca en la Marca, al administrador/contador en el RIF (marcado Facturación) y al encargado de cada punto de venta en la Tienda.')

d.h1('4. Grupo Económico')
d.img('v_01_grupos', 'Lista de Grupos Económicos con su árbol desplegado')
d.p('La lista muestra cada grupo con su descripción, cantidad de Marcas, RIF asociados y contactos. La flecha despliega el árbol Marcas › RIF › Sucursales. Acciones: descargar PDF del grupo, editar y eliminar.')
d.img('v_03_grupo_caracteristicas', 'Ficha del Grupo Económico', 5.6)
d.p('Campos de la ficha:')
d.b('Nombre del Grupo Económico (obligatorio) y Breve Descripción.')
d.b('Representantes Legales (opcional).')
d.b('Características Comerciales y de Implementación: se heredan a todas sus Marcas, RIF y Tiendas.')
d.b('Contactos Corporativos.')
d.b('Marcas, RIFs y Sucursales: árbol de solo consulta con todo lo que cuelga del grupo.')

d.h1('5. Marca o Nombre de Fantasía')
d.img('v_04_marcas', 'Lista de Marcas')
d.p('Filtros por Grupo, Ejecutivo y Segmento. Cada fila muestra la marca, su grupo, cantidad de RIF y contactos; la flecha despliega sus RIF.')
d.img('v_05_marca_ficha', 'Ficha de la Marca', 5.6)
d.b('Nombre de la Marca / Fantasía (obligatorio) y Grupo Económico al que pertenece.')
d.b('Características: lo que no defina se hereda del Grupo; lo que defina pasa a sus RIF y Tiendas.')
d.b('Contactos de la Marca.')
d.b('RIFs y Sucursales de la Marca (consulta).')
d.h2('5.1 Acciones masivas sobre Marcas')
d.img('v_07_marca_acciones_masivas', 'Acciones Masivas en Marcas')
d.p('Marque una o varias marcas y abra "Acciones Masivas": Eliminar Marcas vacías, Asignar Grupo Económico, Mantenimiento de Contactos (agregar, modificar o eliminar un contacto en todas las marcas seleccionadas), Reasignar Ejecutivo Propietario, Actualizar Segmento, Actualizar Categoría Comercial, Asignar Coordinador e Implementador, y Asignar Integrador y Aplicativo.')

d.h1('6. RIF / Razón Social')
d.img('v_08_clientes', 'Lista de Razón Social')
d.p('Cada fila es un RIF (Principal) con su cantidad de sucursales, Razón Social, Nombre de Fantasía/Marca, Segmento, Categoría y Contacto Principal. El buscador acepta RIF, nombre, sucursal o grupo económico.')
d.img('v_09_sucursales', 'Sucursales (Tiendas) desplegadas de un RIF')
d.h2('6.1 Ficha del RIF')
d.img('v_10_rif_ficha', 'Ficha del RIF — Datos del Cliente y Herencia de características', 5.8)
d.b('Condición, RIF y Nombre Jurídico.')
d.b('Marca o Nombre Comercial: al elegirla se completan Grupo Económico y Nombre de Fantasía.')
d.b('Segmento, Capacidad Operativa (cantidad de tiendas y cajas), Categoría Comercial, Coordinador e Implementador.')
d.b('Recuadro "Herencia de características": muestra el valor efectivo de cada característica y de qué nivel viene (por ejemplo, "RIF / Razón Social" o "Marca").')
d.img('v_11_rif_caracteristicas', 'Ficha del RIF — Ubicación, Gestión y Soluciones', 5.8)
d.b('Ubicación y Sedes: dirección fiscal, nombre y dirección de la sucursal.')
d.b('Gestión y Soluciones: Ejecutivo Propietario, Integrador, Aplicativo, Tipo de Servicio e Impresora Fiscal (heredables).')
d.img('v_13_rif_contactos', 'Contactos del RIF con su Perfilamiento de Procesos', 5.8)
d.p('Las pestañas superiores dan acceso al Resumen de Negocio del cliente y a sus Sucursales.')
d.h2('6.2 Acciones masivas sobre RIF')
d.p('En Razón Social, marque varios RIF y use Acciones Masivas: Eliminar Clientes/Sucursales, Asignar Grupo y Marca, Asignar solo Marca (cuando no hay un Grupo claro; el grupo se toma de la marca), Mantenimiento de Contactos, Asignar Coordinador e Implementador, Actualizar Segmento, Reasignar Ejecutivo Propietario, Actualizar Categoría Comercial, Asignar Integrador y Aplicativo, y Actualizar Tipo de Servicio.')

d.h1('7. Tiendas (Sucursales)')
d.p('Las tiendas se crean desde la ficha del RIF (pestaña Sucursales, o el botón de agregar sucursal en la lista) o se importan en lote. Cada tienda tiene su nombre, dirección, cantidad de cajas y contactos propios; Marca, Grupo y características se heredan del RIF.')
d.note('note', 'Cuando una cotización o proyecto es de una sola tienda, el sistema usa el nombre real de esa sucursal (no el del RIF) en la Ficha Técnica y en las matrices de seguimiento.')

d.h1('8. Impacto en Cotizaciones y Proyectos')
d.table(['Proceso', 'Cómo usa la jerarquía'], [
    ['Alcance de la cotización / Proyecto Directo', 'Se puede cotizar a nivel Grupo, Marca o RIF y elegir las tiendas. Cada RIF tiene un botón Marcar/Desmarcar todas sus sucursales.'],
    ['Patrocinio por el Cliente', 'Se elige el cliente patrocinante entre los RIF de la rama seleccionada (todo el Grupo, o la Marca, etc.).'],
    ['Validación de certificación', 'El cotizador usa el Integrador/Aplicativo heredado para advertir si un medio de pago no está certificado.'],
    ['Asignaciones', 'Ejecutivo, Coordinador e Implementador heredados se proponen automáticamente.'],
    ['Ficha Técnica y notificaciones', 'Usan los contactos de todo el árbol, deduplicados y priorizados por nivel.'],
    ['Reportes de ventas', 'Agrupan por Segmento, Ejecutivo, Marca y Grupo.'],
], widths=[2.2, 4.3])

d.h1('9. Buenas prácticas para Ventas')
for t in ['Antes de crear un RIF, busque si su Marca y su Grupo ya existen para no duplicarlos.',
          'Defina las características en el nivel más alto donde sean ciertas para todo lo que está debajo.',
          'Use la sobrescritura solo para excepciones reales (una tienda con otro ejecutivo, una marca con otro integrador).',
          'Mantenga al menos un contacto con correo en cada nivel relevante y marque bien sus procesos (Facturación, Implementación, etc.).',
          'No cargue la misma persona en todos los niveles: basta con el nivel más alto que le corresponda.',
          'Use las Acciones Masivas para corregir muchos registros a la vez en lugar de editarlos uno por uno.']:
    d.b(t)

d.h1('10. Preguntas frecuentes')
for q, a in [
    ('Cambié el Ejecutivo en la Marca y una tienda no cambió.', 'Esa tienda (o su RIF) tiene el campo sobrescrito. Ábrala y vuelva a elegir "Heredar".'),
    ('¿Por qué un RIF quedó en segmento Pymes si no lo elegí?', 'Si ningún nivel define el Segmento, el sistema asigna Pymes por defecto.'),
    ('El RIF no tiene Grupo Económico.', 'Asígnele una Marca que pertenezca a un Grupo, o asigne el Grupo a la Marca; el RIF lo toma automáticamente.'),
    ('No veo los contactos del Grupo en la notificación del proyecto.', 'Verifique que tengan correo y el proceso correcto; el filtro de Uso de la notificación puede estar ocultándolos.'),
]:
    d.p(q, bold=True); d.p(a)

print(d.save('Manual_Ventas_Jerarquia_Clientes_Dic2026.docx'))
