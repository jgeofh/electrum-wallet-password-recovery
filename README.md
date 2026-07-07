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
