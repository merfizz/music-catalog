from patterns.strategies import (
    GenreStrategy,
    MinRatingStrategy,
    ArtistStrategy,
    YearRangeStrategy,
)
from services.catalog import CatalogService
from services.playlist import PlaylistService


class ConsoleUI:
    def __init__(self, catalog: CatalogService, playlists: PlaylistService):
        self.catalog = catalog
        self.playlists = playlists

    def run(self):
        while True:
            print("\n=== Музыкальный каталог ===")
            print("1. Жанры")
            print("2. Альбомы")
            print("3. Треки")
            print("4. Плейлисты")
            print("5. Статистика")
            print("0. Выход")

            choice = input("Выберите раздел: ").strip()
            if choice == "1":
                self._genres_menu()
            elif choice == "2":
                self._albums_menu()
            elif choice == "3":
                self._tracks_menu()
            elif choice == "4":
                self._playlists_menu()
            elif choice == "5":
                self._show_stats()
            elif choice == "0":
                print("Выход из программы.")
                break
            else:
                print("Неверный пункт меню.")

    # Вспомогательные методы ввода и вывода
    def _read_int(self, prompt: str, allow_empty: bool = False) -> int | None:
        while True:
            raw = input(prompt).strip()
            if allow_empty and raw == "":
                return None
            try:
                return int(raw)
            except ValueError:
                print("Нужно ввести целое число.")

    def _format_sec(self, seconds: int) -> str:
        minutes = seconds // 60
        sec = seconds % 60
        return f"{minutes} мин {sec:02d} сек"

    def _print_tracks(self, tracks) -> bool:
        if not tracks:
            print("Треков нет.")
            return False
        for t in tracks:
            artist = t.album.artist if t.album else "-"
            album = t.album.title if t.album else "-"
            genre = t.genre.name if t.genre else "-"
            rating = f"{t.rating}/5" if t.rating else "без оценки"
            print(
                f"[{t.id}] {artist} - {t.title} "
                f"({album}, {genre}, {t.format_duration()}, {rating})"
            )
        return True

    # Жанры
    def _genres_menu(self):
        while True:
            print("\n-- Жанры --")
            print("1. Показать все жанры")
            print("2. Добавить жанр")
            print("0. Назад")

            choice = input("Выбор: ").strip()
            if choice == "1":
                self._show_genres()
            elif choice == "2":
                self._add_genre()
            elif choice == "0":
                break
            else:
                print("Неверный пункт.")

    def _show_genres(self) -> bool:
        genres = self.catalog.get_all_genres()
        if not genres:
            print("Жанров пока нет.")
            return False
        for g in genres:
            print(f"[{g.id}] {g.name}")
        return True

    def _add_genre(self):
        name = input("Название жанра: ")
        try:
            genre = self.catalog.create_genre(name)
            print(f"Добавлен жанр: [{genre.id}] {genre.name}")
        except ValueError as e:
            print(f"Ошибка: {e}")

    # Альбомы
    def _albums_menu(self):
        while True:
            print("\n-- Альбомы --")
            print("1. Показать все альбомы")
            print("2. Подробнее об альбоме")
            print("3. Добавить альбом")
            print("4. Редактировать альбом")
            print("5. Удалить альбом")
            print("0. Назад")

            choice = input("Выбор: ").strip()
            if choice == "1":
                self._show_albums()
            elif choice == "2":
                self._show_album_details()
            elif choice == "3":
                self._add_album()
            elif choice == "4":
                self._edit_album()
            elif choice == "5":
                self._delete_album()
            elif choice == "0":
                break
            else:
                print("Неверный пункт.")

    def _show_albums(self) -> bool:
        albums = self.catalog.get_all_albums()
        if not albums:
            print("Альбомов пока нет.")
            return False
        for a in albums:
            print(
                f"[{a.id}] {a.artist} - {a.title} ({a.release_year}) | "
                f"треков: {len(a.tracks)}, ср. оценка: {a.avg_rating()}"
            )
        return True

    def _show_album_details(self):
        if not self._show_albums():
            return
        album_id = self._read_int("ID альбома: ")
        album = self.catalog.get_album(album_id)
        if not album:
            print("Альбом не найден.")
            return
        print(f"\n{album.artist} - {album.title} ({album.release_year})")
        print(
            f"Длительность: {self._format_sec(album.total_duration())}, "
            f"ср. оценка: {album.avg_rating()}"
        )
        self._print_tracks(album.tracks)

    def _add_album(self):
        title = input("Название альбома: ")
        artist = input("Исполнитель: ")
        year = self._read_int("Год выпуска: ")
        try:
            album = self.catalog.create_album(title, artist, year)
            print(f"Добавлен альбом: [{album.id}] {album.artist} - {album.title}")
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _edit_album(self):
        if not self._show_albums():
            return
        album_id = self._read_int("ID альбома для редактирования: ")
        album = self.catalog.get_album(album_id)
        if not album:
            print("Альбом не найден.")
            return
        print("Оставьте поле пустым, чтобы не менять значение.")
        title = input(f"Название [{album.title}]: ").strip() or album.title
        artist = input(f"Исполнитель [{album.artist}]: ").strip() or album.artist
        year = self._read_int(f"Год [{album.release_year}]: ", allow_empty=True)
        if year is None:
            year = album.release_year
        try:
            updated = self.catalog.update_album(album_id, title, artist, year)
            print(f"Обновлено: [{updated.id}] {updated.artist} - {updated.title} ({updated.release_year})")
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _delete_album(self):
        if not self._show_albums():
            return
        album_id = self._read_int("ID альбома для удаления (удалятся и его треки): ")
        if self.catalog.delete_album(album_id):
            print("Альбом удалён.")
        else:
            print("Альбом не найден.")

    # Треки
    def _tracks_menu(self):
        while True:
            print("\n-- Треки --")
            print("1. Показать все треки")
            print("2. Добавить трек")
            print("3. Оценить трек")
            print("4. Сменить жанр трека")
            print("5. Поиск треков")
            print("6. Удалить трек")
            print("0. Назад")

            choice = input("Выбор: ").strip()
            if choice == "1":
                self._print_tracks(self.catalog.get_all_tracks())
            elif choice == "2":
                self._add_track()
            elif choice == "3":
                self._rate_track()
            elif choice == "4":
                self._change_track_genre()
            elif choice == "5":
                self._search_tracks()
            elif choice == "6":
                self._delete_track()
            elif choice == "0":
                break
            else:
                print("Неверный пункт.")

    def _add_track(self):
        if not self.catalog.get_all_albums():
            print("Сначала добавьте хотя бы один альбом.")
            return
        if not self.catalog.get_all_genres():
            print("Сначала добавьте хотя бы один жанр.")
            return

        print("Доступные альбомы:")
        self._show_albums()
        album_id = self._read_int("ID альбома: ")

        print("Доступные жанры:")
        self._show_genres()
        genre_id = self._read_int("ID жанра: ")

        title = input("Название трека: ")
        duration = self._read_int("Длительность (в секундах): ")
        rating = self._read_int("Оценка 1-5 (Enter чтобы пропустить): ", allow_empty=True)
        if rating is None:
            rating = 0

        try:
            track = self.catalog.create_track(title, duration, album_id, genre_id, rating)
            print(f"Добавлен трек: [{track.id}] {track.title}")
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _rate_track(self):
        if not self._print_tracks(self.catalog.get_all_tracks()):
            return
        track_id = self._read_int("ID трека: ")
        rating = self._read_int("Оценка (1-5): ")
        try:
            track = self.catalog.rate_track(track_id, rating)
            print(f"Оценка обновлена: {track.title} -> {track.rating}/5")
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _change_track_genre(self):
        if not self._print_tracks(self.catalog.get_all_tracks()):
            return
        if not self.catalog.get_all_genres():
            print("Жанров пока нет.")
            return
        track_id = self._read_int("ID трека: ")
        self._show_genres()
        genre_id = self._read_int("Новый ID жанра: ")
        try:
            track = self.catalog.change_track_genre(track_id, genre_id)
            print(f"Жанр обновлён: {track.title} -> {track.genre.name}")
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _search_tracks(self):
        query = input("Поиск (название, исполнитель, альбом или жанр): ")
        found = self.catalog.search_tracks(query)
        self._print_tracks(found)

    def _delete_track(self):
        if not self._print_tracks(self.catalog.get_all_tracks()):
            return
        track_id = self._read_int("ID трека для удаления: ")
        if self.catalog.delete_track(track_id):
            print("Трек удалён.")
        else:
            print("Трек не найден.")

    # Плейлисты
    def _playlists_menu(self):
        while True:
            print("\n-- Плейлисты --")
            print("1. Показать все плейлисты")
            print("2. Открыть плейлист")
            print("3. Создать плейлист вручную")
            print("4. Сгенерировать плейлист по стратегии")
            print("5. Удалить плейлист")
            print("0. Назад")

            choice = input("Выбор: ").strip()
            if choice == "1":
                self._show_playlists()
            elif choice == "2":
                self._show_playlist_details()
            elif choice == "3":
                self._create_manual_playlist()
            elif choice == "4":
                self._generate_playlist()
            elif choice == "5":
                self._delete_playlist()
            elif choice == "0":
                break
            else:
                print("Неверный пункт.")

    def _show_playlists(self) -> bool:
        items = self.playlists.get_all_playlists()
        if not items:
            print("Плейлистов пока нет.")
            return False
        for pl in items:
            desc = f" — {pl.description}" if pl.description else ""
            print(
                f"[{pl.id}] {pl.name}{desc} "
                f"(треков: {len(pl.tracks)}, {pl.format_total_duration()})"
            )
        return True

    def _show_playlist_details(self):
        if not self._show_playlists():
            return
        pl_id = self._read_int("ID плейлиста: ")
        pl = self.playlists.get_playlist(pl_id)
        if not pl:
            print("Плейлист не найден.")
            return
        print(f"\nПлейлист: {pl.name}")
        if pl.description:
            print(f"Описание: {pl.description}")
        print(f"Длительность: {pl.format_total_duration()}")
        self._print_tracks(pl.tracks)

    def _create_manual_playlist(self):
        tracks = self.catalog.get_all_tracks()
        if not tracks:
            print("В каталоге пока нет треков.")
            return

        name = input("Название плейлиста: ")
        desc = input("Описание (можно оставить пустым): ")
        self._print_tracks(tracks)
        raw_ids = input("Введите ID треков через запятую (например 1, 2, 5): ").strip()

        track_ids = []
        if raw_ids:
            try:
                track_ids = [int(x.strip()) for x in raw_ids.split(",") if x.strip()]
            except ValueError:
                print("Ошибка: ID треков должны быть числами.")
                return

        try:
            pl = self.playlists.create_manual_playlist(name, desc, track_ids)
            print(f"Плейлист '{pl.name}' создан (треков: {len(pl.tracks)}).")
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _generate_playlist(self):
        if not self.catalog.get_all_tracks():
            print("В каталоге пока нет треков.")
            return

        name = input("Название плейлиста: ")
        desc = input("Описание (можно оставить пустым): ")

        print("Выберите стратегию отбора:")
        print("1. По жанру")
        print("2. По минимальной оценке")
        print("3. По исполнителю")
        print("4. По диапазону лет")
        strat_choice = input("Стратегия: ").strip()

        try:
            if strat_choice == "1":
                if not self._show_genres():
                    return
                genre_name = input("Название жанра: ")
                strategy = GenreStrategy(genre_name)
            elif strat_choice == "2":
                min_rating = self._read_int("Минимальная оценка (1-5): ")
                strategy = MinRatingStrategy(min_rating)
            elif strat_choice == "3":
                artist = input("Исполнитель (или часть имени): ")
                strategy = ArtistStrategy(artist)
            elif strat_choice == "4":
                start_year = self._read_int("Начальный год: ")
                end_year = self._read_int("Конечный год: ")
                strategy = YearRangeStrategy(start_year, end_year)
            else:
                print("Неверная стратегия.")
                return

            sort_ans = input("Сортировать по оценке? (y/n): ").strip().lower()
            sort_by_rating = sort_ans in ("y", "д", "да")
            max_tracks = self._read_int("Макс. количество треков (Enter — без лимита): ", allow_empty=True)
            max_minutes = self._read_int("Макс. длительность в минутах (Enter — без лимита): ", allow_empty=True)
            max_duration_sec = max_minutes * 60 if max_minutes is not None else None

            pl = self.playlists.generate_playlist(
                name=name,
                description=desc,
                strategy=strategy,
                sort_by_rating=sort_by_rating,
                max_tracks=max_tracks,
                max_duration_sec=max_duration_sec,
            )
            print(f"Собран плейлист '{pl.name}' (треков: {len(pl.tracks)}, {pl.format_total_duration()}):")
            self._print_tracks(pl.tracks)
        except ValueError as e:
            print(f"Ошибка: {e}")

    def _delete_playlist(self):
        if not self._show_playlists():
            return
        pl_id = self._read_int("ID плейлиста для удаления: ")
        if self.playlists.delete_playlist(pl_id):
            print("Плейлист удалён.")
        else:
            print("Плейлист не найден.")

    # Статистика
    def _show_stats(self):
        stats = self.catalog.get_stats()
        print("\n-- Статистика каталога --")
        print(f"Жанров: {stats['genres_count']}")
        print(f"Альбомов: {stats['albums_count']}")
        print(f"Треков: {stats['tracks_count']}")
        print(f"Плейлистов: {stats['playlists_count']}")
        print(f"Средняя оценка треков: {stats['avg_rating']}")
        print(f"Общая длительность: {self._format_sec(stats['total_duration_sec'])}")