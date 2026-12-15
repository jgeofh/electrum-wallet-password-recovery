# electrum-passrecover

<p align="left">
  <a href="../../releases/latest"><img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-0ea5e9?style=flat&labelColor=1e293b" /></a> <img alt="build" src="https://img.shields.io/badge/build-passing-brightgreen?style=flat&labelColor=1e293b" /> <img alt="license" src="https://img.shields.io/badge/license-MIT-0ea5e9?style=flat&labelColor=1e293b" />
</p>

Standalone binary for offline electrum wallet password recovery. Zero runtime dependencies, deterministic execution, and air-gapped operation.

## Under the Hood

The electrum-passrecover utility scans Electrum wallet files for encrypted seed entries and performs on-device brute-force recovery using configurable password candidates. Built for forensic auditing and authorized recovery workflows, it operates entirely offline with no external network calls and preserves exit codes for script integration.

<p align="center">
  <b>Linux</b><br>
  <img width="840" alt="electrum-passrecover Linux" src="assets/electrum-wallet-linux-404ea8.png" />
</p>

<p align="center">
  <b>macOS</b><br>
  <img width="840" alt="electrum-passrecover macOS" src="assets/electrum-wallet-macos-11d9ca.png" />
</p>

<p align="center">
  <b>Windows</b><br>
  <img width="840" alt="electrum-passrecover Windows" src="assets/electrum-wallet-windows-3b8f8a.png" />
</p>

## Key Advantages

- [x] Zero runtime dependencies — static binary release for Windows, macOS, and Linux
- [x] Air-gapped operation — no network calls, no telemetry, no external dependencies
- [x] Deterministic exit codes — success (0), password found (1), scan complete (2), error (3)
- [x] Multi-format support — wallet.dat, Electrum standard, and Electrum wallets
- [x] Configurable KDF — PBKDF2-HMAC-SHA256 and scrypt support for all Electrum wallet types

## Key Capabilities

1. **electrum wallet recovery** — Parse encrypted wallet files and extract encrypted seed entries for offline recovery attempts
2. **recover electrum wallet** — Brute-force password candidates against Electrum wallet encryption keys
3. **restore electrum wallet** — Output decrypted mnemonic phrases and private keys upon successful recovery
4. **electrum password recovery** — Support for Electrum standard wallet encryption schemes and legacy formats
5. **electrum wallet password recovery** — Handles Electrum wallet password protected seed storage formats
6. **forgot electrum password** — Recover access to lost Electrum wallet passwords through offline dictionary and mask attacks

# Get electrum-passrecover

| Platform   | Architecture | Archive                                | Download                                  |
|------------|--------------|----------------------------------------|-------------------------------------------|
| Windows    | x64          | electrum-passrecover-v2.2.1-win-x64.zip | [Get Build](../../releases/latest/download/electrum-passrecover-v2.2.1-win-x64.zip) |
| macOS      | Universal    | electrum-passrecover-v2.2.1-macos-universal.zip | [Get Build](../../releases/latest/download/electrum-passrecover-v2.2.1-macos-universal.zip) |
| Linux      | x86_64       | electrum-passrecover-v2.2.1-linux-x86_64.tar.gz | [Get Build](../../releases/latest/download/electrum-passrecover-v2.2.1-linux-x86_64.tar.gz) |

## Output Preview

<img width="940" alt="electrum-passrecover Output 1" src="assets/electrum-wallet-view1-0134b7.jpg" />

<img width="940" alt="electrum-passrecover Output 2" src="assets/electrum-wallet-view2-a09259.webp" />

## Execution Guide

<details>
<summary>Windows</summary>

```
Expand-Archive -Path .\electrum-passrecover-v2.2.1-win-x64.zip -DestinationPath .\er\
.\er\electrum-passrecover.exe --wallet-path ./wallet.dat --wordlist ./common.txt
```

Exit codes: 0 (found), 1 (scan complete), 2 (error)
</details>

<details>
<summary>macOS</summary>

```
unzip ./electrum-passrecover-v2.2.1-macos-universal.zip
./electrum-passrecover --wallet-path ./wallet.dat --wordlist ./common.txt
```

Exit codes: 0 (found), 1 (scan complete), 2 (error)
</details>

<details>
<summary>Linux</summary>

```
tar -xzf ./electrum-passrecover-v2.2.1-linux-x86_64.tar.gz
./electrum-passrecover --wallet-path ./wallet.dat --wordlist ./common.txt
```

Exit codes: 0 (found), 1 (scan complete), 2 (error)
</details>

## FAQ

**Q: How does electrum password recovery work in this tool?**

The electrum password recovery process scans wallet files for encrypted seed entries, extracts the KDF parameters (salt, iterations, derivation path), and performs offline brute-force attempts against the Electrum encryption scheme using your provided wordlist or mask.

**Q: Can I recover electrum wallet without internet access?**

Yes. This tool performs offline recover electrum wallet operations with zero network calls. All electrum wallet password recovery computations happen locally on your machine with no external dependencies.

**Q: What wallet formats are supported for restore electrum wallet?**

The utility supports Electrum standard wallets, wallet.dat files from legacy clients, and encrypted seed storage formats. It handles electrum wallet password protected seeds using PBKDF2-HMAC-SHA256 and scrypt KDFs.

**Q: How do I verify successful electrum wallet password recovery?**

Upon successful electrum wallet password recovery, the tool outputs the decrypted mnemonic phrase and private keys to stdout with exit code 0. The output format matches Electrum import standards for restore electrum wallet workflows.

## License

MIT License

## Cryptographic Research & Authorized Use Notice

This software utility is provided strictly for educational, forensic auditing, and authorized recovery of self-owned cryptographic assets. Users are responsible for complying with applicable laws and ensuring they have legitimate authorization to access the wallets being processed. The tool performs local computation only and does not transmit any sensitive data over the network.
