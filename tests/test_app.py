import unittest

from app import UserRecord, find_user, init_db


class FindUserTest(unittest.TestCase):
    def setUp(self) -> None:
        self.conn = init_db()

    def tearDown(self) -> None:
        self.conn.close()

    def test_returns_matching_user(self) -> None:
        users = find_user(self.conn, "bob")
        self.assertEqual(users, [UserRecord(user_id=2, username="bob", role="member")])

    def test_returns_empty_for_unknown_user(self) -> None:
        self.assertEqual(find_user(self.conn, "charlie"), [])

    def test_blocks_sql_injection(self) -> None:
        payload = "' OR '1'='1"
        self.assertEqual(find_user(self.conn, payload), [])


if __name__ == "__main__":
    unittest.main()
