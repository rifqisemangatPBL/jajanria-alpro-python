import mysql.connector

from ui_helpers import (
    KATEGORI_CHOICES,
    normalize_status
)


class JajanRiaStorage:

    def __init__(self):
        self.db = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="db_jajanria_python"
        )

    def create(
        self, nama, kategori, harga,
        lokasi, status="Tersedia", catatan=""
    ):
        cursor = self.db.cursor()

        sql = """
            INSERT INTO jajanan
            (nama, kategori, harga, lokasi, status, catatan)
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(sql, (
            nama, kategori, int(harga),
            lokasi, status, catatan
        ))

        self.db.commit()
        item_id = cursor.lastrowid
        cursor.close()

        return item_id

    def get_all(
        self, keyword="", kategori="Semua",
        status="Semua"
    ):
        cursor = self.db.cursor(dictionary=True)

        sql = "SELECT * FROM jajanan WHERE 1=1"
        values = []

        if keyword.strip():
            sql += """
                AND (
                    nama LIKE %s
                    OR lokasi LIKE %s
                    OR catatan LIKE %s
                )
            """

            cari = f"%{keyword.strip()}%"
            values.extend([cari, cari, cari])

        if kategori and kategori != "Semua":
            sql += " AND kategori = %s"
            values.append(kategori)

        if status and status != "Semua":
            sql += " AND status = %s"
            values.append(status)

        sql += " ORDER BY id DESC"

        cursor.execute(sql, values)
        result = cursor.fetchall()
        cursor.close()

        return result

    def get_by_id(self, item_id):
        cursor = self.db.cursor(dictionary=True)

        cursor.execute(
            "SELECT * FROM jajanan WHERE id = %s",
            (item_id,)
        )

        result = cursor.fetchone()
        cursor.close()

        return result

    def update(
        self, item_id, nama, kategori, harga,
        lokasi, status, catatan=""
    ):
        if not self.get_by_id(item_id):
            return False

        cursor = self.db.cursor()

        sql = """
            UPDATE jajanan
            SET nama = %s,
                kategori = %s,
                harga = %s,
                lokasi = %s,
                status = %s,
                catatan = %s
            WHERE id = %s
        """

        cursor.execute(sql, (
            nama, kategori, int(harga),
            lokasi, status, catatan, item_id
        ))

        self.db.commit()
        cursor.close()

        return True

    def delete(self, item_id):
        cursor = self.db.cursor()

        cursor.execute(
            "DELETE FROM jajanan WHERE id = %s",
            (item_id,)
        )

        self.db.commit()
        berhasil = cursor.rowcount > 0
        cursor.close()

        return berhasil

    def get_categories(self):
        cursor = self.db.cursor()

        cursor.execute(
            "SELECT DISTINCT kategori FROM jajanan"
        )

        categories = list(KATEGORI_CHOICES)

        for row in cursor.fetchall():
            kategori = row[0]

            if kategori not in categories:
                categories.append(kategori)

        cursor.close()

        return categories

    def get_summary(self):
        cursor = self.db.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                COUNT(*) AS total,
                COALESCE(
                    SUM(status = 'Tersedia'), 0
                ) AS tersedia,
                COALESCE(
                    SUM(status = 'Habis'), 0
                ) AS habis
            FROM jajanan
        """)

        result = cursor.fetchone()
        cursor.close()

        return result