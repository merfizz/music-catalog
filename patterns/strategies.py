from abc import ABC, abstractmethod
from db.models import Track

class PlaylistStrategy(ABC):
    @abstractmethod
    def select_tracks(self, tracks: list[Track]) -> list[Track]:
        pass

class GenreStrategy(PlaylistStrategy):
    def __init__(self, genre_name: str):
        self.genre_name = genre_name.strip().lower()

    def select_tracks(self, tracks: list[Track]) -> list[Track]:
        result = []
        for track in tracks:
            if track.genre and track.genre.name.lower() == self.genre_name:
                result.append(track)
        return result

class MinRatingStrategy(PlaylistStrategy):
    def __init__(self, min_rating: int):
        if min_rating < 1 or min_rating > 5:
            raise ValueError("Минимальная оценка должна быть от 1 до 5")
        self.min_rating = min_rating

    def select_tracks(self, tracks: list[Track]) -> list[Track]:
        filtered = [t for t in tracks if t.rating is not None and t.rating >= self.min_rating]
        return sorted(filtered, key=lambda t: t.rating, reverse=True)


class ArtistStrategy(PlaylistStrategy):
    def __init__(self, artist: str):
        self.artist = artist.strip().lower()

    def select_tracks(self, tracks: list[Track]) -> list[Track]:
        result = []
        for track in tracks:
            if track.album and self.artist in track.album.artist.lower():
                result.append(track)
        return result

class YearRangeStrategy(PlaylistStrategy):
    def __init__(self, start_year: int, end_year: int):
        if start_year > end_year:
            raise ValueError("Начальный год не может быть больше конечного")
        self.start_year = start_year
        self.end_year = end_year

    def select_tracks(self, tracks: list[Track]) -> list[Track]:
        result = []
        for track in tracks:
            if track.album and self.start_year <= track.album.release_year <= self.end_year:
                result.append(track)
        return result