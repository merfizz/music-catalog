from db.models import Playlist
from patterns.builder import PlaylistBuilder
from patterns.strategies import PlaylistStrategy
from repositories.interfaces import CatalogRepository


class PlaylistService:
    def __init__(self, repo: CatalogRepository):
        self.repo = repo

    def create_manual_playlist(
        self,
        name: str,
        description: str,
        track_ids: list[int],
    ) -> Playlist:
        tracks = []
        for track_id in track_ids:
            track = self.repo.get_track_by_id(track_id)
            if not track:
                raise ValueError(f"Трек с id={track_id} не найден")
            tracks.append(track)

        draft = (
            PlaylistBuilder()
            .set_name(name)
            .set_description(description)
            .add_tracks(tracks)
            .build()
        )
        return self.repo.add_playlist(draft.name, draft.description, draft.track_ids())

    def generate_playlist(
        self,
        name: str,
        description: str,
        strategy: PlaylistStrategy,
        sort_by_rating: bool = False,
        max_tracks: int | None = None,
        max_duration_sec: int | None = None,
    ) -> Playlist:
        all_tracks = self.repo.get_all_tracks()

        builder = (
            PlaylistBuilder()
            .set_name(name)
            .set_description(description)
            .apply_strategy(all_tracks, strategy)
        )
        if sort_by_rating:
            builder.sort_by_rating()
        if max_tracks is not None:
            builder.limit_count(max_tracks)
        if max_duration_sec is not None:
            builder.limit_duration(max_duration_sec)

        draft = builder.build()
        if not draft.tracks:
            raise ValueError("По заданным условиям треки не найдены")

        return self.repo.add_playlist(draft.name, draft.description, draft.track_ids())

    def get_all_playlists(self) -> list[Playlist]:
        return self.repo.get_all_playlists()

    def get_playlist(self, playlist_id: int) -> Playlist | None:
        return self.repo.get_playlist_by_id(playlist_id)

    def delete_playlist(self, playlist_id: int) -> bool:
        return self.repo.delete_playlist(playlist_id)