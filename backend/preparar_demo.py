"""Prepara una copia de demostración local a partir del ZIP de Windows."""

from contextlib import closing
from getpass import getpass
from hashlib import sha256
from pathlib import Path
from platform import machine
import subprocess
import sys
from tempfile import NamedTemporaryFile


BACKEND = Path(__file__).resolve().parent
RAIZ = BACKEND.parent
VENV = RAIZ / ".venv"
REQUISITOS = BACKEND / "requirements.txt"
BASE = "odontosoft_ultimate"
SQL = RAIZ / "database" / f"{BASE}.sql"
ENV = BACKEND / ".env"


def preparar_python():
    python = VENV / "Scripts" / "python.exe"
    if not python.is_file():
        print("Creando el entorno de Python...", flush=True)
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)

    sello = VENV / ".requisitos-odontosoft"
    revision = sha256(REQUISITOS.read_bytes()).hexdigest()
    if not sello.is_file() or sello.read_text(encoding="ascii") != revision:
        print("Instalando las dependencias de OdontoSoft. Necesitas internet.", flush=True)
        subprocess.run([str(python), "-m", "pip", "install", "-r", str(REQUISITOS)], check=True)
        sello.write_text(revision, encoding="ascii")
    return python


def preparar_base(ajustes):
    import psycopg2
    from psycopg2 import errors, sql

    conexion = {
        "host": ajustes["DB_HOST"],
        "port": ajustes["DB_PORT"],
        "user": ajustes["DB_USER"],
        "password": ajustes["DB_PASSWORD"],
        "connect_timeout": 5,
    }
    try:
        servidor = psycopg2.connect(dbname="postgres", **conexion)
    except psycopg2.OperationalError:
        raise RuntimeError(
            "No se pudo entrar a PostgreSQL. Comprueba que el servicio PostgreSQL esté iniciado "
            "y que el puerto, el usuario y la contraseña sean correctos."
        ) from None

    try:
        with closing(servidor), servidor.cursor() as cursor:
            servidor.autocommit = True
            cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (BASE,))
            if cursor.fetchone() is None:
                try:
                    cursor.execute(sql.SQL("CREATE DATABASE {} ENCODING 'UTF8' TEMPLATE template0").format(sql.Identifier(BASE)))
                except errors.DuplicateDatabase:
                    pass

        with closing(psycopg2.connect(dbname=BASE, **conexion)) as demo, demo.cursor() as cursor:
            demo.autocommit = True
            cursor.execute("SELECT pg_advisory_lock(hashtext(current_database()), hashtext('odonto-preparar-demo'))")
            cursor.execute("SELECT tablename FROM pg_catalog.pg_tables WHERE schemaname = 'public'")
            tablas = {fila[0] for fila in cursor.fetchall()}
            if not tablas:
                cursor.execute(SQL.read_text(encoding="utf-8-sig"))
                print(f"Base {BASE} preparada con registros ficticios.")
                return

            requeridas = {"usuario", "cita", "adjunto_clinico", "correo_programado", "factura", "encuesta_cita"}
            if requeridas <= tablas:
                cursor.execute("SELECT 1 FROM public.usuario WHERE correo = %s", ("admin@odontosoft.example",))
                if cursor.fetchone() is not None:
                    print(f"Se reutilizó la base de demostración {BASE}.")
                    return
            raise RuntimeError(f"La base {BASE} ya contiene tablas y no se reconoce como la demo de este ZIP.")
    except errors.InsufficientPrivilege:
        raise RuntimeError("Usa un usuario de PostgreSQL con permiso para crear y preparar la base, como postgres.") from None
    except psycopg2.Error as exc:
        codigo = exc.pgcode or "sin código SQL"
        raise RuntimeError(f"PostgreSQL no pudo preparar {BASE} ({codigo}).") from None


def guardar_configuracion(ajustes):
    from dotenv import dotenv_values

    def entre_comillas(valor):
        valor = valor.replace("\\", "\\\\").replace("'", "\\'")
        return "'" + valor.replace("${", "${_ODONTO_DEMO_DOLAR}{") + "'"

    with NamedTemporaryFile(mode="w", encoding="utf-8", dir=BACKEND, prefix=".env.", delete=False) as salida:
        temporal = Path(salida.name)
    try:
        lineas = ["_ODONTO_DEMO_DOLAR='$'"]
        lineas.extend(f"{clave}={entre_comillas(valor)}" for clave, valor in ajustes.items())
        temporal.write_text("\n".join(lineas) + "\n", encoding="utf-8")
        verificado = dotenv_values(temporal)
        if any(verificado.get(clave) != valor for clave, valor in ajustes.items()):
            raise RuntimeError("No se pudo guardar la conexión. Revisa los valores ingresados.")
        temporal.rename(ENV)
    except FileExistsError:
        raise RuntimeError("Ya existe backend/.env. OdontoSoft abrirá con esa configuración desde Iniciar OdontoSoft.cmd.") from None
    finally:
        temporal.unlink(missing_ok=True)


def configurar():
    if ENV.exists():
        print("OdontoSoft ya tiene un archivo backend/.env y usará esa configuración.")
        return

    print("Configuración de la demostración de OdontoSoft")
    print("Necesitas PostgreSQL instalado y activo en este equipo.")
    usuario = input("Usuario de PostgreSQL [postgres]: ").strip() or "postgres"
    puerto = input("Puerto de PostgreSQL [5432]: ").strip() or "5432"
    if not puerto.isascii() or not puerto.isdecimal() or len(puerto) > 5 or not 1 <= int(puerto) <= 65535:
        raise RuntimeError("Escribe un puerto entre 1 y 65535. El puerto habitual es 5432.")
    clave = getpass("Contraseña de PostgreSQL (no aparece mientras escribes): ")
    ajustes = {"DB_HOST": "127.0.0.1", "DB_PORT": puerto, "DB_USER": usuario, "DB_PASSWORD": clave, "DB_NAME": BASE}
    preparar_base(ajustes)
    guardar_configuracion(ajustes)
    print("Preparación terminada. Se abrirá OdontoSoft.")


def main():
    try:
        if sys.version_info < (3, 11) or machine().upper() != "AMD64":
            raise RuntimeError("Instala Python 3.14 para Windows de 64 bits (x64).")
        if not all(archivo.is_file() for archivo in (REQUISITOS, SQL, RAIZ / "frontend" / "dist-desktop" / "index.html")):
            raise RuntimeError("Extrae todo el ZIP antes de abrir Preparar OdontoSoft.cmd.")
        if sys.argv[1:] == ["--configurar"]:
            configurar()
            return 0
        python = preparar_python()
        return subprocess.run([str(python), str(Path(__file__).resolve()), "--configurar"]).returncode
    except RuntimeError as exc:
        print(exc, file=sys.stderr)
    except subprocess.CalledProcessError:
        print("Falló la preparación de Python. Revisa el mensaje anterior y tu conexión a internet.", file=sys.stderr)
    except (OSError, EOFError):
        print("Abre el asistente desde una carpeta extraída donde puedas guardar archivos.", file=sys.stderr)
    except KeyboardInterrupt:
        print("Preparación cancelada.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
