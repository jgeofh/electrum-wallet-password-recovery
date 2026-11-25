"""Command-line interface for electrum-passrecover."""

import argparse
import json
import sys
from pathlib import Path

from .core import ElectrumWalletParser, WalletVerificationResult, verify_wallet_file
from .engine import RecoveryEngine, RecoveryStrategy


def print_result(result: WalletVerificationResult) -> None:
    """Pretty-print a wallet verification result."""
    print(f"\nWallet Verification:")
    print(f"  Valid: {result.is_valid}")
    if result.wallet_type:
        print(f"  Type: {result.wallet_type.value}")
    if result.version:
        print(f"  Version: {result.version}")
    if result.keystore_type:
        print(f"  Keystore: {result.keystore_type}")
    if result.error:
        print(f"  Error: {result.error}")


def cmd_verify(args: argparse.Namespace) -> int:
    """Handle the 'verify' command."""
    result = verify_wallet_file(args.wallet)
    print_result(result)
    return 0 if result.is_valid else 1


def cmd_info(args: argparse.Namespace) -> int:
    """Handle the 'info' command."""
    try:
        with open(args.wallet, 'rb') as f:
            data = f.read()
        
        parser = ElectrumWalletParser(data)
        if not parser.parse():
            print(f"Error: {parser.get_error()}", file=sys.stderr)
            return 1
        
        result = parser.verify()
        print_result(result)
        
        # Additional details
        is_encrypted, enc_type = parser.get_encryption_info()
        print(f"\nEncryption:")
        print(f"  Encrypted: {is_encrypted}")
        if enc_type:
            print(f"  Type: {enc_type}")
        
        addresses = parser.get_addresses()
        if addresses:
            print(f"\nAddresses ({len(addresses)}):")
            for addr in addresses[:10]:
                print(f"  - {addr}")
            if len(addresses) > 10:
                print(f"  ... and {len(addresses) - 10} more")
        
        return 0
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def cmd_crack(args: argparse.Namespace) -> int:
    """Handle the 'crack' (password recovery) command."""
    try:
        with open(args.wallet, 'rb') as f:
            data = f.read()
        
        parser = ElectrumWalletParser(data)
        if not parser.parse():
            print(f"Error parsing wallet: {parser.get_error()}", file=sys.stderr)
            return 1
        
        is_encrypted, _ = parser.get_encryption_info()
        if not is_encrypted:
            print("Warning: Wallet does not appear to be encrypted")
        
        # Build strategy
        strategy = RecoveryStrategy(args.wordlist)
        
        if args.brute_force:
            strategy.enable_brute_force(
                min_length=args.min_length,
                max_length=args.max_length,
                charset=args.charset
            )
        
        engine = RecoveryEngine(parser)
        result = engine.recover_password(strategy)
        
        if result.success:
            print(f"\nPassword recovered: {result.password}")
            return 0
        else:
            print(f"\nRecovery failed: {result.error}")
            return 1
            
    except FileNotFoundError:
        print(f"Error: Wallet file not found: {args.wallet}", file=sys.stderr)
        return 1
    except Exception as e:
        print(f"Error: {e}", file=sys.stderr)
        return 1


def main() -> int:
    """Main entry point for the CLI."""
    parser = argparse.ArgumentParser(
        prog="electrum-passrecover",
        description="Electrum wallet password recovery tool"
    )
    
    subparsers = parser.add_subparsers(dest="command", help="Available commands")
    
    # Verify command
    verify_parser = subparsers.add_parser(
        "verify",
        help="Verify wallet file integrity and format"
    )
    verify_parser.add_argument(
        "wallet",
        help="Path to Electrum wallet file"
    )
    verify_parser.set_defaults(func=cmd_verify)
    
    # Info command
    info_parser = subparsers.add_parser(
        "info",
        help="Display detailed wallet information"
    )
    info_parser.add_argument(
        "wallet",
        help="Path to Electrum wallet file"
    )
    info_parser.set_defaults(func=cmd_info)
    
    # Crack command
    crack_parser = subparsers.add_parser(
        "crack",
        help="Attempt to recover wallet password"
    )
    crack_parser.add_argument(
        "wallet",
        help="Path to Electrum wallet file"
    )
    crack_parser.add_argument(
        "-w", "--wordlist",
        help="Path to wordlist file for dictionary attack"
    )
    crack_parser.add_argument(
        "-b", "--brute-force",
        action="store_true",
        help="Enable brute force mode"
    )
    crack_parser.add_argument(
        "--min-length",
        type=int,
        default=1,
        help="Minimum password length for brute force (default: 1)"
    )
    crack_parser.add_argument(
        "--max-length",
        type=int,
        default=8,
        help="Maximum password length for brute force (default: 8)"
    )
    crack_parser.add_argument(
        "--charset",
        default="ascii",
        help="Charset for brute force: ascii, digits, alpha, alphanumeric (default: ascii)"
    )
    crack_parser.set_defaults(func=cmd_crack)
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return 1
    
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
