import unittest

from app.users import User, UserRepo


class TestUserRepo(unittest.TestCase):
    def test_batch_lookup(self) -> None:
        repo = UserRepo({"u1": User("u1", "alice"), "u2": User("u2", "bob")})
        found = repo.get_users(["u1", "u2"])
        self.assertEqual(set(found.keys()), {"u1", "u2"})
        self.assertEqual(repo.query_count, 1)
