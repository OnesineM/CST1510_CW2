from country_data import (
    add_country,
    delete_country,
    get_all_countries,
    get_country,
    update_cases,
)


class CountryData:
    """Wraps the countries table so the rest of the app uses one object."""

    def __init__(self, conn):
        self.conn = conn

    def get(self, country):
        return get_country(self.conn, country)

    def all(self, continent=None):
        return get_all_countries(self.conn, continent)

    def continents(self):
        rows = self.conn.execute(
            "SELECT DISTINCT continent FROM countries ORDER BY continent"
        ).fetchall()
        return [row[0] for row in rows]

    def add(self, country, continent, cases, deaths=None, population=None):
        return add_country(self.conn, country, continent, cases, deaths, population)

    def update_cases(self, country, new_cases):
        return update_cases(self.conn, country, new_cases)

    def delete(self, country):
        return delete_country(self.conn, country)

    def count(self):
        return self.conn.execute("SELECT COUNT(*) FROM countries").fetchone()[0]
