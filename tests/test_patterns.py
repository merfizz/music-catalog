import unittest
from db.models import Genre, Album, Track
from patterns.strategies import (
    GenreStrategy,
    MinRatingStrategy,
    ArtistStrategy,
    YearRangeStrategy,
)
from patterns.builder import PlaylistBuilder


class TestStrategies(unittest.TestCase):
    def setUp(self):
        rock = Genre(id=1, name="Rock")
        pop = Genre(id=2, name="Pop")
        alb1 = Album(id=1, title="OK Computer", artist="Radiohead", release_year=1997)
        alb2 = Album(id=2, title="Future Nostalgia", artist="Dua Lipa", release_year=2020)

        self.tracks = [
            Track(id=1, title="Karma Police", duration_sec=261, rating=5, album=alb1, genre=rock),
            Track(id=2, title="No Surprises", duration_sec=229, rating=4, album=alb1, genre=rock),
            Track(id=3, title="Levitating", duration_sec=203, rating=3, album=alb2, genre=pop),
        ]

    def test_genre_strategy(self):
        result = GenreStrategy("rock").select_tracks(self.tracks)
        self.assertEqual([t.id for t in result], [1, 2])

    def test_min_rating_strategy(self):
        result = MinRatingStrategy(4).select_tracks(self.tracks)
        self.assertEqual([t.id for t in result], [1, 2])

    def test_min_rating_invalid(self):
        with self.assertRaises(ValueError):
            MinRatingStrategy(6)

    def test_artist_strategy(self):
        result = ArtistStrategy("lipa").select_tracks(self.tracks)
        self.assertEqual([t.id for t in result], [3])

    def test_year_range_strategy(self):
        result = YearRangeStrategy(1990, 2000).select_tracks(self.tracks)
        self.assertEqual([t.id for t in result], [1, 2])

    def test_year_range_invalid(self):
        with self.assertRaises(ValueError):
            YearRangeStrategy(2025, 2010)


class TestPlaylistBuilder(unittest.TestCase):
    def setUp(self):
        rock = Genre(id=1, name="Rock")
        alb = Album(id=1, title="Test", artist="Band", release_year=2005)
        self.tracks = [
            Track(id=1, title="T1", duration_sec=200, rating=3, album=alb, genre=rock),
            Track(id=2, title="T2", duration_sec=180, rating=5, album=alb, genre=rock),
            Track(id=3, title="T3", duration_sec=250, rating=4, album=alb, genre=rock),
        ]

    def test_build_with_strategy_sort_and_limit(self):
        draft = (
            PlaylistBuilder()
            .set_name("Top Rock")
            .set_description("Лучшее")
            .apply_strategy(self.tracks, GenreStrategy("rock"))
            .sort_by_rating()
            .limit_count(2)
            .build()
        )
        self.assertEqual(draft.name, "Top Rock")
        self.assertEqual(draft.track_ids(), [2, 3])

    def test_no_duplicate_tracks(self):
        draft = (
            PlaylistBuilder()
            .set_name("No Dupes")
            .add_track(self.tracks[0])
            .add_track(self.tracks[0])
            .build()
        )
        self.assertEqual(len(draft.tracks), 1)

    def test_limit_duration(self):
        draft = (
            PlaylistBuilder()
            .set_name("Short")
            .add_tracks(self.tracks)
            .limit_duration(400)
            .build()
        )
        self.assertEqual(draft.track_ids(), [1, 2])
        self.assertEqual(draft.total_duration(), 380)

    def test_build_without_name_raises(self):
        with self.assertRaises(ValueError):
            PlaylistBuilder().add_tracks(self.tracks).build()

    def test_reset_after_build(self):
        builder = PlaylistBuilder()
        first = builder.set_name("First").add_track(self.tracks[0]).build()
        second = builder.set_name("Second").build()
        self.assertEqual(len(first.tracks), 1)
        self.assertEqual(len(second.tracks), 0)


if __name__ == "__main__":
    unittest.main()