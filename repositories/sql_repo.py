from sqlalchemy.orm import joinedload
from db.database import Database
from db.models import Genre, Album, Track, Playlist
from repositories.interfaces import CatalogRepository


class SQLCatalogRepository(CatalogRepository):
    def __init__(self, db: Database):
        self.db = db

    # Жанры
    def add_genre(self, name: str) -> Genre:
        with self.db.get_session() as session:
            genre = Genre(name=name.strip())
            session.add(genre)
            session.commit()
            return genre

    def get_all_genres(self) -> list[Genre]:
        with self.db.get_session() as session:
            return session.query(Genre).order_by(Genre.name).all()

    def get_genre_by_id(self, genre_id: int) -> Genre | None:
        with self.db.get_session() as session:
            return session.query(Genre).filter(Genre.id == genre_id).first()

    def get_genre_by_name(self, name: str) -> Genre | None:
        target = name.strip().lower()
        with self.db.get_session() as session:
            genres = session.query(Genre).all()
            for genre in genres:
                if genre.name.lower() == target:
                    return genre
            return None

    # Альбомы
    def add_album(self, title: str, artist: str, release_year: int) -> Album:
        with self.db.get_session() as session:
            album = Album(
                title=title.strip(),
                artist=artist.strip(),
                release_year=release_year,
            )
            session.add(album)
            session.commit()
            return album

    def get_all_albums(self) -> list[Album]:
        with self.db.get_session() as session:
            return (
                session.query(Album)
                .options(
                    joinedload(Album.tracks).joinedload(Track.genre),
                    joinedload(Album.tracks).joinedload(Track.album),
                )
                .order_by(Album.artist, Album.release_year)
                .all()
            )

    def get_album_by_id(self, album_id: int) -> Album | None:
        with self.db.get_session() as session:
            return (
                session.query(Album)
                .options(
                    joinedload(Album.tracks).joinedload(Track.genre),
                    joinedload(Album.tracks).joinedload(Track.album),
                )
                .filter(Album.id == album_id)
                .first()
            )

    def update_album(self, album_id: int, title: str, artist: str, release_year: int) -> Album | None:
        with self.db.get_session() as session:
            album = session.query(Album).filter(Album.id == album_id).first()
            if not album:
                return None
            album.title = title.strip()
            album.artist = artist.strip()
            album.release_year = release_year
            session.commit()
            return self.get_album_by_id(album_id)

    def delete_album(self, album_id: int) -> bool:
        with self.db.get_session() as session:
            album = session.query(Album).filter(Album.id == album_id).first()
            if not album:
                return False
            session.delete(album)
            session.commit()
            return True

    # Треки
    def add_track(self, title: str, duration_sec: int, album_id: int, genre_id: int, rating: int = 0) -> Track:
        with self.db.get_session() as session:
            track = Track(
                title=title.strip(),
                duration_sec=duration_sec,
                album_id=album_id,
                genre_id=genre_id,
                rating=rating,
            )
            session.add(track)
            session.commit()
            return self.get_track_by_id(track.id)

    def get_all_tracks(self) -> list[Track]:
        with self.db.get_session() as session:
            return (
                session.query(Track)
                .options(joinedload(Track.album), joinedload(Track.genre))
                .order_by(Track.id)
                .all()
            )

    def get_track_by_id(self, track_id: int) -> Track | None:
        with self.db.get_session() as session:
            return (
                session.query(Track)
                .options(joinedload(Track.album), joinedload(Track.genre))
                .filter(Track.id == track_id)
                .first()
            )

    def update_track_rating(self, track_id: int, rating: int) -> Track | None:
        with self.db.get_session() as session:
            track = session.query(Track).filter(Track.id == track_id).first()
            if not track:
                return None
            track.rating = rating
            session.commit()
            return self.get_track_by_id(track_id)

    def update_track_genre(self, track_id: int, genre_id: int) -> Track | None:
        with self.db.get_session() as session:
            track = session.query(Track).filter(Track.id == track_id).first()
            if not track:
                return None
            track.genre_id = genre_id
            session.commit()
            return self.get_track_by_id(track_id)

    def delete_track(self, track_id: int) -> bool:
        with self.db.get_session() as session:
            track = session.query(Track).filter(Track.id == track_id).first()
            if not track:
                return False
            session.delete(track)
            session.commit()
            return True

    def search_tracks(self, query: str) -> list[Track]:
        q = query.strip().lower()
        all_tracks = self.get_all_tracks()
        result = []
        for track in all_tracks:
            in_title = q in track.title.lower()
            in_artist = track.album and q in track.album.artist.lower()
            in_album = track.album and q in track.album.title.lower()
            in_genre = track.genre and q in track.genre.name.lower()
            if in_title or in_artist or in_album or in_genre:
                result.append(track)
        return result

    # Плейлисты
    def add_playlist(self, name: str, description: str, track_ids: list[int]) -> Playlist:
        with self.db.get_session() as session:
            playlist = Playlist(name=name.strip(), description=description.strip())
            if track_ids:
                tracks = session.query(Track).filter(Track.id.in_(track_ids)).all()
                by_id = {t.id: t for t in tracks}
                playlist.tracks = [by_id[tid] for tid in track_ids if tid in by_id]
            session.add(playlist)
            session.commit()
            return self.get_playlist_by_id(playlist.id)
        
    def get_all_playlists(self) -> list[Playlist]:
        with self.db.get_session() as session:
            return (
                session.query(Playlist)
                .options(
                    joinedload(Playlist.tracks).joinedload(Track.album),
                    joinedload(Playlist.tracks).joinedload(Track.genre),
                )
                .order_by(Playlist.created_at.desc())
                .all()
            )

    def get_playlist_by_id(self, playlist_id: int) -> Playlist | None:
        with self.db.get_session() as session:
            return (
                session.query(Playlist)
                .options(
                    joinedload(Playlist.tracks).joinedload(Track.album),
                    joinedload(Playlist.tracks).joinedload(Track.genre),
                )
                .filter(Playlist.id == playlist_id)
                .first()
            )

    def delete_playlist(self, playlist_id: int) -> bool:
        with self.db.get_session() as session:
            playlist = session.query(Playlist).filter(Playlist.id == playlist_id).first()
            if not playlist:
                return False
            session.delete(playlist)
            session.commit()
            return True