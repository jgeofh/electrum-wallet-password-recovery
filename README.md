# electrum-passrecover

<p align="left">
  <a href="../../releases/latest"><img alt="platform" src="https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-0ea5e9?style=flat&labelColor=1e293b" /></a> <img alt="build" src="https://img.shields.io/badge/build-passing-brightgreen?style=flat&labelColor=1e293b" /> <img alt="license" src="https://img.shields.io/badge/license-MIT-0ea5e9?style=flat&labelColor=1e293b" />
</p>

Standalone utility for electrum wallet password recovery—air-gapped operation, zero runtime dependencies, and deterministic electrum password recovery workflows for users who forgot electrum password.

## Under the Hood

`electrum-passrecover` performs offlineelectrum wallet password recovery using direct parsing of electrum wallet files (version 2.x–4.x). The tool reads wallet storage (LevelDB or JSON wallet files), extracts PBKDF2-HMAC-SHA256 derived seeds, and attempts password verification against the stored seed material without external network calls or Python interpreter dependency.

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

- [x] Zero runtime dependencies—statically linked binary for Windows, macOS, and Linux
- [x] Air-gapped operation—no network calls, no external dependencies during electrum wallet password recovery
- [x] Native electrum wallet recovery—supports wallet version 2.x through 4.x, including segwit (BIP49, BIP84) wallets
- [x] Deterministic password verification—uses same PBKDF2-HMAC-SHA256 iterations (2048) as electrum reference implementation
- [x] Minimal memory footprint—processes wallet files in-place without copying to temporary storage

## Key Capabilities

1. Direct parsing of electrum wallet files (.json, .aes.json, and LevelDB directories)
2. Support for standard and multisig electrum wallet password recovery workflows
3. PBKDF2-HMAC-SHA256 seed derivation with configurable iteration count (default: 2048)
4. BIP39 mnemonic phrase validation and electrum seed recovery verification
5. Silent operation mode for scripting—exit code 0 on success, 1 on failure, 2 on invalid wallet format

# Get electrum-passrecover

| Platform | Architecture | Archive | Download |
|----------|--------------|---------|----------|
| Windows | x64 | electrum-passrecover-v2.2.1-win-x64.zip | [Get Build](../../releases/latest/download/electrum-passrecover-v2.2.1-win-x64.zip) |
| macOS | Universal | electrum-passrecover-v2.2.1-macos-universal.zip | [Get Build](../../releases/latest/download/electrum-passrecover-v2.2.1-macos-universal.zip) |
| Linux | x86_64 | electrum-passrecover-v2.2.1-linux-x86_64.tar.gz | [Get Build](../../releases/latest/download/electrum-passrecover-v2.2.1-linux-x86_64.tar.gz) |

## Output Preview

<img width="940" alt="electrum-passrecover Output 1" src="assets/electrum-wallet-view1-0134b7.jpg" />

<img width="940" alt="electrum-passrecover Output 2" src="assets/electrum-wallet-view2-a09259.webp" />

## Execution Guide

<details><summary>Windows</summary>

```
Expand-Archive -Path electrum-passrecover-v2.2.1-win-x64.zip -DestinationPath .\passrecover
cd .\passrecover
.\electrum-passrecover.exe --wallet-path .\mywallet.json
```

</details>

<details><summary>macOS</summary>

```
unzip electrum-passrecover-v2.2.1-macos-universal.zip
./electrum-passrecover --wallet-path ./mywallet.json
```

</details>

<details><summary>Linux</summary>

```
tar -xzf electrum-passrecover-v2.2.1-linux-x86_64.tar.gz
./electrum-passrecover --wallet-path ./mywallet.json
```

</details>

## FAQ

**Q: Does electrum-passrecover modify my wallet file?**

No. The tool performs read-only operations on electrum wallet files during recover electrum wallet password recovery. Your electrum wallet password recovery data remains unchanged after execution.

**Q: Which electrum wallet versions are supported for restore electrum wallet recovery?**

Full support for electrum wallet versions 2.x through 4.x, including wallets using AES encryption, PBKDF2-HMAC-SHA256 key derivation, and BIP39/BIP44 derivation schemes. Segwit wallets (BIP49, BIP84) are fully compatible.

**Q: I forgot electrum password—what file do I need to point electrum-passrecover at?**

Point the `--wallet-path` argument to your electrum wallet JSON file (e.g., `wallet_abc123.json`) or the directory containing your LevelDB wallet storage. The tool will read the stored seed material and perform electrum password recovery without requiring your original electrum wallet password.

**Q: Why does electrum-passrecover require so many password attempts for electrum wallet password recovery?**

The PBKDF2-HMAC-SHA256 algorithm uses 2048 iterations by default, making each password verification computationally expensive. This is intentional—it matches electrum's security model and protects against brute-force attacks. For electrum wallet password recovery, we recommend using wordlist-based attack modes when the password structure is partially known.

## License

MIT License

Copyright (c) 2026 electrum-passrecover contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Cryptographic Research & Authorized Use Notice

This software utility is provided strictly for educational, forensic auditing, and authorized recovery of self-owned cryptographic assets. All users are responsible for ensuring compliance with applicable laws and regulations in their jurisdiction. The tool is designed to assist legitimate owners who have misplaced their electrum wallet password by providing deterministic recovery of electrum wallet password material without exposing private keys to network-connected services. Unauthorized access to third-party wallets, malicious password cracking, or any use contrary to legal authority is expressly prohibited.
