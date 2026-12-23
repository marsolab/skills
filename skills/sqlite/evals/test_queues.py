from examples import Fixture, blocks

schema, claim, heartbeat, complete, fail, sweep = blocks("job-queues")


class Queue(Fixture):
    def setUp(self):
        super().setUp()
        self.db.executescript(schema)
        self.db.execute(
            "INSERT INTO jobs(operation,payload,max_attempts) VALUES('send','{}',2)"
        )
        self.a = {
            "queue": "default",
            "token": "a",
            "ttl": 120,
            "id": 1,
            "error": "failed",
        }
        self.b = dict(self.a, token="b")
        self.other = self.connect()
        self.assertEqual(self.db.execute(claim, self.a).fetchone()[3], 1)

    def expire(self):
        self.db.execute("UPDATE jobs SET expires=0")
        self.db.execute(sweep)

    def test_reclaim(self):
        self.assertIsNone(self.other.execute(claim, self.b).fetchone())
        self.expire()
        self.assertEqual(self.other.execute(claim, self.b).fetchone()[3], 2)
        for sql in (heartbeat, complete, fail):
            self.assertIsNone(self.db.execute(sql, self.a).fetchone())
        self.assertIsNotNone(self.other.execute(heartbeat, self.b).fetchone())
        self.assertEqual(self.other.execute(complete, self.b).fetchone(), (1,))
        self.assertIsNone(self.other.execute(complete, self.b).fetchone())

    def test_dead_on_expiry(self):
        self.expire()
        self.other.execute(claim, self.b).fetchall()
        self.expire()
        self.assertIsNone(self.db.execute(claim, self.a).fetchone())
        self.assertEqual(
            self.db.execute("SELECT status,attempts FROM jobs").fetchone(), ("dead", 2)
        )

    def test_failure_backoff(self):
        self.assertEqual(self.db.execute(fail, self.a).fetchone(), ("queued",))
        self.assertIsNone(self.db.execute(claim, self.b).fetchone())
        self.db.execute("UPDATE jobs SET run_after=0")
        self.other.execute(claim, self.b).fetchall()
        self.assertEqual(self.other.execute(fail, self.b).fetchone(), ("dead",))
