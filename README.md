# auto2john

[![CI](https://github.com/vulnquest58/auto2john/actions/workflows/ci.yml/badge.svg)](https://github.com/vulnquest58/auto2john/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)

`auto2john` detects protected files and directories, selects the matching John the Ripper
`*2john` converter, runs it, and writes the extracted hash lines to a permission-restricted
output file.

It is the official file-to-hash companion to
[HashVault](https://github.com/vulnquest58/HashVault). It remains a standalone Python CLI,
works with any existing John the Ripper installation, and is also available as the
`hashvault auto2john` command.

## Features

- Built-in magic-byte and ZIP container detection, so file extensions are not trusted.
- Optional `python-magic` MIME hints as a last-resort fallback.
- 57 converter profiles covering archives, documents, password managers, wallets, disk
  encryption, keys, network captures, system files, and miscellaneous formats.
- Converter discovery from John run directories, PATH, explicit tool directories, or an
  explicit tool path.
- Atomic output writes with mode `0600` on POSIX, symlink refusal, and overwrite protection.
- JSON output for automation and `--detect-only` for inspection without conversion.
- No shell execution for `.py`, `.pl`, or executable converters. `.sh` helpers use `bash` or
  `sh`.

## Requirements

- Python 3.10 or newer.
- A John the Ripper installation containing the relevant `*2john` helpers.
- `perl` for `.pl` helpers and a POSIX shell for `.sh` helpers.
- Optional: `python-magic` and the system `libmagic` library.

## Installation

Run it directly from this directory:

```bash
python auto2john.py --help
```

Install it as a console command:

```bash
python -m pip install .
auto2john --version
```

Install with optional libmagic support:

```bash
python -m pip install ".[magic]"
```

## Quick start

```bash
# Detect the format and write hashes/secret.hash
auto2john secret.zip

# Inspect detection without running a converter
auto2john wallet.json --detect-only

# Force a profile and choose an output file
auto2john wallet.json --profile ethereum --out hashes/ethereum.hash

# Use a specific John run directory
auto2john volume.img --profile bitlocker --tool-dir /opt/john/run

# Show the command without executing it
auto2john vault.kdbx --john-bin /usr/bin/john --dry-run --json
```

The default output is `hashes/<input-stem>.hash` relative to the current working directory.
For a directory input, the directory name is used as the stem.

## Detection order

Detection is deterministic and conservative:

1. Built-in magic signatures, including ZIP container inspection for Office and iWork files.
2. Filename hints such as `wallet.dat`, `.encfs6.xml`, or `bitwarden.json`.
3. File extension.
4. Optional `python-magic` MIME hint (`--no-libmagic` disables this step).

If more than one profile remains at the same confidence level, `auto2john` reports the
candidates and exits with status `2`. Select one with `--profile`.

ZIP files are opened and inspected before the generic `zip` profile is considered. This is
what distinguishes DOCX/XLSX/PPTX, iWork, and ordinary ZIP archives without trusting the
extension.

## Converter discovery

Each profile names a converter such as `zip2john`, `pdf2john.pl`, or `bitlocker2john.py`.
`auto2john` searches:

1. Directories passed with `--tool-dir` (repeatable).
2. Directories in `AUTO2JOHN_TOOL_DIRS` (separated by the platform path separator).
3. The directory in `JOHN_RUN_DIR`.
4. The directory containing `--john-bin`, or its parent when a binary is named.
5. Default locations: `~/john/run`, `~/john-jumbo/run`, `/usr/share/john`,
   `/usr/local/share/john`, `/opt/john/run`, `/usr/lib/john`, `./tools/converters`, and the
   current directory.
6. `PATH`.

Each search root and its immediate subdirectories are checked. This supports layouts such as
`tools/converters/zip2john.py` and John's `run/` directory.

Converter execution:

- `.py` runs with the current Python interpreter.
- `.pl` requires `perl`.
- `.sh` requires `bash` or `sh`.
- Executables are run directly.
- Files without an extension are checked for a supported shebang.

Use `--tool` to bypass discovery with an explicit path or name. Use `--list-tools` to see
which converters are currently resolvable.

## Output safety

- Output files are written atomically through a temporary file in the destination directory.
- POSIX output mode is `0600`; the destination directory is created with mode `0700`.
- Existing output files are not replaced unless `--force` is used.
- Symlink output paths are refused.
- Converter output is capped at 8 MiB, and the converter timeout defaults to 120 seconds.
- Empty converter output is treated as an error.

## Command-line reference

| Option | Purpose |
| --- | --- |
| `input` | File or directory to convert. Required unless listing. |
| `--profile KEY` | Force a profile instead of detecting. |
| `--out PATH` | Write hashes to an explicit file. |
| `--out-dir PATH` | Write `<stem>.hash` into this directory. |
| `--tool PATH_OR_NAME` | Use an explicit converter. |
| `--tool-dir PATH` | Add a converter search directory; repeatable. |
| `--john-bin PATH` | Locate converters next to a John binary or run directory. |
| `--tool-arg VALUE` | Append a converter argument; repeatable. Use `--tool-arg=--flag` for values beginning with `-`. |
| `--force` | Replace an existing output file. |
| `--dry-run` | Detect and resolve, print the command, but do not run it. |
| `--detect-only` | Print the selected profile without resolving or running a converter. |
| `--list` | List supported profiles. |
| `--list-tools` | Resolve every profile's converter and report missing tools. |
| `--json` | Emit machine-readable JSON. |
| `--no-libmagic` | Disable optional `python-magic` hints. |
| `--timeout SECONDS` | Converter timeout. Default: `120`. |
| `--version` | Print the version. |

Exit codes: `0` success, `2` detection/tool/output error, `130` interrupted.

## Supported profiles

Run `auto2john --list` for the live catalog. The current profile set is:

| Profile | Category | Converter | Extensions |
| --- | --- | --- | --- |
| `zip` | Archives | `zip2john` | `zip` |
| `rar` | Archives | `rar2john` | `rar` |
| `7z` | Archives | `7z2john.pl` | `7z` |
| `apex` | Archives | `apex2john.py` | `apx` |
| `pdf` | Documents | `pdf2john.pl` | `pdf` |
| `office` | Documents | `office2john.py` | `docx`, `xlsx`, `pptx`, `doc`, `xls`, `ppt` |
| `iwork` | Documents | `iwork2john.py` | `pages`, `numbers`, `key` |
| `applenotes` | Documents | `applenotes2john.py` | - |
| `keepass` | Password managers | `keepass2john` | `kdbx`, `kdb` |
| `bitwarden` | Password managers | `bitwarden2john.py` | `json` |
| `1password` | Password managers | `1password2john.py` | `1pif` |
| `dashlane` | Password managers | `dashlane2john.py` | - |
| `enpass` | Password managers | `enpass2john.py` | - |
| `andotp` | Password managers | `andotp2john.py` | `json.aes` |
| `authenticator` | Password managers | `authenticator2john.py` | - |
| `bitcoin` | Wallets | `bitcoin2john.py` | `dat` |
| `ethereum` | Wallets | `ethereum2john.py` | `json` |
| `electrum` | Wallets | `electrum2john.py` | `json` |
| `blockchain` | Wallets | `blockchain2john.py` | `aes.json` |
| `cardano` | Wallets | `cardano2john.py` | - |
| `bitshares` | Wallets | `bitshares2john.py` | `bin` |
| `keplr` | Wallets | `keplr2john.py` | - |
| `bitlocker` | Disk encryption | `bitlocker2john.py` | `img`, `vhd`, `vhdx` |
| `dmg` | Disk encryption | `dmg2john` | `dmg` |
| `luks` | Disk encryption | `luks2john` | `img` |
| `truecrypt` | Disk encryption | `truecrypt2john.py` | `tc` |
| `diskcryptor` | Disk encryption | `diskcryptor2john.py` | - |
| `bestcrypt` | Disk encryption | `bestcrypt2john.py` | `jbc` |
| `bestcryptve` | Disk encryption | `bestcryptve2john.py` | `bde` |
| `encfs` | Disk encryption | `encfs2john.py` | `encfs6.xml` |
| `ecryptfs` | Disk encryption | `ecryptfs2john.py` | - |
| `androidfde` | Disk encryption | `androidfde2john.py` | `img` |
| `geli` | Disk encryption | `geli2john.py` | - |
| `axcrypt` | Disk encryption | `axcrypt2john.py` | `axx` |
| `ssh` | Keys | `ssh2john.py` | `pem`, `key` |
| `putty` | Keys | `putty2john` | `ppk` |
| `gpg` | Keys | `gpg2john` | `gpg`, `asc` |
| `pem` | Keys | `pem2john.py` | `pem` |
| `pfx` | Keys | `pfx2john.py` | `pfx`, `p12` |
| `openssl` | Keys | `openssl2john.py` | `key` |
| `bks` | Keys | `bks2john.py` | `bks` |
| `pcap` | Network | `pcap2john` | `pcap`, `pcapng` |
| `krb` | Network | `krb2john.py` | `pdml` |
| `ccache` | Network | `ccache2john.py` | - |
| `apop` | Network | `apop2john` | - |
| `aruba` | Network | `aruba2john.py` | - |
| `aix` | System | `aix2john` | - |
| `racf` | System | `racf2john` | - |
| `dpapimk` | System | `DPAPImk2john.py` | - |
| `androidbackup` | System | `androidbackup2john.py` | `ab` |
| `ansible` | Misc | `ansible2john.py` | - |
| `filezilla` | Misc | `filezilla2john.py` | `xml` |
| `deepsound` | Misc | `deepsound2john.py` | `wav`, `mp3`, `flac`, `ogg` |
| `pse` | Misc | `pse2john.py` | `pse` |
| `vmx` | Misc | `vmx2john.py` | `vmx` |
| `vdi` | Misc | `vdi2john.pl` | `vdi` |
| `mozilla` | Misc | `mozilla2john.py` | - |

Profiles with no default extension normally require `--profile` or a magic/filename match.
`bitlocker` passes `-i` and `dpapimk` passes `-d` automatically; use `--tool-arg` for other
converter-specific options.

## JSON output

Successful conversion:

```json
{
  "ok": true,
  "input": "secret.zip",
  "detection": {
    "profile": "zip",
    "description": "ZIP archive",
    "confidence": "magic",
    "reason": "magic signature",
    "warnings": []
  },
  "tool": "/opt/john/run/zip2john",
  "command": ["/opt/john/run/zip2john", "secret.zip"],
  "output": "hashes/secret.hash",
  "hashes": 1,
  "dry_run": false
}
```

Errors use `{"ok": false, "error": "..."}`. Ambiguous detections also include a
`candidates` array.

## Limitations

- The profile catalog is static. It does not fetch or regenerate the tool list from an
  upstream John the Ripper repository.
- Detection is based on signatures and naming heuristics. Always review `--detect-only` or
  `--dry-run` output for unusual evidence.
- Some converters need optional dependencies or format-specific input conventions. Missing
  tools are reported, but `auto2john` does not install John or Perl.
- Output permissions are enforced on POSIX. Windows ACLs are inherited from the destination
  directory.
- The tool does not attempt to crack hashes. Use the printed `john` command or HashVault for
  that stage.

## Contributing

Contributions are welcome from the security, forensics, Python, and John the Ripper
communities. Good first contributions include:

- Adding or correcting a converter profile, filename hint, or magic signature.
- Adding tests for a format, edge case, or platform behavior.
- Improving Windows, macOS, or BSD compatibility.
- Expanding documentation, examples, and profile provenance.
- Reviewing tool-resolution and output-safety behavior.

Please read [CONTRIBUTING.md](CONTRIBUTING.md) before opening a pull request, and follow the
[Code of Conduct](CODE_OF_CONDUCT.md). Use [GitHub Issues](https://github.com/vulnquest58/auto2john/issues)
for reproducible bugs and scoped feature requests, and
[GitHub Discussions](https://github.com/vulnquest58/auto2john/discussions) for questions,
ideas, and design conversations. Report vulnerabilities privately using
[SECURITY.md](SECURITY.md).

The project is maintained as part of the HashVault ecosystem. Contributions that improve
compatibility between the standalone CLI and HashVault are especially valuable.

## Development

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
python -m pip install -e ".[dev]"
python -m unittest discover -s tests -v
python -m ruff check auto2john.py tests/test_auto2john.py
```

The tests use temporary fake `zip2john.py` and `pdf2john.pl` helpers, so they do not require
a John installation. Install the optional MIME fallback with `pip install -e ".[dev,magic]"`.
The CI matrix covers Python 3.10 through 3.13 on Linux and Python 3.12 on Windows.
