"""Tests for the standalone auto2john converter."""

from __future__ import annotations

import io
import json
import os
import stat
import sys
import tempfile
import unittest
import zipfile
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import auto2john

FAKE_TOOL = """#!/usr/bin/env python3
import sys
print("fake:" + sys.argv[-1])
"""


class Auto2JohnTestCase(unittest.TestCase):
    def setUp(self) -> None:
        self.temporary = tempfile.TemporaryDirectory()
        self.root = Path(self.temporary.name)
        self.tools = self.root / "tools"
        self.tools.mkdir()
        (self.tools / "zip2john.py").write_text(FAKE_TOOL, encoding="utf-8")
        (self.tools / "pdf2john.pl").write_text(
            "#!/usr/bin/env perl\nprint \"fake:$ARGV[-1]\\n\";\n",
            encoding="utf-8",
        )

    def tearDown(self) -> None:
        self.temporary.cleanup()

    def make_zip(self, name: str, entries: dict[str, str]) -> Path:
        path = self.root / name
        with zipfile.ZipFile(path, "w") as archive:
            for entry_name, content in entries.items():
                archive.writestr(entry_name, content)
        return path

    def test_pdf_magic_overrides_extension(self) -> None:
        path = self.root / "sample.bin"
        path.write_bytes(b"%PDF-1.7\n")
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "pdf")
        self.assertEqual(detection.confidence, "magic")

    def test_office_zip_is_detected(self) -> None:
        path = self.make_zip(
            "sample.zip",
            {
                "[Content_Types].xml": "<Types/>",
                "word/document.xml": "<document/>",
            },
        )
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "office")

    def test_iwork_zip_is_detected(self) -> None:
        path = self.make_zip(
            "sample.zip",
            {"Index/Document.iwa": "x", "Metadata/DocumentIdentifier": "x"},
        )
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "iwork")

    def test_generic_zip_is_detected(self) -> None:
        path = self.make_zip("sample.zip", {"data.txt": "x"})
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "zip")

    def test_ambiguous_json_requires_profile(self) -> None:
        path = self.root / "wallet.json"
        path.write_text("{}", encoding="utf-8")
        with self.assertRaises(auto2john.AmbiguousFormat) as caught:
            auto2john.detect_profile(path)
        self.assertIn("ethereum", caught.exception.candidates)

    def test_ethereum_json_is_detected(self) -> None:
        path = self.root / "wallet.json"
        path.write_text(
            '{"crypto":{"cipher":"aes-128-ctr","kdf":"scrypt"}}',
            encoding="utf-8",
        )
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "ethereum")

    def test_bitcoin_bdb_is_detected(self) -> None:
        path = self.root / "wallet.dat"
        path.write_bytes(b"\x00\x06\x15\x61" + b"\x00" * 64)
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "bitcoin")

    def test_keepass_magic_is_detected(self) -> None:
        path = self.root / "vault.bin"
        path.write_bytes(b"\x03\xd9\xa2\x9a" + b"\x00" * 64)
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "keepass")

    def test_pem_private_key_uses_ssh_profile(self) -> None:
        path = self.root / "id.pem"
        path.write_text(
            "-----BEGIN OPENSSH PRIVATE KEY-----\n",
            encoding="utf-8",
        )
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "ssh")

    def test_pem_certificate_uses_pem_profile(self) -> None:
        path = self.root / "cert.pem"
        path.write_text(
            "-----BEGIN CERTIFICATE-----\n",
            encoding="utf-8",
        )
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "pem")

    def test_pcap_magic_is_detected(self) -> None:
        path = self.root / "capture.bin"
        path.write_bytes(b"\xd4\xc3\xb2\xa1" + b"\x00" * 64)
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "pcap")

    def test_mozilla_profile_directory_is_detected(self) -> None:
        profile = self.root / "mozilla"
        profile.mkdir()
        (profile / "prefs.js").write_text("// prefs", encoding="utf-8")
        detection = auto2john.detect_profile(profile)
        self.assertEqual(detection.profile.key, "mozilla")

    def test_profile_override(self) -> None:
        path = self.root / "unknown.bin"
        path.write_bytes(b"not a known format")
        detection = auto2john.detect_profile(path, "zip")
        self.assertEqual(detection.profile.key, "zip")
        self.assertEqual(detection.confidence, "override")

    def test_extension_is_case_insensitive(self) -> None:
        path = self.make_zip("SAMPLE.ZIP", {"data.txt": "x"})
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "zip")

    def test_bitlocker_command_uses_input_flag(self) -> None:
        path = self.root / "volume.img"
        path.write_bytes(b"\x00\x00\x00-FVE-FS-" + b"\x00" * 64)
        detection = auto2john.detect_profile(path)
        self.assertEqual(detection.profile.key, "bitlocker")
        tool = auto2john.ResolvedTool(
            Path("/tmp/bitlocker2john.py"),
            ("python", "/tmp/bitlocker2john.py"),
            (),
        )
        command = auto2john.build_command(tool, detection.profile, path)
        self.assertEqual(command[-2:], ("-i", str(path)))

    def test_convert_writes_named_output(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        output = self.root / "hashes"
        with redirect_stdout(io.StringIO()):
            code = auto2john.main(
                [
                    str(path),
                    "--tool-dir",
                    str(self.tools),
                    "--out-dir",
                    str(output),
                ]
            )
        self.assertEqual(code, 0)
        result = output / "secret.hash"
        self.assertTrue(result.is_file())
        self.assertIn("fake:", result.read_text(encoding="utf-8"))
        if os.name != "nt":
            self.assertEqual(stat.S_IMODE(result.stat().st_mode), 0o600)

    def test_convert_refuses_to_overwrite(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        output = self.root / "hashes"
        arguments = [
            str(path),
            "--tool-dir",
            str(self.tools),
            "--out-dir",
            str(output),
        ]
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(auto2john.main(arguments), 0)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(auto2john.main(arguments), 2)
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(auto2john.main(arguments + ["--force"]), 0)

    def test_dry_run_does_not_write(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        output = self.root / "hashes"
        with redirect_stdout(io.StringIO()):
            code = auto2john.main(
                [
                    str(path),
                    "--tool-dir",
                    str(self.tools),
                    "--out-dir",
                    str(output),
                    "--dry-run",
                    "--json",
                ]
            )
        self.assertEqual(code, 0)
        self.assertFalse((output / "secret.hash").exists())

    def test_nonpositive_timeout_is_rejected(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        stream = io.StringIO()
        with redirect_stdout(stream), redirect_stderr(stream):
            code = auto2john.main(
                [
                    str(path),
                    "--tool-dir",
                    str(self.tools),
                    "--timeout",
                    "0",
                ]
            )
        self.assertEqual(code, 2)
        self.assertIn("timeout", stream.getvalue())

    def test_explicit_output_and_tool_args(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        output = self.root / "custom.hash"
        with redirect_stdout(io.StringIO()):
            code = auto2john.main(
                [
                    str(path),
                    "--tool-dir",
                    str(self.tools),
                    "--out",
                    str(output),
                    "--tool-arg=--extra",
                ]
            )
        self.assertEqual(code, 0)
        self.assertTrue(output.is_file())

    def test_output_conflict_is_rejected(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            code = auto2john.main(
                [
                    str(path),
                    "--out",
                    str(self.root / "one.hash"),
                    "--out-dir",
                    str(self.root / "hashes"),
                ]
            )
        self.assertEqual(code, 2)

    def test_detect_only_json(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = auto2john.main([str(path), "--detect-only", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        self.assertEqual(payload["detection"]["profile"], "zip")

    def test_list_json(self) -> None:
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = auto2john.main(["--list", "--json"])
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        keys = {row["key"] for row in payload["profiles"]}
        self.assertIn("zip", keys)
        self.assertIn("mozilla", keys)

    def test_list_tools_json(self) -> None:
        stream = io.StringIO()
        with redirect_stdout(stream):
            code = auto2john.main(
                ["--list-tools", "--json", "--tool-dir", str(self.tools)]
            )
        self.assertEqual(code, 0)
        payload = json.loads(stream.getvalue())
        zip_row = next(row for row in payload["tools"] if row["profile"] == "zip")
        self.assertTrue(zip_row["found"])

    def test_missing_tool_returns_error(self) -> None:
        path = self.make_zip("secret.zip", {"data.txt": "x"})
        stream = io.StringIO()
        with redirect_stdout(stream), redirect_stderr(stream):
            code = auto2john.main([str(path), "--tool-dir", str(self.root / "none")])
        self.assertEqual(code, 2)
        self.assertIn("was not found", stream.getvalue())


if __name__ == "__main__":
    unittest.main()
