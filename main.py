from db.database import Database
from repositories.sql_repo import SQLCatalogRepository
from repositories.proxy_repo import CachedCatalogProxy
from services.catalog import CatalogService
from services.playlist import PlaylistService
from ui.menu import ConsoleUI


def main():
    db = Database()
    db.init_db()

    sql_repo = SQLCatalogRepository(db)
    repo = CachedCatalogProxy(sql_repo)

    catalog_service = CatalogService(repo)
    playlist_service = PlaylistService(repo)

    ui = ConsoleUI(catalog_service, playlist_service)
    ui.run()


if __name__ == "__main__":
    main()