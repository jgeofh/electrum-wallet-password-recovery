"""CLI entry point for electrum-passrecover."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import run_recovery


EXIT_FOUND = 0
EXIT_NOT_FOUND = 1
EXIT_ERROR = 2


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='electrum-passrecover',
        description='Offline Electrum wallet password recovery utility',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            'Examples:\n'
            '  electrum-passrecover --wallet-path ./wallet.dat --wordlist ./common.txt\n'
            '  electrum-passrecover --wallet-path ./wallet.dat --wordlist ./rockyou.txt --kdf scrypt\n'
        ),
    )
    parser.add_argument(
        '--wallet-path',
        required=True,
        type=Path,
        metavar='FILE',
        help='Path to Electrum wallet file',
    )
    parser.add_argument(
        '--wordlist',
        required=True,
        type=Path,
        metavar='FILE',
        help='Path to password wordlist (one password per line)',
    )
    parser.add_argument(
        '--kdf',
        choices=['pbkdf2', 'scrypt'],
        default='pbkdf2',
        help='Key derivation function used by the wallet (default: pbkdf2)',
    )
    parser.add_argument(
        '--max-attempts',
        type=int,
        default=None,
        metavar='N',
        help='Limit the number of password candidates tried',
    )
    parser.add_argument(
        '--version',
        action='version',
        version='electrum-passrecover v2.2.1',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    wallet_path: Path = args.wallet_path
    wordlist_path: Path = args.wordlist

    if not wallet_path.is_file():
        print(f'[error] Wallet file not found: {wallet_path}', file=sys.stderr)
        return EXIT_ERROR

    if not wordlist_path.is_file():
        print(f'[error] Wordlist not found: {wordlist_path}', file=sys.stderr)
        return EXIT_ERROR

    print(f'[*] Wallet: {wallet_path}')
    print(f'[*] Wordlist: {wordlist_path}')
    print(f'[*] KDF: {args.kdf.upper()}')
    print('[*] Starting recovery scan...')

    try:
        result = run_recovery(
            wallet_path=wallet_path,
            wordlist_path=wordlist_path,
            kdf=args.kdf,
            max_attempts=args.max_attempts,
        )
    except ValueError as exc:
        print(f'[error] {exc}', file=sys.stderr)
        return EXIT_ERROR

    if result is not None:
        print(f'[+] Password found: {result}')
        return EXIT_FOUND
    else:
        print('[-] Password not found in wordlist.')
        return EXIT_NOT_FOUND


if __name__ == '__main__':
    sys.exit(main())
