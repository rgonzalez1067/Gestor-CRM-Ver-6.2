"""Genera la documentación de la API Externa de Contacto Inicial (v1.1) en Word."""
import sys
sys.path.insert(0, '/app/scripts')
import generate_tech_docs as g
from generate_tech_docs import Doc, NAVY

g.OUT = '/app/frontend/public/docs'
BASE = 'https://<dominio-de-gestor>/api'

d = Doc('API Externa · Contacto Inicial', 'Guía de integración v1.1 — Diciembre 2026')

d.h1('Control de versiones')
d.table(['Versión', 'Fecha', 'Cambios'], [
    ['1.0', 'Abr 2026', 'Versión inicial: registro de leads con nombre, teléfono, correo, empresa, notas y referido.'],
    ['1.0.1', 'Jun 2026', 'Seguridad: clave sin valor por defecto (servicio deshabilitado si no está configurada), comparación segura de la clave, eliminación de endpoints de importación.'],
    ['1.1', 'Dic 2026', 'Homologación con la función Contacto Inicial: tipo de referente, asignación a un ejecutivo, sede, fecha límite, notificaciones al asignado, notas máx. 300 caracteres, duplicados en ventana real de 24 h, respuesta ampliada.'],
], widths=[0.8, 0.9, 4.8])

# ---------------- PARTE A ----------------
d.h1('PARTE A — Guía para aliados y desarrolladores externos')

d.h2('1. Propósito')
d.p('La API permite que sitios web, formularios, aliados comerciales y sistemas de terceros registren '
    'prospectos (leads) directamente en el módulo Contacto Inicial de Gestor - CRM. Cada registro llega '
    'asignado a un ejecutivo, con su referente y queda visible de inmediato en la pantalla de Contacto Inicial.')

d.h2('2. Datos de conexión')
d.table(['Elemento', 'Valor'], [
    ['URL base', BASE],
    ['Formato', 'JSON (UTF-8). Header Content-Type: application/json'],
    ['Autenticación', 'Header X-API-Key: <clave entregada por Mega Soft>'],
    ['Límite de uso', '30 peticiones por hora por dirección IP'],
    ['Protocolo', 'Solo HTTPS'],
], widths=[1.6, 4.9])
d.note('warn', 'La clave es confidencial. Úsela solo desde su servidor; nunca la incluya en código de navegador, apps móviles ni repositorios públicos.')

d.h2('3. Endpoints')
d.table(['Método', 'Ruta', 'Descripción', 'Clave'], [
    ['GET', '/external/health', 'Verifica que el servicio esté disponible', 'No'],
    ['POST', '/external/contacts', 'Registra un nuevo Contacto Inicial', 'Sí'],
], widths=[0.8, 1.8, 3.1, 0.8])

d.h2('4. GET /external/health')
d.p('Respuesta 200:')
d.code('{\n  "status": "ok",\n  "service": "Gestor - CRM External API",\n  "version": "1.1"\n}')

d.h2('5. POST /external/contacts')
d.h3('5.1 Campos del cuerpo (JSON)')
d.table(['Campo', 'Tipo', 'Oblig.', 'Reglas', 'Descripción'], [
    ['contact_name', 'texto', 'Sí', '2–150 caracteres', 'Nombre completo de la persona de contacto'],
    ['phone', 'texto', 'Sí', '7–20 caracteres', 'Teléfono con código de país (ej. +584141234567)'],
    ['email', 'texto', 'Sí', 'Formato de correo, máx. 150', 'Correo del contacto (se guarda en minúsculas)'],
    ['legal_name', 'texto', 'Sí', '2–200 caracteres', 'Razón social o nombre de la empresa'],
    ['interest_notes', 'texto', 'No', 'Máx. 300 caracteres', 'Productos o servicios de interés'],
    ['referred_by', 'texto', 'No', 'Máx. 150', 'Nombre del referente (aliado, campaña, sitio). Si se omite: "API Externa"'],
    ['referente_tipo', 'texto', 'No', 'PERSONA | AREA | EMPRESA', 'Tipo de referente. Por defecto EMPRESA'],
    ['referente_empresa', 'texto', 'No', 'Máx. 150', 'Empresa del referente (cuando aplique)'],
    ['referente_persona', 'texto', 'No', 'Máx. 150', 'Persona del referente (cuando aplique)'],
    ['assigned_to_email', 'texto', 'No', 'Correo de usuario activo de Gestor', 'Ejecutivo que recibirá el lead. Si se omite, se asigna al Administrador por defecto'],
    ['sede', 'texto', 'No', 'PYME | CORP', 'Sede del lead. Si se omite, se toma la del ejecutivo asignado o PYME'],
    ['due_date', 'texto', 'No', 'AAAA-MM-DD', 'Fecha límite de primera gestión'],
], widths=[1.3, 0.6, 0.5, 1.6, 2.5])
d.note('note', 'Si el referente (referred_by) ya existe en el catálogo de Referentes de Gestor se reutiliza; si no, se crea con el tipo indicado.')

d.h3('5.2 Ejemplo de petición')
d.code(f'curl -X POST "{BASE}/external/contacts" \\\n'
       '  -H "Content-Type: application/json" \\\n'
       '  -H "X-API-Key: <SU_CLAVE>" \\\n'
       "  -d '{\n"
       '    "contact_name": "María Pérez",\n'
       '    "phone": "+584141234567",\n'
       '    "email": "maria.perez@empresa.com",\n'
       '    "legal_name": "Inversiones Ejemplo C.A.",\n'
       '    "interest_notes": "Pasarela de pago y VPOS",\n'
       '    "referred_by": "Aliado Comercial XYZ",\n'
       '    "referente_tipo": "EMPRESA",\n'
       '    "assigned_to_email": "ejecutivo@megasoft.com.ve",\n'
       '    "sede": "PYME",\n'
       '    "due_date": "2026-12-30"\n'
       "  }'")

d.h3('5.3 Respuestas')
d.p('200 — Contacto creado:', bold=True)
d.code('{\n  "status": "created",\n  "message": "Contacto registrado exitosamente en Gestor - CRM.",\n'
       '  "contact_id": "ic_3ef5872caec5",\n  "assigned_to": "Nombre del Ejecutivo",\n  "sede": "PYME",\n'
       '  "referente": { "referente_id": "ref_7d600253c65c", "nombre": "Aliado Comercial XYZ", "tipo": "EMPRESA" }\n}')
d.p('200 — Duplicado (mismo correo o teléfono recibido por la API en las últimas 24 horas):', bold=True)
d.code('{\n  "status": "duplicate",\n  "message": "Este contacto ya fue registrado en las últimas 24 horas.",\n  "contact_id": "ic_3ef5872caec5"\n}')
d.note('tip', 'Evalúe siempre el campo "status": tanto "created" como "duplicate" responden con código 200.')

d.h3('5.4 Códigos de error')
d.table(['Código', 'Causa', 'Acción sugerida'], [
    ['401', 'X-API-Key ausente o incorrecta', 'Verifique la clave entregada'],
    ['422', 'Campo obligatorio faltante, longitud o formato inválido, email inválido, notas > 300, sede o fecha mal formadas, o assigned_to_email no corresponde a un usuario activo', 'Corrija los datos según el detalle devuelto en "detail"'],
    ['429', 'Superó 30 peticiones/hora desde la misma IP', 'Reintente pasada una hora'],
    ['503', 'Servicio deshabilitado temporalmente en el servidor', 'Contacte a Mega Soft'],
], widths=[0.7, 3.4, 2.4])
d.p('Formato de error: { "detail": "mensaje" }. En errores de validación, "detail" es una lista con el campo (loc) y el motivo (msg).', italic=True, size=10)
d.note('note', 'Las validaciones del cuerpo se realizan antes que la de la clave: una petición con cuerpo inválido devuelve 422 aunque la clave sea incorrecta.')

d.h2('6. Qué ocurre en Gestor al recibir un contacto')
for t in ['Se crea el Contacto Inicial en estado Activo, con origen "API Externa".',
          'Queda asignado al ejecutivo indicado (o al Administrador por defecto) con la sede resuelta.',
          'El ejecutivo recibe una notificación en la app, un correo de asignación y aviso en tiempo real.',
          'La bitácora del contacto registra la recepción, el referente, el asignado y la fecha límite.',
          'Desde allí sigue el flujo normal: gestiones, reasignación, transferencia, conversión a cliente o cierre.']:
    d.b(t)

d.h2('7. Buenas prácticas')
for t in ['Invoque la API desde su servidor, nunca desde el navegador.',
          'Valide los datos en su formulario con las mismas reglas de la tabla 5.1.',
          'Use siempre el mismo nombre en referred_by para que sus leads se agrupen bajo un solo referente.',
          'Ante 429 o 503, reintente más tarde; no reenvíe en bucle.',
          'Guarde el contact_id devuelto para cualquier consulta posterior con Mega Soft.']:
    d.b(t)

# ---------------- PARTE B ----------------
d.h1('PARTE B — Anexo técnico interno (uso exclusivo Mega Soft)')
d.note('warn', 'Esta sección no debe compartirse con terceros.')

d.h2('B.1 Componentes')
d.table(['Elemento', 'Detalle'], [
    ['Código', 'backend/routes/external_api.py (router incluido bajo /api)'],
    ['Colección destino', 'initial_contacts (misma que la pantalla Contacto Inicial)'],
    ['Colecciones relacionadas', 'referentes (catálogo), notifications (avisos), users (asignación)'],
    ['Servicios', 'assignment_notifications.notify_initial_contact_assigned (correo), notification_service.notify (tiempo real, evento initial_contact_created)'],
], widths=[1.7, 4.8])

d.h2('B.2 Configuración')
d.table(['Variable', 'Uso'], [
    ['EXTERNAL_API_KEY', 'Clave que deben enviar los aliados. Sin valor la API responde 503 (cerrada por seguridad). Se administra como Secret por ambiente (Preview / Producción); un cambio en producción requiere volver a publicar.'],
], widths=[1.7, 4.8])
d.p('Para rotar la clave: actualizar el Secret, publicar, y entregar la nueva clave a los aliados. La clave anterior deja de funcionar de inmediato.')

d.h2('B.3 Documento guardado en initial_contacts')
d.table(['Campo', 'Valor asignado por la API'], [
    ['contact_id', 'ic_<12 hex>'],
    ['contact_name, phone, email, legal_name', 'Del cuerpo (email en minúsculas, valores sin espacios extremos)'],
    ['interest_notes', 'Del cuerpo, máx. 300'],
    ['referred_by / referente_id', 'Referente resuelto o creado (create_or_get_referente, created_by="sistema")'],
    ['assigned_to_user_id / assigned_to_name', 'Usuario de assigned_to_email o primer admin activo'],
    ['sede', 'sede del cuerpo → sede del asignado (PYME/CORP) → PYME'],
    ['due_date', 'Del cuerpo o null'],
    ['status', '"active"'],
    ['source / source_ip', '"external_api" / IP del cliente'],
    ['created_by_user_id / created_by_name', 'null / "API Externa (<referente>)"'],
    ['is_converted / converted_client_id', 'false / null'],
    ['bitacora[0]', 'action "created", user_name "Sistema (API)"'],
    ['created_at / updated_at', 'ISO-8601 UTC'],
], widths=[2.4, 4.1])

d.h2('B.4 Reglas de negocio')
for t in ['Duplicados: mismo email o teléfono con source="external_api" y created_at dentro de las últimas 24 h → status "duplicate", no se crea registro.',
          'Rate limit: 30 peticiones/h por IP, en memoria del proceso (se reinicia al reiniciar el servidor).',
          'Comparación de la clave en tiempo constante (secrets.compare_digest).',
          'La API es solo de escritura: no expone lectura, edición ni borrado de datos.']:
    d.b(t)

d.h2('B.5 Diferencias con la creación interna (pantalla)')
d.table(['Aspecto', 'Pantalla Contacto Inicial', 'API Externa'], [
    ['Teléfono / correo', 'Opcionales', 'Obligatorios (anti-spam y deduplicación)'],
    ['Adjuntos', 'Permite adjunto en la creación', 'No soportado'],
    ['Asignación', 'Según jerarquía del usuario que crea', 'Correo indicado o Administrador por defecto (sin validar jerarquía)'],
    ['Referente', 'Selección del catálogo o alta nueva', 'Por nombre; se reutiliza o se crea'],
    ['Creador', 'Usuario autenticado', 'Sistema (API)'],
], widths=[1.5, 2.4, 2.6])

d.h2('B.6 Pruebas rápidas')
d.code(f'curl {BASE}/external/health\n'
       f'curl -X POST {BASE}/external/contacts -H "X-API-Key: <clave>" -H "Content-Type: application/json" \\\n'
       '  -d \'{"contact_name":"Prueba","phone":"+584140000000","email":"prueba@ejemplo.com","legal_name":"Prueba C.A."}\'')
d.p('Borrar luego el contacto de prueba desde la pantalla Contacto Inicial.', italic=True, size=10)

print(d.save('API_Externa_Contacto_Inicial_v1.1.docx'))
