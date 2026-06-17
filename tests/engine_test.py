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
