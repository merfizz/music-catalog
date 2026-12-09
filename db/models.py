from datetime import datetime
from sqlalchemy import Column, Integer, String, ForeignKey, Table, DateTime
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()

# Промежуточная таблица для связи многие-ко-многим между плейлистами и треками
playlist_tracks = Table(
    "playlist_tracks",
    Base.metadata,
    Column("playlist_id", Integer, ForeignKey("playlists.id", ondelete="CASCADE"), primary_key=True),
    Column("track_id", Integer, ForeignKey("tracks.id", ondelete="CASCADE"), primary_key=True),
)


class Genre(Base):
    __tablename__ = "genres"

    id = Column(Integer, primary_key=True)
    name = Column(String(100), unique=True, nullable=False)

    tracks = relationship("Track", back_populates="genre")

    def __repr__(self) -> str:
        return f"Genre(id={self.id}, name='{self.name}')"


class Album(Base):
    __tablename__ = "albums"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    artist = Column(String(200), nullable=False)
    release_year = Column(Integer, nullable=False)

    tracks = relationship("Track", back_populates="album", cascade="all, delete-orphan")

    def avg_rating(self) -> float:
        rated = [t.rating for t in self.tracks if t.rating is not None and t.rating > 0]
        if not rated:
            return 0.0
        return round(sum(rated) / len(rated), 2)

    def total_duration(self) -> int:
        return sum(t.duration_sec for t in self.tracks)

    def __repr__(self) -> str:
        return f"Album(id={self.id}, title='{self.title}', artist='{self.artist}')"


class Track(Base):
    __tablename__ = "tracks"

    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    duration_sec = Column(Integer, nullable=False)
    rating = Column(Integer, default=0)

    album_id = Column(Integer, ForeignKey("albums.id", ondelete="CASCADE"), nullable=False)
    genre_id = Column(Integer, ForeignKey("genres.id"), nullable=False)

    album = relationship("Album", back_populates="tracks")
    genre = relationship("Genre", back_populates="tracks")
    playlists = relationship("Playlist", secondary=playlist_tracks, back_populates="tracks")

    def format_duration(self) -> str:
        minutes = self.duration_sec // 60
        seconds = self.duration_sec % 60
        return f"{minutes}:{seconds:02d}"

    def __repr__(self) -> str:
        return f"Track(id={self.id}, title='{self.title}', rating={self.rating})"


class Playlist(Base):
    __tablename__ = "playlists"

    id = Column(Integer, primary_key=True)
    name = Column(String(200), nullable=False)
    description = Column(String(500), default="")
    created_at = Column(DateTime, default=datetime.now)

    tracks = relationship("Track", secondary=playlist_tracks, back_populates="playlists")

    def total_duration(self) -> int:
        return sum(t.duration_sec for t in self.tracks)

    def format_total_duration(self) -> str:
        total = self.total_duration()
        minutes = total // 60
        seconds = total % 60
        return f"{minutes} мин {seconds:02d} сек"

    def __repr__(self) -> str:
        return f"Playlist(id={self.id}, name='{self.name}', tracks={len(self.tracks)})"