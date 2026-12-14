"""Produce una matriz de revisión sin publicar fragmentos de código fuente.

Las decisiones incluidas aquí se basan en inspección del flujo y tipos reales.
Los demás hallazgos permanecen explícitamente pendientes.
"""
import argparse
import csv
import json
from pathlib import Path


def assessment(finding):
    path = finding["archivo"]
    line = finding["linea"]
    description = finding["descripcion"]
    if path == "product-service/app/db/seed.py":
        return "FALSO_POSITIVO", "Rutina de semilla interna con catálogo estático; usa SQLAlchemy parametrizado y los print no son HTML ni respuesta HTTP."
    if path == "ms-users-nestjs/src/database/seed.ts" and line in {64, 80, 96, 113, 129} and "secretos embebidos" in description:
        return "REAL_CORREGIDA_EN_PR4", "Contraseña fija de cinco cuentas de demostración; PR #4 exige DEMO_SEED_PASSWORD efímero."
    if path == "ms-users-nestjs/src/config/env.schema.ts" and line == 58 and "secretos embebidos" in description:
        return "FALSO_POSITIVO", "Es validación de longitud de JWT_SECRET mediante Zod; no contiene valor de secreto."
    if path == "ms-users-nestjs/src/auth/interfaces/jwt-payload/jwt-payload.interface.ts" and "secretos embebidos" in description:
        return "FALSO_POSITIVO", "Interfaz TypeScript declara campos del payload; no contiene credenciales."
    if path == "ms-users-nestjs/src/app.module.ts" and "CORS" in description:
        return "FALSO_POSITIVO", "La configuración CORS efectiva está en main.ts y usa CORS_ORIGINS explícitos, sin credenciales."
    if path == "product-service/app/security/dependencies.py" and "JWT" in description:
        return "FALSO_POSITIVO", "La dependencia llama validate_user_token en el servicio de usuarios y falla ante token inválido."
    if path in {"product-service/app/crud/product.py", "product-service/app/crud/category.py"} and "Inyección SQL" in description:
        return "FALSO_POSITIVO", "La consulta usa select() y expresiones parametrizadas de SQLAlchemy; no concatena SQL."
    if path == "product-service/app/api/v1/endpoints/products.py" and "BOLA" in description:
        return "FALSO_POSITIVO", "El catálogo es global; el endpoint exige roles y no hay propiedad por usuario que omita comprobar."
    if path in {"product-service/app/crud/product.py", "product-service/app/crud/category.py", "product-service/app/crud/product_category.py"} and "Asignación masiva" in description:
        return "FALSO_POSITIVO", "La entrada llega mediante DTO Pydantic con campos permitidos; requiere prueba de esquema para cierre definitivo."
    return "PENDIENTE", "Requiere revisión de flujo, configuración o prueba específica; no se descarta."


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("report", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    report = json.loads(args.report.read_text(encoding="utf-8"))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(["numero", "id", "archivo", "linea", "descripcion_modelo", "confianza", "estado_revision", "justificacion"])
        for index, finding in enumerate(report["hallazgos"], 1):
            status, reason = assessment(finding)
            writer.writerow([index, finding["id"], finding["archivo"], finding["linea"], finding["descripcion"], finding["confianza"], status, reason])


if __name__ == "__main__":
    main()
