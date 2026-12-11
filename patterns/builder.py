from db.models import Track
from patterns.strategies import PlaylistStrategy

class PlaylistDraft:
    def __init__(self, name: str, description: str, tracks: list[Track]):
        self.name = name
        self.description = description
        self.tracks = tracks

    def track_ids(self) -> list[int]:
        return [t.id for t in self.tracks if t.id is not None]

    def total_duration(self) -> int:
        return sum(t.duration_sec for t in self.tracks)

class PlaylistBuilder:
    def __init__(self):
        self.reset()


    def reset(self):
        self._name = ""
        self._description = ""
        self._tracks: list[Track] = []
        return self

    def set_name(self, name: str):
        self._name = name.strip()
        return self

    def set_description(self, description: str):
        self._description = description.strip()
        return self

    def add_track(self, track: Track):
        exist_id = {t.id for t in self._tracks if t.id is not None}
        if track.id is None or track.id not in exist_id:
            self._tracks.append(track)
        return self

    def add_tracks(self, tracks: list[Track]):
        for track in tracks:
            self.add_track(track)
        return self

    def apply_strategy(self, tracks: list[Track], strategy: PlaylistStrategy):
        selected = strategy.select_tracks(tracks)
        self.add_tracks(selected)
        return self

    def sort_by_rating(self):
        self._tracks.sort(key=lambda t: t.rating or 0, reverse=True)
        return self

    def limit_count(self, max_tracks: int):
        if max_tracks <= 0:
            raise ValueError("Количество треков должно быть больше 0")
        self._tracks = self._tracks[:max_tracks]
        return self

    def limit_duration(self, max_duration_sec: int):
        if max_duration_sec <= 0:
            raise ValueError("Максимальная длительность должна быть больше 0")
        result = []
        total = 0
        for track in self._tracks:
            if total + track.duration_sec <= max_duration_sec:
                result.append(track)
                total += track.duration_sec
        self._tracks = result
        return self


    def build(self) -> PlaylistDraft:
        if not self._name:
            raise ValueError("У плейлиста должно быть название")
        draft = PlaylistDraft(self._name, self._description, list(self._tracks))
        self.reset()
        return draft