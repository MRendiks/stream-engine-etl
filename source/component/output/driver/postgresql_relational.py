from typing import Any

from loguru import logger

from component.output.driver import OutputDriver
from service.postgresql import get_db_session, upsert_table, insert_table
from service import Service


class PostgresqlRelationalOutputDriver(OutputDriver):
    """
    Output driver untuk menyimpan data ke PostgreSQL dengan struktur tabel relasional.

    Dirancang bekerja berpasangan dengan RelationalMappingProcessDriver.
    Menerima dict berisi hasil mapping per tabel, lalu melakukan upsert/insert
    ke setiap tabel dalam SATU transaksi atomik.

    Jika salah satu tabel gagal, seluruh transaksi di-rollback.

    Config JSON (di resources/config/*.json):
        {
          "output": [{
            "type": "postgresql_relational",
            "url": "postgresql://app:app@db.internal.ebdesk.com:2494/app-event-base-dev",
            "schema": "public",
            "table_options": {
              "video_tags": {
                "insert_only": true
              }
            }
          }]
        }

    Parameter:
        url (str, required):
            Connection string PostgreSQL.
        schema (str, optional, default="public"):
            Schema default jika tidak didefinisikan per-tabel.
        table_options (dict, optional):
            Override opsi per-tabel. Key = nama tabel.
            Opsi yang didukung:
              - insert_only (bool): Jika true, gunakan INSERT biasa (tanpa ON CONFLICT).
                Berguna untuk tabel junction/many-to-many yang tidak memiliki PK unik.
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert (
            "url" in kwargs
        ), "Parameter 'url' wajib disediakan untuk postgresql_relational output"

        self.kwargs = kwargs
        self.default_schema = kwargs.get("schema", "public")
        self.table_options = kwargs.get("table_options", {})
        self.batch_size = kwargs.get("batch_size", 100)
        self.buffer = []

    def put(self, data: dict):
        """
        Memasukkan data ke internal buffer.
        Jika buffer mencapai batch_size, lakukan _process_bulk().

        Args:
            data (dict): Output dari RelationalMappingProcessDriver.
        """
        if not isinstance(data, dict):
            logger.error(
                f"[postgresql_relational] Data harus berupa dict (output dari mapping_relational), "
                f"bukan {type(data)}. Skip."
            )
            return

        self.buffer.append(data)

        if len(self.buffer) >= self.batch_size:
            self._process_bulk()

    def _process_bulk(self):
        """
        Mengeksekusi semua data dalam buffer ke PostgreSQL dalam SATU transaksi atomik.
        """
        if not self.buffer:
            return

        engine = Service.postgresql_service(url=self.kwargs["url"])

        with get_db_session(engine) as session:
            try:
                for data in self.buffer:
                    for table_name, rows in data.items():
                        if rows is None:
                            # Tabel ini di-skip via skip_if atau logic lain
                            continue

                        # Normalisasi ke list
                        if isinstance(rows, dict):
                            rows = [rows]
                        elif not isinstance(rows, list):
                            logger.warning(
                                f"[postgresql_relational] Tabel '{table_name}' memiliki tipe data "
                                f"tidak dikenal: {type(rows)}, skip."
                            )
                            continue

                        # Ambil opsi khusus untuk tabel ini
                        tbl_opts = self.table_options.get(table_name, {})
                        is_insert_only = tbl_opts.get("insert_only", False)

                        # Schema bisa di-override per tabel via table_options
                        schema = tbl_opts.get("schema", self.default_schema)

                        for row in rows:
                            if not row:
                                continue
                            if is_insert_only:
                                insert_table(session, table_name, row, schema=schema)
                            else:
                                upsert_table(session, table_name, row, schema=schema)

                # Commit seluruh transaksi setelah semua data di buffer berhasil
                session.commit()
                logger.info(
                    f"[postgresql_relational] Bulk commit berhasil untuk {len(self.buffer)} baris event."
                )

            except Exception as e:
                session.rollback()
                logger.error(
                    f"[postgresql_relational] Rollback transaksi bulk karena error: {e}"
                )
                raise
            finally:
                self.buffer.clear()

    def before_exit(self):
        """
        Pastikan sisa data di buffer dieksekusi sebelum worker mati.
        """
        self._process_bulk()
