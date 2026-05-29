import json
import glob
import os
from typing import Iterator

from loguru import logger

from component.input.driver import InputDriver


class FileInputDriver(InputDriver):
    """
    Input driver untuk membaca data dari file JSON lokal.
    Digunakan untuk testing pipeline tanpa perlu koneksi ke Kafka, Beanstalk, dll.

    Format file yang didukung:
      1. Single object JSON   — { ... }
      2. Array of objects     — [ { ... }, { ... } ]
      3. JSONL (JSON Lines)   — satu JSON object per baris (newline-delimited)

    Config JSON (di resources/config/*.json):
        {
          "input": {
            "type": "file",
            "path": "resources/test_data/test.json",
            "repeat": 1
          }
        }

        Atau untuk load banyak file sekaligus (glob pattern):
        {
          "input": {
            "type": "file",
            "path": "resources/test_data/*.json",
            "repeat": 1
          }
        }

    Parameter:
        path (str, required):
            Path ke file JSON atau glob pattern (e.g. "data/*.json").
            Path relatif dihitung dari current working directory saat engine dijalankan.

        repeat (int, optional, default=1):
            Jumlah berapa kali seluruh dataset diulang.
            Berguna untuk simulasi beban (load test).
            Set ke 0 untuk loop tak terbatas (hati-hati).

        encoding (str, optional, default="utf-8"):
            Encoding file.

        inject_meta (dict, optional):
            Field tambahan yang akan disuntikkan ke setiap record.
            Berguna untuk mensimulasikan metadata Kafka seperti _topic, _kafka_timestamp_utc_str.
            Contoh:
                "inject_meta": {
                    "_topic": "test-topic",
                    "_kafka_timestamp_utc_str": "2026-05-06 00:00:00"
                }
    """

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        assert "path" in kwargs, "Parameter 'path' wajib disediakan untuk input type 'file'"

        self.path_pattern = kwargs["path"]
        self.repeat = kwargs.get("repeat", 1)
        self.encoding = kwargs.get("encoding", "utf-8")
        self.inject_meta = kwargs.get("inject_meta", {})

        # Resolve file list dari path / glob pattern
        self.file_paths = self._resolve_paths(self.path_pattern)
        if not self.file_paths:
            raise FileNotFoundError(
                f"[FileInputDriver] Tidak ada file ditemukan untuk path: '{self.path_pattern}'"
            )

        logger.info(
            f"[FileInputDriver] {len(self.file_paths)} file ditemukan: "
            + ", ".join(self.file_paths)
        )

    # ─────────────────────────────────────────────────────────────────────────
    # ITERATOR
    # ─────────────────────────────────────────────────────────────────────────

    def __iter__(self) -> Iterator[dict]:
        iteration = 0
        while True:
            for file_path in self.file_paths:
                records = self._read_file(file_path)
                for record in records:
                    # Suntikkan metadata tambahan (inject_meta)
                    if self.inject_meta:
                        record.update(self.inject_meta)
                    yield record

            iteration += 1
            total = f"tak terbatas" if self.repeat == 0 else str(self.repeat)
            logger.info(f"[FileInputDriver] Selesai iterasi {iteration}/{total}")

            # Berhenti jika repeat tercapai (repeat=0 → loop selamanya)
            if self.repeat != 0 and iteration >= self.repeat:
                logger.info("[FileInputDriver] Semua data sudah diproses. Driver selesai.")
                break

    # ─────────────────────────────────────────────────────────────────────────
    # READ
    # ─────────────────────────────────────────────────────────────────────────

    def _read_file(self, file_path: str) -> list[dict]:
        """
        Baca satu file dan kembalikan sebagai list of dicts.
        Mendukung tiga format: single object, array, dan JSONL.
        """
        logger.debug(f"[FileInputDriver] Membaca file: {file_path}")
        try:
            with open(file_path, encoding=self.encoding) as f:
                content = f.read().strip()

            if not content:
                logger.warning(f"[FileInputDriver] File kosong: {file_path}")
                return []

            # Coba parse sebagai JSON biasa dulu
            try:
                parsed = json.loads(content)
                if isinstance(parsed, list):
                    # Format: array of objects [ {...}, {...} ]
                    logger.debug(
                        f"[FileInputDriver] Format array ({len(parsed)} records): {file_path}"
                    )
                    return [r for r in parsed if isinstance(r, dict)]
                elif isinstance(parsed, dict):
                    # Format: single object { ... }
                    logger.debug(f"[FileInputDriver] Format single object: {file_path}")
                    return [parsed]
                else:
                    logger.warning(
                        f"[FileInputDriver] Format JSON tidak dikenal (bukan object/array): {file_path}"
                    )
                    return []

            except json.JSONDecodeError:
                # Fallback: coba sebagai JSONL (JSON Lines) — satu object per baris
                return self._read_jsonl(file_path, content)

        except FileNotFoundError:
            logger.error(f"[FileInputDriver] File tidak ditemukan: {file_path}")
            return []
        except Exception as e:
            logger.error(f"[FileInputDriver] Gagal membaca file '{file_path}': {e}")
            raise

    def _read_jsonl(self, file_path: str, content: str) -> list[dict]:
        """
        Baca file sebagai JSONL (JSON Lines) — setiap baris adalah satu JSON object.
        Baris kosong dan komentar (//...) diabaikan.
        """
        records = []
        for line_num, line in enumerate(content.splitlines(), start=1):
            line = line.strip()
            if not line or line.startswith("//") or line.startswith("#"):
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    records.append(obj)
                else:
                    logger.warning(
                        f"[FileInputDriver] Baris {line_num} bukan object JSON, skip: {file_path}"
                    )
            except json.JSONDecodeError as e:
                logger.warning(
                    f"[FileInputDriver] Gagal parse baris {line_num} di '{file_path}': {e}"
                )

        logger.debug(
            f"[FileInputDriver] Format JSONL ({len(records)} records): {file_path}"
        )
        return records

    # ─────────────────────────────────────────────────────────────────────────
    # HELPERS
    # ─────────────────────────────────────────────────────────────────────────

    @staticmethod
    def _resolve_paths(path_pattern: str) -> list[str]:
        """
        Resolve path tunggal atau glob pattern menjadi list of file paths.
        Hasil diurutkan alphabetically untuk konsistensi.
        """
        # Jika path langsung ada (file tunggal, tanpa glob)
        if os.path.isfile(path_pattern):
            return [path_pattern]

        # Coba glob pattern
        matched = sorted(glob.glob(path_pattern, recursive=True))
        return [p for p in matched if os.path.isfile(p)]

    def close(self):
        pass  # Tidak ada resource yang perlu ditutup

    def exception_handler(self, **kwargs):
        action = kwargs.get("action", "error")
        if action == "error":
            logger.error(
                f"[FileInputDriver] Exception terjadi saat memproses record: {kwargs.get('error')}"
            )
