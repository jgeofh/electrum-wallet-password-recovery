# Electrum PassRecover

Electrum wallet password recovery tool.

## Description

This tool helps recover lost passwords for Electrum Bitcoin wallet files. It supports:

- Multiple wallet types: standard, segwit, p2sh-segwit, multisig
- Dictionary attack using wordlists
- Brute force password recovery
- Wallet file verification and analysis

## Installation

```bash
pip install electrum-passrecover
```

## Usage

### Verify Wallet File

```bash
electrum-passrecover verify /path/to/wallet.json
```

### Show Wallet Information

```bash
electrum-passrecover info /path/to/wallet.json
```

### Recover Password (Dictionary Attack)

```bash
electrum-passrecover crack -w wordlist.txt /path/to/wallet.json
```

### Recover Password (Brute Force)

```bash
electrum-passrecover crack --brute-force --min-length 4 --max-length 8 /path/to/wallet.json
```

## Supported Wallet Formats

- Electrum wallet files (JSON format)
- Base64-encoded wallet files
- Standard, segwit, and multisig wallet types

## Recovery Methods

1. **Dictionary Attack**: Uses a wordlist to try common passwords
2. **Brute Force**: Systematically tries all possible password combinations

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

- Electrum wallet developers for the wallet format documentation
- The Bitcoin community for ongoing support

## Disclaimer

This tool is intended for legitimate password recovery purposes only. Use it only on wallets you own or have explicit permission to access. The authors are not responsible for any misuse of this software.
