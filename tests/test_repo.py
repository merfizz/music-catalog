import unittest
from unittest.mock import MagicMock
from db.database import Database
from repositories.sql_repo import SQLCatalogRepository
from repositories.proxy_repo import CachedCatalogProxy


class TestSQLCatalogRepository(unittest.TestCase):
    def setUp(self):
        self.db = Database("sqlite:///:memory:")
        self.db.init_db()
        self.repo = SQLCatalogRepository(self.db)

    def tearDown(self):
        self.db.engine.dispose()

    def test_genre_crud(self):
        g = self.repo.add_genre("Рок")
        self.assertIsNotNone(g.id)
        found = self.repo.get_genre_by_name("рок")
        self.assertIsNotNone(found)
        self.assertEqual(found.id, g.id)

    def test_album_update_and_cascade_delete(self):
        g = self.repo.add_genre("Rock")
        alb = self.repo.add_album("Old Title", "Artist", 2000)
        self.repo.add_track("Song 1", 200, alb.id, g.id, 5)

        updated = self.repo.update_album(alb.id, "New Title", "Artist", 2001)
        self.assertEqual(updated.title, "New Title")
        self.assertEqual(updated.release_year, 2001)

        deleted = self.repo.delete_album(alb.id)
        self.assertTrue(deleted)
        self.assertEqual(self.repo.get_all_tracks(), [])

    def test_track_search_and_updates(self):
        g1 = self.repo.add_genre("Рок")
        g2 = self.repo.add_genre("Поп")
        alb = self.repo.add_album("Кино", "Виктор Цой", 1988)
        t = self.repo.add_track("Группа крови", 285, alb.id, g1.id, 0)

        found = self.repo.search_tracks("группа")
        self.assertEqual(len(found), 1)
        self.assertEqual(found[0].id, t.id)

        rated = self.repo.update_track_rating(t.id, 5)
        self.assertEqual(rated.rating, 5)

        changed = self.repo.update_track_genre(t.id, g2.id)
        self.assertEqual(changed.genre.name, "Поп")

    def test_playlist_crud(self):
        g = self.repo.add_genre("Jazz")
        alb = self.repo.add_album("Kind of Blue", "Miles Davis", 1959)
        t1 = self.repo.add_track("So What", 562, alb.id, g.id, 5)
        t2 = self.repo.add_track("Blue in Green", 327, alb.id, g.id, 5)

        pl = self.repo.add_playlist("Evening Jazz", "Для отдыха", [t1.id, t2.id])
        self.assertEqual(len(pl.tracks), 2)

        loaded = self.repo.get_playlist_by_id(pl.id)
        self.assertEqual(loaded.name, "Evening Jazz")

        self.assertTrue(self.repo.delete_playlist(pl.id))
        self.assertIsNone(self.repo.get_playlist_by_id(pl.id))


class TestCachedCatalogProxy(unittest.TestCase):
    def test_caches_repeated_reads(self):
        mock_repo = MagicMock()
        mock_repo.get_all_tracks.return_value = ["track1", "track2"]
        proxy = CachedCatalogProxy(mock_repo)

        first = proxy.get_all_tracks()
        second = proxy.get_all_tracks()

        self.assertEqual(first, second)
        mock_repo.get_all_tracks.assert_called_once()

    def test_clears_cache_on_write(self):
        mock_repo = MagicMock()
        mock_repo.get_all_genres.side_effect = [["Rock"], ["Rock", "Pop"]]
        proxy = CachedCatalogProxy(mock_repo)

        self.assertEqual(proxy.get_all_genres(), ["Rock"])
        proxy.add_genre("Pop")
        self.assertEqual(proxy.get_all_genres(), ["Rock", "Pop"])
        self.assertEqual(mock_repo.get_all_genres.call_count, 2)


if __name__ == "__main__":
    unittest.main()