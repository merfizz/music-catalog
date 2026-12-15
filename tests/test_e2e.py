import io
import os
import tempfile
import unittest
from unittest.mock import patch

from db.database import Database
from main import main


class TestCatalogE2E(unittest.TestCase):
    def setUp(self):
        self.tmp_dir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp_dir.name, "e2e_catalog.db")
        self.db_url = f"sqlite:///{self.db_path}"

    def tearDown(self):
        self.tmp_dir.cleanup()

    def _run_app(self, user_inputs: list[str]) -> str:
        test_db = Database(self.db_url)
        output = io.StringIO()
        try:
            with patch("main.Database", return_value=test_db):
                with patch("builtins.input", side_effect=user_inputs):
                    with patch("sys.stdout", output):
                        main()
            return output.getvalue()
        finally:
            test_db.engine.dispose()

    def test_full_cli_scenario_and_restart(self):
        first_run = [
            "1", "2", "Rock", "0",
            "2", "3", "A Night at the Opera", "Queen", "1975", "0",
            "3",
            "2", "1", "1", "Love of My Life", "219", "4",
            "2", "1", "1", "Bohemian Rhapsody", "354", "5",
            "0",
            "4", "4", "Best Rock", "Любимый рок", "1", "Rock", "y", "", "", "0",
            "5",
            "0",
        ]

        out_first = self._run_app(first_run)

        self.assertIn("Добавлен жанр: [1] Rock", out_first)
        self.assertIn("Добавлен альбом: [1] Queen - A Night at the Opera", out_first)
        self.assertIn("Добавлен трек: [1] Love of My Life", out_first)
        self.assertIn("Добавлен трек: [2] Bohemian Rhapsody", out_first)
        self.assertIn("Собран плейлист 'Best Rock'", out_first)
        self.assertIn("Жанров: 1", out_first)
        self.assertIn("Треков: 2", out_first)
        self.assertIn("Плейлистов: 1", out_first)
        self.assertIn("Выход из программы.", out_first)

        playlist_part = out_first.split("Собран плейлист 'Best Rock'")[1]
        self.assertLess(
            playlist_part.index("Bohemian Rhapsody"),
            playlist_part.index("Love of My Life"),
        )

        second_run = [
            "4", "2", "1", "0",
            "3", "5", "Bohemian", "0",
            "0",
        ]

        out_second = self._run_app(second_run)

        self.assertIn("Плейлист: Best Rock", out_second)
        self.assertIn("Описание: Любимый рок", out_second)
        self.assertIn("Bohemian Rhapsody", out_second)
        self.assertIn("Love of My Life", out_second)

    def test_invalid_menu_input(self):
        inputs = [
            "99",
            "3", "2",
            "0",
            "0",
        ]

        output = self._run_app(inputs)

        self.assertIn("Неверный пункт меню.", output)
        self.assertIn("Сначала добавьте хотя бы один альбом.", output)
        self.assertIn("Выход из программы.", output)