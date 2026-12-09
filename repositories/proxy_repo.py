from db.models import Genre, Album, Track, Playlist
from repositories.interfaces import CatalogRepository


class CachedCatalogProxy(CatalogRepository):
    def __init__(self, real_repo: CatalogRepository):
        self._real_repo = real_repo
        self._cache: dict = {}

    def _get_or_load(self, key: str, loader):
        if key not in self._cache:
            self._cache[key] = loader()
        return self._cache[key]

    def clear_cache(self) -> None:
        self._cache.clear()

    # Жанры
    def add_genre(self, name: str) -> Genre:
        result = self._real_repo.add_genre(name)
        self.clear_cache()
        return result

    def get_all_genres(self) -> list[Genre]:
        return self._get_or_load("all_genres", self._real_repo.get_all_genres)

    def get_genre_by_id(self, genre_id: int) -> Genre | None:
        return self._get_or_load(
            f"genre_id:{genre_id}",
            lambda: self._real_repo.get_genre_by_id(genre_id),
        )

    def get_genre_by_name(self, name: str) -> Genre | None:
        key = f"genre_name:{name.strip().lower()}"
        return self._get_or_load(key, lambda: self._real_repo.get_genre_by_name(name))

    # Альбомы
    def add_album(self, title: str, artist: str, release_year: int) -> Album:
        result = self._real_repo.add_album(title, artist, release_year)
        self.clear_cache()
        return result

    def get_all_albums(self) -> list[Album]:
        return self._get_or_load("all_albums", self._real_repo.get_all_albums)

    def get_album_by_id(self, album_id: int) -> Album | None:
        return self._get_or_load(
            f"album_id:{album_id}",
            lambda: self._real_repo.get_album_by_id(album_id),
        )

    def update_album(self, album_id: int, title: str, artist: str, release_year: int) -> Album | None:
        result = self._real_repo.update_album(album_id, title, artist, release_year)
        self.clear_cache()
        return result

    def delete_album(self, album_id: int) -> bool:
        result = self._real_repo.delete_album(album_id)
        self.clear_cache()
        return result

    # Треки
    def add_track(self, title: str, duration_sec: int, album_id: int, genre_id: int, rating: int = 0) -> Track:
        result = self._real_repo.add_track(title, duration_sec, album_id, genre_id, rating)
        self.clear_cache()
        return result

    def get_all_tracks(self) -> list[Track]:
        return self._get_or_load("all_tracks", self._real_repo.get_all_tracks)

    def get_track_by_id(self, track_id: int) -> Track | None:
        return self._get_or_load(
            f"track_id:{track_id}",
            lambda: self._real_repo.get_track_by_id(track_id),
        )

    def update_track_rating(self, track_id: int, rating: int) -> Track | None:
        result = self._real_repo.update_track_rating(track_id, rating)
        self.clear_cache()
        return result

    def update_track_genre(self, track_id: int, genre_id: int) -> Track | None:
        result = self._real_repo.update_track_genre(track_id, genre_id)
        self.clear_cache()
        return result

    def delete_track(self, track_id: int) -> bool:
        result = self._real_repo.delete_track(track_id)
        self.clear_cache()
        return result

    def search_tracks(self, query: str) -> list[Track]:
        key = f"search:{query.strip().lower()}"
        return self._get_or_load(key, lambda: self._real_repo.search_tracks(query))

    # Плейлисты
    def add_playlist(self, name: str, description: str, track_ids: list[int]) -> Playlist:
        result = self._real_repo.add_playlist(name, description, track_ids)
        self.clear_cache()
        return result

    def get_all_playlists(self) -> list[Playlist]:
        return self._get_or_load("all_playlists", self._real_repo.get_all_playlists)

    def get_playlist_by_id(self, playlist_id: int) -> Playlist | None:
        return self._get_or_load(
            f"playlist_id:{playlist_id}",
            lambda: self._real_repo.get_playlist_by_id(playlist_id),
        )

    def delete_playlist(self, playlist_id: int) -> bool:
        result = self._real_repo.delete_playlist(playlist_id)
        self.clear_cache()
        return result