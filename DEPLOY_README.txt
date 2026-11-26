ODONTOSOFT — DESPLIEGUE EN RENDER
=================================

IMPORTANTE: este repositorio NO es Django. La aplicación es FastAPI + SQLAlchemy +
PostgreSQL y un frontend estático React compilado con esbuild. Esta guía corresponde
a esa arquitectura.

ADVERTENCIA SOBRE EL PLAN GRATUITO
----------------------------------
Render Free sirve para pruebas y demostraciones, no para operar un sistema clínico
con datos reales. A la fecha de esta guía:
- Los servicios web gratuitos se suspenden tras 15 minutos sin tráfico y tardan
  alrededor de un minuto en despertar.
- El sistema de archivos del servicio es efímero. No guardes allí expedientes,
  fotos, documentos ni una base SQLite.
- PostgreSQL Free tiene límite de 1 GB, expira a los 30 días y no incluye backups.
- El servicio gratuito puede reiniciarse. El programador APScheduler se detiene
  cuando el servicio duerme y no garantiza recordatorios puntuales.
- Render Free bloquea conexiones SMTP salientes en los puertos 25, 465 y 587.
  Los correos automáticos por SMTP de esta versión no funcionarán desde ese plan.
- El dictado Vosk carga un modelo de reconocimiento en memoria. La instancia
  gratuita dispone de recursos muy limitados (512 MB); el endpoint puede quedarse
  sin memoria o ser lento.
No uses esta modalidad para historiales clínicos reales ni datos personales sensibles.
Para producción real se necesita, como mínimo, base de datos con backups y retención
adecuada, cómputo siempre activo, almacenamiento persistente/externo y revisión de
seguridad y privacidad aplicable en Colombia.

1. ARQUITECTURA A DESPLEGAR
---------------------------
1) API: Render Web Service, Python, carpeta raíz backend.
2) Web: Render Static Site, carpeta raíz frontend.
3) Datos: Render PostgreSQL (solo pruebas; expira a los 30 días en Free).

No se usa Django, settings.py, Gunicorn, WhiteNoise ni migraciones Django.
Render termina HTTPS delante del servicio; Uvicorn escucha en 0.0.0.0:$PORT.

2. REQUISITOS PREVIOS
---------------------
- Cuenta Render.
- Repositorio GitHub con el contenido de esta carpeta OdontoSoft.
- Proyecto PostgreSQL creado en Render.
- Tener a mano los archivos SQL de database/.
- No subir .env ni contraseñas al repositorio.
- No publicar la base de demostración con contraseñas conocidas.

3. PREPARAR Y SUBIR A GITHUB
----------------------------
1) Descomprime OdontoSoft_Render.zip.
2) Abre la carpeta OdontoSoft y verifica que .gitignore esté en la raíz.
3) Revisa los archivos .env: solo sube backend/.env.example, nunca backend/.env.
4) Crea un repositorio privado en GitHub y sube el contenido de la carpeta OdontoSoft
   (no la carpeta contenedora ni el ZIP).
5) Comprueba en GitHub que no aparezcan archivos .env, respaldos .dump/.sql privados,
   claves, archivos de base de datos ni datos reales.

4. CREAR POSTGRESQL EN RENDER
-----------------------------
1) En Render Dashboard pulsa New + > PostgreSQL.
2) Asigna un nombre, por ejemplo odontosoft-db.
3) Selecciona Free solo para pruebas. Confirma región y crea la base.
4) Copia la Internal Database URL desde la página de la base. No la compartas.
5) Render suele proporcionar DATABASE_URL al vincular la base desde el panel del
   servicio. La aplicación ahora acepta DATABASE_URL y conserva DB_* para desarrollo.
6) La base Free expira a los 30 días. Exporta datos de prueba antes de esa fecha;
   no existe backup administrado en el plan gratuito.

5. PREPARAR EL ESQUEMA DE LA BASE
---------------------------------
La aplicación NO usa Alembic ni Django migrations. El archivo main.py verifica que
existan tablas, columnas y un trigger de auditoría. No basta con crear una base vacía.

Para una base nueva de pruebas:
1) Abre la base PostgreSQL de Render y copia su External Database URL temporalmente
   para conectar una herramienta PostgreSQL desde tu equipo (pgAdmin/psql).
2) Abre database/odontosoft_ultimate.sql y ejecútalo completo sobre la base vacía.
   El README de database/ indica que este SQL crea la versión de demostración con
   cuentas y datos ficticios. No uses esos accesos conocidos para una instalación
   con información real; cambia las contraseñas inmediatamente y elimina los datos
   ficticios que no necesites.
3) Verifica que la instalación contiene las migraciones integradas: auditoría clínica,
   bloqueos de agenda, catálogo/correos, encuestas, identificación, facturación,
   adjuntos clínicos y el trigger de auditoría.
4) No ejecutes el SQL completo sobre una base que ya tenga tablas. Para actualizar una
   base existente, realiza primero un backup fuera del plan Free y aplica únicamente
   las migraciones que falten, en el orden documentado en database/README.md y
   docs/puesta-en-produccion-y-respaldos.md.
5) Si main.py falla con “Falta la migración ...”, el esquema no corresponde a esta
   versión. No intentes resolverlo borrando tablas: revisa la migración exacta.

6. DESPLEGAR LA API (WEB SERVICE)
---------------------------------
1) Render Dashboard > New + > Web Service.
2) Conecta GitHub y selecciona el repositorio.
3) Configura:
   - Name: odontosoft-api
   - Language/Runtime: Python
   - Branch: la rama que subiste (por ejemplo main)
   - Root Directory: backend
   - Build Command: bash build.sh
   - Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT --workers 1
   - Instance Type: Free (solo pruebas)
4) En Environment > Add Environment Variable configura:

   ODONTO_ENV = production
   DATABASE_URL = (Internal Database URL de Render PostgreSQL)
   ODONTO_WEB_ORIGINS = https://NOMBRE-WEB.onrender.com
   FRONTEND_URL = https://NOMBRE-WEB.onrender.com

   Sustituye NOMBRE-WEB por el subdominio real de la Static Site. Si aún no existe,
   crea primero la Static Site o vuelve luego y actualiza estas dos variables.
5) Opcionales, solo si se configura correo:
   MAIL_SERVER, MAIL_PORT, MAIL_USERNAME, MAIL_PASSWORD, MAIL_FROM.
   Nota: SMTP por puertos 25/465/587 está bloqueado en Render Free; estas variables
   no eliminan esa restricción.
6) No configures DEBUG, ALLOWED_HOSTS, SECRET_KEY ni DATABASE_URL de Django:
   son variables de Django y no corresponden a esta aplicación. FastAPI ya mantiene
   debug=False; ODONTO_ENV controla su modo.
7) Pulsa Create Web Service y revisa los logs del build y del arranque.
8) La API debe iniciar sin error de esquema. Prueba:
   https://NOMBRE-API.onrender.com/
   https://NOMBRE-API.onrender.com/health
   La ruta /health debe indicar status healthy y database connected.
   La documentación Swagger se desactiva en producción por diseño.

7. DESPLEGAR EL FRONTEND (STATIC SITE)
--------------------------------------
1) Render Dashboard > New + > Static Site.
2) Selecciona el mismo repositorio.
3) Configura:
   - Name: odontosoft-web
   - Branch: la misma rama
   - Root Directory: frontend
   - Build Command: npm ci && npm run build
   - Publish Directory: dist
4) Antes de desplegar, agrega la variable de entorno de build:
   ODONTO_API_ORIGIN = https://NOMBRE-API.onrender.com
   Usa el dominio real de la API. Esta variable se incorpora durante el build.
5) Crea el sitio. Render entrega una URL https://NOMBRE-WEB.onrender.com.
6) Regresa al Web Service de la API y establece ODONTO_WEB_ORIGINS y FRONTEND_URL
   exactamente con ese origen HTTPS, sin rutas ni barra final.
7) Guarda los cambios y ejecuta Manual Deploy > Deploy latest commit en la API.
8) Si cambias ODONTO_API_ORIGIN, vuelve a desplegar la Static Site para recompilar.

8. CUENTA ADMINISTRADOR
-----------------------
Esta aplicación no tiene un “superuser” de Django. El rol de mayor privilegio es
"Administrador" en la tabla usuario.

Se incluye backend/create_admin.py para crear una cuenta Administrador en una base
que ya tenga el esquema. Ejecuta el script manualmente desde backend, en un equipo
con Python y acceso a la base de datos. Define estas variables solo en esa sesión:

   ODONTO_BOOTSTRAP_ADMIN_EMAIL
   ODONTO_BOOTSTRAP_ADMIN_PASSWORD
   ODONTO_BOOTSTRAP_ADMIN_NAME

La contraseña debe tener al menos 12 caracteres. En PowerShell, por ejemplo:

   $env:ODONTO_BOOTSTRAP_ADMIN_EMAIL = "admin@tu-dominio.com"
   $env:ODONTO_BOOTSTRAP_ADMIN_NAME = "Administración"
   $env:ODONTO_BOOTSTRAP_ADMIN_PASSWORD = "UNA_CLAVE_LARGA_Y_UNICA"
   python create_admin.py

Usa el External Database URL de Render en DATABASE_URL para esta operación local;
no la publiques ni la pegues en chats. Luego elimina DATABASE_URL y las tres
variables ODONTO_BOOTSTRAP_ADMIN_* de la sesión. El script no modifica una cuenta
si el correo ya existe y almacena la contraseña con Argon2id.
No pongas la contraseña del administrador en build.sh ni en GitHub. El plan Free no
ofrece Shell/SSH para ejecutar comandos dentro del servicio.

9. VARIABLES DE ENTORNO
-----------------------
Obligatorias en API:
- ODONTO_ENV: production
- DATABASE_URL: URL PostgreSQL de Render. Alternativamente, para desarrollo,
  DB_USER, DB_PASSWORD, DB_HOST, DB_PORT y DB_NAME.
- ODONTO_WEB_ORIGINS: origen exacto HTTPS de la Static Site.
- FRONTEND_URL: origen público del frontend para enlaces enviados por correo.

Opcionales:
- MAIL_SERVER: servidor SMTP (no utilizable por puertos bloqueados en Free).
- MAIL_PORT: puerto SMTP.
- MAIL_USERNAME: usuario SMTP.
- MAIL_PASSWORD: contraseña/app-password SMTP.
- MAIL_FROM: remitente.
- ODONTO_DICTADO_MODELO: ruta del modelo Vosk; por defecto usa backend/modelos/
  vosk-model-small-es-0.42 incluido en el repositorio.

Frontend (variable de build):
- ODONTO_API_ORIGIN: URL HTTPS pública de la API, sin barra final.

No agregues SECRET_KEY, DEBUG, ALLOWED_HOSTS ni STATIC_ROOT: son ajustes Django,
no variables utilizadas por el código FastAPI actual. No guardes credenciales en
archivos versionados.

10. build.sh Y MIGRACIONES
--------------------------
backend/build.sh instala las dependencias Python. No ejecuta SQL automáticamente.
Esto es intencional: no hay Alembic y la aplicación necesita un esquema completo
con trigger de auditoría y migraciones clínicas en orden. Ejecutar scripts SQL a
ciegas en cada deploy puede duplicar o dañar datos. Los archivos estáticos los
compila el servicio Static Site con npm ci && npm run build.

11. LIMITACIONES FUNCIONALES EN FREE
------------------------------------
- Sin tráfico durante 15 minutos, la API duerme; el primer acceso puede tardar cerca
  de un minuto. No es un error del frontend.
- El programador APScheduler corre dentro del proceso API. Al dormir/reiniciarse la
  instancia, los recordatorios/cumpleaños/correos no tienen ejecución garantizada.
  Mantén una sola instancia; no escales horizontalmente.
- El SMTP saliente por puertos 25/465/587 está bloqueado en Free. Los correos
  automáticos requieren cambiar la integración a un proveedor con API HTTPS o usar
  un plan/servicio compatible.
- El dictado Vosk puede consumir demasiada memoria para 512 MB.
- Los archivos subidos se guardan en PostgreSQL según el diseño actual; vigila el
  límite de 1 GB y el crecimiento de adjuntos. No uses almacenamiento local del
  contenedor.
- No se encontró uso explícito de WebSockets en el código Python/JS inspeccionado.
- La app móvil Expo/React Native no se despliega como Static Site; este despliegue
  cubre la web React y la API.

12. VERIFICACIONES DESPUÉS DEL DESPLIEGUE
----------------------------------------
[ ] GET / devuelve OdontoSoft API.
[ ] GET /health indica healthy y database connected.
[ ] La página web carga sin errores de recursos.
[ ] El login y logout funcionan desde el dominio web HTTPS.
[ ] Las peticiones API no fallan por CORS.
[ ] Un usuario Administrador de prueba puede iniciar sesión.
[ ] Las rutas de agenda, pacientes y citas funcionan con datos ficticios.
[ ] Se prueba el flujo de adjuntos con archivos de prueba y se comprueba PostgreSQL.
[ ] Se comprueba que los correos se consideran no disponibles en Free.
[ ] Se comprueba el comportamiento de despertar tras inactividad.

13. SOLUCIÓN DE PROBLEMAS
-------------------------
- "Falta la migración ...": la base no tiene el esquema requerido. Aplica la migración
  correspondiente siguiendo database/README.md; no borres la base a ciegas.
- "Configura explícitamente la conexión ...": define DATABASE_URL o los cinco DB_*.
- "Define los orígenes explícitos ...": configura ODONTO_WEB_ORIGINS con el origen
  HTTPS exacto de la web.
- Error CORS: ODONTO_WEB_ORIGINS debe coincidir exactamente con el dominio web,
  sin ruta, comodín ni barra final. Guarda y reinicia/redeploy la API.
- Failed to fetch: comprueba ODONTO_API_ORIGIN en el build de la Static Site, que la
  API esté activa y que /health responda.
- Error 503 al despertar: espera a que el servicio Free termine de arrancar y recarga.
- Error de memoria en /dictado: la instancia Free puede ser insuficiente para Vosk.
- Correos no salen: Render Free bloquea SMTP 25/465/587; no es un error de contraseña.
- Login no funciona: confirma que el usuario esté Activo, rol válido y contraseña
  válida. No uses contraseñas de demostración en un entorno compartido.
- Static Site muestra 404 al navegar a una ruta interna: configura Rewrite Rule
  /* -> /index.html (Status 200) en Redirects/Rewrites de Render si el sitio no
  aplica el fallback automáticamente.
- Error de conexión DB: usa Internal Database URL desde el servicio Render cuando
  ambos estén en Render y misma región. No compartas la URL ni sus credenciales.

14. ENLACES OFICIALES
---------------------
Render Free: https://render.com/docs/free
Render Static Sites: https://render.com/docs/static-sites
Render FastAPI: https://render.com/hosting/fastapi
Render PostgreSQL: https://render.com/docs/databases

FIN
