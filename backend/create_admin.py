"""Crea la primera cuenta Administrador a partir de variables de entorno.

Ejecutar manualmente desde la carpeta backend después de cargar el esquema.
No imprime ni registra la contraseña.
"""
import os
from database import SessionLocal
import models
from passwords import hash_password


def main():
    email = os.getenv("ODONTO_BOOTSTRAP_ADMIN_EMAIL", "").strip().lower()
    password = os.getenv("ODONTO_BOOTSTRAP_ADMIN_PASSWORD", "")
    name = os.getenv("ODONTO_BOOTSTRAP_ADMIN_NAME", "").strip()

    if not email or not password or not name:
        raise SystemExit("Define ODONTO_BOOTSTRAP_ADMIN_EMAIL, ODONTO_BOOTSTRAP_ADMIN_PASSWORD y ODONTO_BOOTSTRAP_ADMIN_NAME.")
    if len(password) < 12 or len(password) > 128:
        raise SystemExit("La contraseña inicial debe tener entre 12 y 128 caracteres.")

    db = SessionLocal()
    try:
        existing = db.query(models.Usuario).filter(models.Usuario.correo == email).first()
        if existing:
            raise SystemExit("Ya existe una cuenta con ese correo; no se modificó.")
        db.add(models.Usuario(
            correo=email, contrasena=hash_password(password),
            rol="Administrador", estado="Activo", nombre=name,
            requiere_restablecer_contrasena=False,
        ))
        db.commit()
        print("Cuenta Administrador creada. Retira las variables ODONTO_BOOTSTRAP_ADMIN_*.")
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
