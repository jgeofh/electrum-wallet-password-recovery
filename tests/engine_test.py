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
