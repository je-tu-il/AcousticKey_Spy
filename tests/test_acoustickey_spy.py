import unittest
import server

class TestAcousticKey(unittest.TestCase):
    def test_profiles(self):
        self.assertIn("Space", server.ACOUSTIC_PROFILES)
        self.assertIn("Enter", server.ACOUSTIC_PROFILES)

if __name__ == "__main__":
    unittest.main()
