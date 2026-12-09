from abc import ABC, abstractmethod
from db.models import Genre, Album, Track, Playlist


class CatalogRepository(ABC):
    # Жанры
    @abstractmethod
    def add_genre(self, name: str) -> Genre:
        pass

    @abstractmethod
    def get_all_genres(self) -> list[Genre]:
        pass

    @abstractmethod
    def get_genre_by_id(self, genre_id: int) -> Genre | None:
        pass

    @abstractmethod
    def get_genre_by_name(self, name: str) -> Genre | None:
        pass

    # Альбомы
    @abstractmethod
    def add_album(self, title: str, artist: str, release_year: int) -> Album:
        pass

    @abstractmethod
    def get_all_albums(self) -> list[Album]:
        pass

    @abstractmethod
    def get_album_by_id(self, album_id: int) -> Album | None:
        pass

    @abstractmethod
    def update_album(self, album_id: int, title: str, artist: str, release_year: int) -> Album | None:
        pass

    @abstractmethod
    def delete_album(self, album_id: int) -> bool:
        pass

    # Треки
    @abstractmethod
    def add_track(self, title: str, duration_sec: int, album_id: int, genre_id: int, rating: int = 0) -> Track:
        pass

    @abstractmethod
    def get_all_tracks(self) -> list[Track]:
        pass

    @abstractmethod
    def get_track_by_id(self, track_id: int) -> Track | None:
        pass

    @abstractmethod
    def update_track_rating(self, track_id: int, rating: int) -> Track | None:
        pass

    @abstractmethod
    def update_track_genre(self, track_id: int, genre_id: int) -> Track | None:
        pass

    @abstractmethod
    def delete_track(self, track_id: int) -> bool:
        pass

    @abstractmethod
    def search_tracks(self, query: str) -> list[Track]:
        pass

    # Плейлисты
    @abstractmethod
    def add_playlist(self, name: str, description: str, track_ids: list[int]) -> Playlist:
        pass

    @abstractmethod
    def get_all_playlists(self) -> list[Playlist]:
        pass

    @abstractmethod
    def get_playlist_by_id(self, playlist_id: int) -> Playlist | None:
        pass

    @abstractmethod
    def delete_playlist(self, playlist_id: int) -> bool:
        pass