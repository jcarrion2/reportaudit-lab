import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import reporte_auditoria as ra


class TestAuditoria(unittest.TestCase):

    def test_sql(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = str(Path(tmp) / "test.db")
            with sqlite3.connect(db) as conn:
                conn.execute(
                    "CREATE TABLE reportes (id INTEGER, cliente TEXT, monto REAL)"
                )
                conn.execute(
                    "INSERT INTO reportes VALUES (?, ?, ?)",
                    (1, "o'brien_ltd", 100)
                )
            self.assertEqual(
                len(ra.buscar_reportes_cliente("o'brien_ltd", db)), 1
            )
            self.assertEqual(
                ra.buscar_reportes_cliente("inexistente", db), []
            )

    def test_yaml(self):
        with tempfile.TemporaryDirectory() as tmp:
            ruta = Path(tmp) / "config.yaml"
            ruta.write_text("servicio: ReportAudit")
            self.assertEqual(
                ra.cargar_configuracion(ruta),
                {"servicio": "ReportAudit"}
            )

    def test_conversion_valida(self):
        with patch.object(ra.subprocess, "run") as ejecutar:
            self.assertEqual(
                ra.convertir_a_pdf("informe.html"),
                "informe.html.pdf"
            )
            ejecutar.assert_called_once_with(
                ["wkhtmltopdf", "informe.html", "informe.html.pdf"],
                check=False
            )

    def test_conversion_invalida(self):
        for nombre in [
            "", "informe final.html", "../informe.html",
            "-informe.html", "informe.txt", "a" * 256 + ".html"
        ]:
            with self.assertRaises(ValueError):
                ra.convertir_a_pdf(nombre)

    def test_conversor_no_instalado(self):
        with patch.object(
            ra.subprocess, "run", side_effect=FileNotFoundError
        ):
            self.assertEqual(
                ra.convertir_a_pdf("informe.html"),
                "informe.html.pdf"
            )

    def test_hash(self):
        a = ra.hash_password_legacy("ejemplo")
        b = ra.hash_password_legacy("ejemplo")
        self.assertNotEqual(a, b)
        self.assertEqual(len(a.split(":")[0]), 32)
        self.assertEqual(len(a.split(":")[1]), 64)

    def test_notificacion(self):
        self.assertTrue(ra.notificar_cliente("test@example.org", "test"))


if __name__ == "__main__":
    unittest.main()
