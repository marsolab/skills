import importlib.util
import json
import sqlite3

from examples import Fixture, blocks, function

fts = blocks("fts5-and-vector-search")


class Examples(Fixture):
    def test_indexes_and_windows(self):
        feed, email, reach, window = blocks("indexes-and-queries")
        self.db.executescript("""
            CREATE TABLE posts(id INTEGER PRIMARY KEY,author_id,created_at,title,deleted_at);
            INSERT INTO posts VALUES(1,1,2,'a',NULL),(2,1,2,'b',NULL);
            CREATE TABLE users(id INTEGER PRIMARY KEY,email,deleted_at);
            INSERT INTO users VALUES(1,'test',NULL);
            CREATE TABLE edges(parent,child);
            INSERT INTO edges VALUES(1,2),(2,1);
        """)
        ddl, plan, _ = feed.split(";")
        self.db.execute(ddl)
        self.assertTrue(self.db.execute(plan, (1, 0)).fetchall())
        ddl, query, _ = email.split(";")
        self.db.execute(ddl)
        self.assertEqual(self.db.execute(query, ("TEST",)).fetchall(), [(1,)])
        self.assertEqual(self.db.execute(reach, {"root": 1}).fetchall(), [(1,), (2,)])
        self.assertEqual(self.db.execute(window).fetchall(), [(2,), (1,)])

    def test_pagination(self):
        pages, index, previous = blocks("pagination")
        first, next_page, _ = pages.split(";")
        self.db.execute("CREATE TABLE posts(id INTEGER PRIMARY KEY,created_at,title)")
        self.db.executemany(
            "INSERT INTO posts VALUES(?,42,'x')", [(i,) for i in range(40)]
        )
        self.db.execute(index)
        a = self.db.execute(first).fetchall()
        encode = function("pagination", "encode_cursor")
        decode = function("pagination", "decode_cursor")
        cursor = decode(encode(a[-1][1], a[-1][0]))
        b = self.db.execute(
            next_page, {"cursor_at": cursor[0], "cursor_id": cursor[1]}
        ).fetchall()
        self.assertEqual([r[0] for r in a + b], list(reversed(range(40))))
        self.assertEqual(
            self.db.execute(
                previous, {"cursor_at": 42, "cursor_id": b[0][0]}
            ).fetchall()[::-1],
            a,
        )

    def test_json(self):
        self.db.executescript(blocks("schema-design")[0])
        self.db.execute("INSERT INTO events(payload) VALUES(?)", ('{"kind":"create"}',))
        self.assertEqual(
            self.db.execute("SELECT kind FROM events").fetchone(), ("create",)
        )
        with self.assertRaises(sqlite3.Error):
            self.db.execute("INSERT INTO events(payload) VALUES('invalid')")

    def test_build(self):
        print("SQLite", sqlite3.sqlite_version)
        self.db.executescript(blocks("compatibility")[0])

    def test_spatial(self):
        ddl, query, _ = blocks("extensions")[0].split(";")
        self.db.execute(ddl)
        self.db.execute("INSERT INTO bounds VALUES(1,0,1,0,1)")
        self.assertEqual(
            self.db.execute(
                query, {"east": 2, "west": 0, "north": 2, "south": 0}
            ).fetchall(),
            [(1,)],
        )

    def prepare_search(self):
        self.db.executescript(fts[0])
        self.db.execute("INSERT INTO posts(author_id,title,body) VALUES(1,'fox','old')")
        self.db.executescript(fts[1])
        self.db.execute(fts[2])

    def test_search(self):
        self.prepare_search()

        def find(word):
            return [r[0] for r in self.db.execute(fts[5], {"query": word})]

        self.assertEqual(find("fox"), [1])
        self.db.execute("UPDATE posts SET title='owl'")
        self.assertEqual(find("fox"), [])
        self.assertEqual(find("owl"), [1])
        self.db.execute("DELETE FROM posts")
        self.assertEqual(find("owl"), [])
        self.db.execute("INSERT INTO posts(author_id,title,body) VALUES(1,'fox','new')")
        self.assertEqual(find("fox"), [1])
        self.db.execute(fts[3])
        self.db.executescript(fts[4])

    def test_hybrid(self):
        if not importlib.util.find_spec("sqlite_vec"):
            self.skipTest("optional sqlite-vec unavailable")
        import sqlite_vec

        self.db.enable_load_extension(True)
        try:
            sqlite_vec.load(self.db)
        finally:
            self.db.enable_load_extension(False)
        self.prepare_search()
        self.db.execute(fts[6])
        insert, query, _ = fts[7].split(";")
        vector = json.dumps([0.5] * 384)
        self.db.execute(insert, (1, vector))
        self.assertEqual(
            self.db.execute(query, {"query_embedding": vector}).fetchone(), (1, 0.0)
        )
        result = self.db.execute(
            fts[9], {"query": "fox", "query_embedding": vector}
        ).fetchone()
        self.assertEqual(result[0], 1)
        self.assertAlmostEqual(result[2], 2 / 61)
        self.db.execute("DROP TABLE vec_posts")
        self.db.execute(fts[8])
