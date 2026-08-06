"""Unit tests for the recovery engine module."""

import unittest

from src.engine import RecoveryEngine, RecoveryResult, RecoveryStrategy


class TestRecoveryStrategy(unittest.TestCase):
    """Tests for RecoveryStrategy."""
    
    def test_wordlist_strategy(self):
        """Test wordlist-based strategy."""
        wordlist_path = "/tmp/test_wordlist.txt"
        with open(wordlist_path, "w") as f:
            f.write("password123\nsecret\ntest1234\n")
        
        strategy = RecoveryStrategy(wordlist_path)
        
        passwords = list(strategy.generate_passwords(limit=2))
        self.assertEqual(len(passwords), 2)
        self.assertIn("password123", passwords)
        self.assertIn("secret", passwords)
    
    def test_brute_force_strategy(self):
        """Test brute force strategy."""
        strategy = RecoveryStrategy(None)
        strategy.enable_brute_force(
            min_length=1,
            max_length=2,
            charset="digits"
        )
        
        passwords = list(strategy.generate_passwords(limit=15))
        self.assertIn("0", passwords)
        self.assertIn("1", passwords)
        self.assertIn("00", passwords)
        self.assertIn("12", passwords)
        # 10 single digits + 100 double digits = 110 total, limit is 15
        self.assertLessEqual(len(passwords), 15)
    
    def test_charset_combinations(self):
        """Test different charset configurations."""
        strategy = RecoveryStrategy(None)
        strategy.enable_brute_force(min_length=1, max_length=1, charset="ascii")
        passwords = list(strategy.generate_passwords(limit=10))
        self.assertGreater(len(passwords), 0)


class TestRecoveryResult(unittest.TestCase):
    """Tests for RecoveryResult."""
    
    def test_success_result(self):
        """Test successful recovery result."""
        result = RecoveryResult(success=True, password="test123")
        self.assertTrue(result.success)
        self.assertEqual(result.password, "test123")
        self.assertIsNone(result.error)
    
    def test_failure_result(self):
        """Test failed recovery result."""
        result = RecoveryResult(success=False, error="Max attempts exceeded")
        self.assertFalse(result.success)
        self.assertIsNone(result.password)
        self.assertEqual(result.error, "Max attempts exceeded")


if __name__ == "__main__":
    unittest.main()
