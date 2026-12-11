import unittest
from unittest.mock import MagicMock
from db.models import Genre, Album, Track
from patterns.strategies import GenreStrategy
from services.catalog import CatalogService
from services.playlist import PlaylistService


class TestCatalogService(unittest.TestCase):
    def setUp(self):
        self.repo = MagicMock()
        self.service = CatalogService(self.repo)

    def test_create_genre_success(self):
        self.repo.get_genre_by_name.return_value = None
        self.repo.add_genre.return_value = Genre(id=1, name="Rock")

        genre = self.service.create_genre("  Rock  ")
        self.assertEqual(genre.name, "Rock")
        self.repo.add_genre.assert_called_once_with("Rock")

    def test_create_genre_duplicate_raises(self):
        self.repo.get_genre_by_name.return_value = Genre(id=1, name="Rock")
        with self.assertRaises(ValueError):
            self.service.create_genre("Rock")

    def test_create_album_invalid_year(self):
        with self.assertRaises(ValueError):
            self.service.create_album("Title", "Artist", 1800)

    def test_create_track_missing_album_raises(self):
        self.repo.get_album_by_id.return_value = None
        with self.assertRaises(ValueError):
            self.service.create_track("Song", 200, 99, 1)

    def test_rate_track_validation(self):
        with self.assertRaises(ValueError):
            self.service.rate_track(1, 0)
        with self.assertRaises(ValueError):
            self.service.rate_track(1, 6)

    def test_get_stats(self):
        self.repo.get_all_genres.return_value = [Genre(id=1, name="Rock")]
        self.repo.get_all_albums.return_value = [Album(id=1, title="A", artist="B", release_year=2000)]
        self.repo.get_all_playlists.return_value = []
        self.repo.get_all_tracks.return_value = [
            Track(id=1, title="T1", duration_sec=200, rating=5),
            Track(id=2, title="T2", duration_sec=100, rating=3),
            Track(id=3, title="T3", duration_sec=150, rating=0),
        ]

        stats = self.service.get_stats()
        self.assertEqual(stats["tracks_count"], 3)
        self.assertEqual(stats["avg_rating"], 4.0)
        self.assertEqual(stats["total_duration_sec"], 450)


class TestPlaylistService(unittest.TestCase):
    def setUp(self):
        self.repo = MagicMock()
        self.service = PlaylistService(self.repo)

    def test_create_manual_playlist_missing_track(self):
        self.repo.get_track_by_id.return_value = None
        with self.assertRaises(ValueError):
            self.service.create_manual_playlist("My List", "", [42])

    def test_generate_playlist_with_strategy(self):
        rock = Genre(id=1, name="Rock")
        pop = Genre(id=2, name="Pop")
        self.repo.get_all_tracks.return_value = [
            Track(id=1, title="T1", duration_sec=200, rating=4, genre=rock),
            Track(id=2, title="T2", duration_sec=180, rating=5, genre=rock),
            Track(id=3, title="T3", duration_sec=210, rating=5, genre=pop),
        ]

        self.service.generate_playlist(
            name="Best Rock",
            description="",
            strategy=GenreStrategy("rock"),
            sort_by_rating=True,
            max_tracks=1,
        )
        self.repo.add_playlist.assert_called_once_with("Best Rock", "", [2])

    def test_generate_playlist_no_matches_raises(self):
        self.repo.get_all_tracks.return_value = []
        with self.assertRaises(ValueError):
            self.service.generate_playlist("Empty", "", GenreStrategy("jazz"))


if __name__ == "__main__":
    unittest.main()