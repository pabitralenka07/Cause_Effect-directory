"""SQLite repository and sample seed data using Python's standard library."""

import sqlite3
from datetime import date

from models import Person, PersonInput

SORT_CLAUSES = {
    "name": "name COLLATE NOCASE ASC, id ASC",
    "-name": "name COLLATE NOCASE DESC, id ASC",
    "-created_at": "created_at DESC, id DESC",
    "created_at": "created_at ASC, id ASC",
}

SAMPLE_PEOPLE: list[PersonInput] = [
    PersonInput("Ada Lovelace", "10 St. James's Square", "London", "Greater London", "United Kingdom", "+44 20 7946 0958", date(1815, 12, 10)),
    PersonInput("Alan Turing", "78 High Street", "Wilmslow", "Cheshire", "United Kingdom", "+44 1625 550192", date(1912, 6, 23)),
    PersonInput("Grace Hopper", "1425 Arlington Ridge Rd", "Arlington", "VA", "United States", "+1 (703) 555-0147", date(1906, 12, 9)),
    PersonInput("Margaret Hamilton", "75 Cambridge Parkway", "Cambridge", "MA", "United States", "+1 (617) 555-0183", date(1936, 8, 17)),
    PersonInput("Guido van Rossum", "3400 Hillview Ave", "Palo Alto", "CA", "United States", "+1 (650) 555-0194", date(1956, 1, 31)),
    PersonInput("Katherine Johnson", "210 Chesapeake Ave", "Newport News", "VA", "United States", "+1 (757) 555-0126", date(1918, 8, 26)),
    PersonInput("Linus Torvalds", "19200 NW Tanasbourne Dr", "Hillsboro", "OR", "United States", "+1 (503) 555-0175", date(1969, 12, 28)),
    PersonInput("Radia Perlman", "4001 E Stevens Way NE", "Seattle", "WA", "United States", "+1 (206) 555-0162", date(1951, 12, 18)),
    PersonInput("Tim Berners-Lee", "32 Vassar Street", "Cambridge", "MA", "United States", "+1 (617) 555-0133", date(1955, 6, 8)),
    PersonInput("Barbara Liskov", "500 Memorial Dr", "Cambridge", "MA", "United States", "+1 (617) 555-0155", date(1939, 11, 7)),
    PersonInput("Donald Knuth", "353 Jane Stanford Way", "Stanford", "CA", "United States", "+1 (650) 555-0118", date(1938, 1, 10)),
    PersonInput("Fei-Fei Li", "450 Serra Mall", "Stanford", "CA", "United States", "+1 (650) 555-0199", date(1976, 7, 3)),
]


class PersonRepository:
    """SQLite-backed repository for Person CRUD, search, sort, and pagination."""

    def __init__(self, db_path: str = "causeeffect.db") -> None:
        self.conn = sqlite3.connect(db_path)
        self.conn.row_factory = sqlite3.Row
        self._init_schema()

    def _init_schema(self) -> None:
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS people (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                street TEXT NOT NULL,
                city TEXT NOT NULL,
                state TEXT NOT NULL,
                country TEXT NOT NULL,
                telephone TEXT NOT NULL,
                birthday TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP),
                updated_at TEXT NOT NULL DEFAULT (CURRENT_TIMESTAMP)
            );
            CREATE INDEX IF NOT EXISTS ix_people_name ON people (name);
            """
        )
        self.conn.commit()

    def close(self) -> None:
        self.conn.close()

    @staticmethod
    def _row_to_person(row: sqlite3.Row) -> Person:
        return Person(
            id=row["id"],
            name=row["name"],
            street=row["street"],
            city=row["city"],
            state=row["state"],
            country=row["country"],
            telephone=row["telephone"],
            birthday=date.fromisoformat(row["birthday"]),
            created_at=row["created_at"],
            updated_at=row["updated_at"],
        )

    def seed_if_empty(self) -> int:
        """Populate sample people only when the table is empty."""
        count = self.conn.execute("SELECT COUNT(*) FROM people").fetchone()[0]
        if count > 0:
            return 0
        for person in SAMPLE_PEOPLE:
            self.create_person(person)
        return len(SAMPLE_PEOPLE)

    def list_people(
        self,
        *,
        q: str = "",
        sort: str = "name",
        limit: int = 8,
        offset: int = 0,
    ) -> tuple[list[Person], int]:
        """Return (items, total) matching optional name filter, sort, and pagination."""
        params: list[object] = []
        where_sql = ""
        if q.strip():
            where_sql = "WHERE name LIKE ? COLLATE NOCASE"
            params.append(f"%{q.strip()}%")

        total = self.conn.execute(
            f"SELECT COUNT(*) FROM people {where_sql}", params
        ).fetchone()[0]

        order_sql = SORT_CLAUSES.get(sort, SORT_CLAUSES["name"])
        rows = self.conn.execute(
            f"""
            SELECT id, name, street, city, state, country, telephone, birthday, created_at, updated_at
            FROM people
            {where_sql}
            ORDER BY {order_sql}
            LIMIT ? OFFSET ?
            """,
            [*params, limit, offset],
        ).fetchall()

        return [self._row_to_person(r) for r in rows], total

    def get_person(self, person_id: int) -> Person | None:
        row = self.conn.execute(
            """
            SELECT id, name, street, city, state, country, telephone, birthday, created_at, updated_at
            FROM people WHERE id = ?
            """,
            (person_id,),
        ).fetchone()
        return self._row_to_person(row) if row else None

    def create_person(self, data: PersonInput) -> Person:
        cur = self.conn.execute(
            """
            INSERT INTO people (name, street, city, state, country, telephone, birthday)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data.name,
                data.street,
                data.city,
                data.state,
                data.country,
                data.telephone,
                data.birthday.isoformat(),
            ),
        )
        self.conn.commit()
        created = self.get_person(cur.lastrowid)
        assert created is not None
        return created

    def update_person(self, person_id: int, data: PersonInput) -> Person | None:
        cur = self.conn.execute(
            """
            UPDATE people
            SET name = ?, street = ?, city = ?, state = ?, country = ?, telephone = ?, birthday = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data.name,
                data.street,
                data.city,
                data.state,
                data.country,
                data.telephone,
                data.birthday.isoformat(),
                person_id,
            ),
        )
        self.conn.commit()
        if cur.rowcount == 0:
            return None
        return self.get_person(person_id)

    def delete_person(self, person_id: int) -> bool:
        cur = self.conn.execute("DELETE FROM people WHERE id = ?", (person_id,))
        self.conn.commit()
        return cur.rowcount > 0
