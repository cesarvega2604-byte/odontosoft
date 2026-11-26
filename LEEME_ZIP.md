# Abrir OdontoSoft en Windows

1. Haz clic derecho sobre el ZIP, elige **Extraer todo** y abre la carpeta **OdontoSoft** que quedó extraída.
2. Si aún no los tienes, instala [Python 3.14 para Windows x64](https://www.python.org/downloads/windows/) y [PostgreSQL](https://www.postgresql.org/download/windows/). Anota la contraseña que definas para el usuario `postgres`. Deja activo el servicio de PostgreSQL.
3. Abre **Iniciar OdontoSoft.cmd**. En el primer inicio se instalarán las dependencias de Python. Mantén la conexión a internet durante este paso.
4. Cuando el asistente pregunte por el usuario y el puerto, pulsa **Enter** para aceptar `postgres` y `5432` si usaste los valores habituales. Escribe tu contraseña de PostgreSQL y pulsa **Enter**. La contraseña se escribe sin mostrar caracteres en pantalla.
5. El asistente prepara `odontosoft_ultimate` con datos ficticios y abre OdontoSoft. Para volver a entrar, abre **Iniciar OdontoSoft.cmd** con PostgreSQL activo.

La interfaz web ya viene compilada. Puedes usar **OdontoSoft.ico** para un acceso directo.

## Cuentas de demostración

| Rol | Correo |
| --- | --- |
| Administrador | `admin@odontosoft.example` |
| Odontólogo | `odontologo@odontosoft.example` |
| Paciente | `paciente@odontosoft.example` |

Las tres cuentas usan la contraseña **`ExpoOdonto2026!`**. Es distinta de la contraseña de PostgreSQL y es solo para la demostración local.

## Si aparece un error

- Si Windows no encuentra Python, instálalo y vuelve a abrir el lanzador.
- Si falla la conexión a PostgreSQL, abre **Servicios** en Windows y comprueba que el servicio `postgresql` esté iniciado. Vuelve a ejecutar el lanzador con la contraseña que elegiste al instalar PostgreSQL.
- Si ya usas OdontoSoft y necesitas entrar a una base anterior, conserva tu `backend/.env` privado y consulta la [guía de escritorio](docs/odonto-escritorio.md).

El asistente guarda la conexión en `backend/.env` de tu copia local. La demostración funciona con datos ficticios y el envío de correos requiere configurar un proveedor en ese equipo.
