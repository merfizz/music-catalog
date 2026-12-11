from datetime import datetime
from db.models import Genre, Album, Track
from repositories.interfaces import CatalogRepository


class CatalogService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    # Жанры
    def create_genre(self, name: str) -> Genre:
        clean_name = name.strip()
        if not clean_name:
            raise ValueError("Название жанра не может быть пустым")
        if self.repo.get_genre_by_name(clean_name):
            raise ValueError(f"Жанр '{clean_name}' уже существует")
        return self.repo.add_genre(clean_name)

    def get_all_genres(self) -> list[Genre]:
        return self.repo.get_all_genres()

    # Альбомы
    def _validate_album(self, title: str, artist: str, release_year: int) -> None:
        if not title.strip():
            raise ValueError("Название альбома не может быть пустым")
        if not artist.strip():
            raise ValueError("Имя исполнителя не может быть пустым")
        current_year = datetime.now().year
        if release_year < 1900 or release_year > current_year + 1:
            raise ValueError(f"Год выпуска должен быть от 1900 до {current_year + 1}")

    def create_album(self, title: str, artist: str, release_year: int) -> Album:
        self._validate_album(title, artist, release_year)
        return self.repo.add_album(title, artist, release_year)

    def get_all_albums(self) -> list[Album]:
        return self.repo.get_all_albums()

    def get_album(self, album_id: int) -> Album | None:
        return self.repo.get_album_by_id(album_id)

    def update_album(self, album_id: int, title: str, artist: str, release_year: int) -> Album:
        self._validate_album(title, artist, release_year)
        album = self.repo.update_album(album_id, title, artist, release_year)
        if not album:
            raise ValueError(f"Альбом с id={album_id} не найден")
        return album

    def delete_album(self, album_id: int) -> bool:
        return self.repo.delete_album(album_id)

    # Треки
    def create_track(
        self,
        title: str,
        duration_sec: int,
        album_id: int,
        genre_id: int,
        rating: int = 0,
    ) -> Track:
        if not title.strip():
            raise ValueError("Название трека не может быть пустым")
        if duration_sec <= 0:
            raise ValueError("Длительность трека должна быть больше 0")
        if rating < 0 or rating > 5:
            raise ValueError("Оценка должна быть от 0 до 5")
        if not self.repo.get_album_by_id(album_id):
            raise ValueError(f"Альбом с id={album_id} не найден")
        if not self.repo.get_genre_by_id(genre_id):
            raise ValueError(f"Жанр с id={genre_id} не найден")
        return self.repo.add_track(title, duration_sec, album_id, genre_id, rating)

    def get_all_tracks(self) -> list[Track]:
        return self.repo.get_all_tracks()

    def get_track(self, track_id: int) -> Track | None:
        return self.repo.get_track_by_id(track_id)

    def rate_track(self, track_id: int, rating: int) -> Track:
        if rating < 1 or rating > 5:
            raise ValueError("Оценка должна быть от 1 до 5")
        track = self.repo.update_track_rating(track_id, rating)
        if not track:
            raise ValueError(f"Трек с id={track_id} не найден")
        return track

    def change_track_genre(self, track_id: int, genre_id: int) -> Track:
        if not self.repo.get_genre_by_id(genre_id):
            raise ValueError(f"Жанр с id={genre_id} не найден")
        track = self.repo.update_track_genre(track_id, genre_id)
        if not track:
            raise ValueError(f"Трек с id={track_id} не найден")
        return track

    def delete_track(self, track_id: int) -> bool:
        return self.repo.delete_track(track_id)

    def search_tracks(self, query: str) -> list[Track]:
        if not query.strip():
            return []
        return self.repo.search_tracks(query)

    # Статистика
    def get_stats(self) -> dict:
        albums = self.repo.get_all_albums()
        tracks = self.repo.get_all_tracks()
        genres = self.repo.get_all_genres()
        playlists = self.repo.get_all_playlists()

        rated = [t.rating for t in tracks if t.rating and t.rating > 0]
        avg_rating = round(sum(rated) / len(rated), 2) if rated else 0.0

        return {
            "genres_count": len(genres),
            "albums_count": len(albums),
            "tracks_count": len(tracks),
            "playlists_count": len(playlists),
            "avg_rating": avg_rating,
            "total_duration_sec": sum(t.duration_sec for t in tracks),
        }