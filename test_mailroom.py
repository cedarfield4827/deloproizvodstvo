import sqlite3
import unittest

from mailroom import close, connect, letters, register


class RegisterTests(unittest.TestCase):
    def setUp(self):
        self.db = connect(":memory:")
        self.addCleanup(self.db.close)
        self.card = ("Луч", "17", "Акт", "Отдел", "2026-12-10")
        self.key = register(self.db, *self.card)

    def test_due_today(self):
        self.assertEqual(letters(self.db, "2026-12-10"), [])

    def test_next_day(self):
        rows = letters(self.db, "2026-12-11")
        self.assertEqual([r[0] for r in rows], [self.key])

    def test_duplicate(self):
        with self.assertRaises(sqlite3.IntegrityError):
            register(self.db, *self.card)

    def test_other_sender(self):
        register(self.db, "Маяк", *self.card[1:])
        self.assertEqual(len(letters(self.db)), 2)

    def test_reply_keeps_record(self):
        close(self.db, self.key, "41")
        self.assertFalse(letters(self.db, "2026-12-11"))
        self.assertEqual(letters(self.db)[0][-1], "41")

    def test_second_reply(self):
        close(self.db, self.key, "41")
        with self.assertRaises(ValueError):
            close(self.db, self.key, "42")

    def test_blank_reply(self):
        with self.assertRaises(ValueError):
            close(self.db, self.key, " ")

    def test_bad_date(self):
        with self.assertRaises(ValueError):
            register(self.db, *self.card[:-1], "2026-02-30")
