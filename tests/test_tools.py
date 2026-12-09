import os
import plistlib
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATCH = ROOT / "patch_msp.py"
REDACT = ROOT / "redact_log.py"


def manifest(boards=("d74ap",), msp=8914):
    ids = []
    for b in boards:
        ids.append({"Info": {"DeviceClass": b, "Variant": "Customer Erase Install (IPSW)",
                             "RestoreBehavior": "Erase", "MinimumSystemPartition": msp}})
        ids.append({"Info": {"DeviceClass": b, "Variant": "Customer Upgrade Install (IPSW)",
                             "RestoreBehavior": "Update", "MinimumSystemPartition": msp}})
    return {"ProductVersion": "27.2.1", "ProductBuildVersion": "24B156",
            "SupportedProductTypes": ["iPhone15,3"], "BuildIdentities": ids}


def run(*args):
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True,
                          stdin=subprocess.DEVNULL)


def msps(data):
    return [(i["Info"]["RestoreBehavior"], i["Info"]["MinimumSystemPartition"]) for i in data["BuildIdentities"]]


class PatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def make_ipsw(self, data):
        p = self.tmp / "fw.ipsw"
        with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("BuildManifest.plist", plistlib.dumps(data))
            z.writestr("Firmware/", b"")
            z.writestr("Firmware/x.img4", os.urandom(50000))
            z.writestr("os.dmg", os.urandom(200000))
        return p

    def test_ipsw_repack_only_upgrade_changed(self):
        src = self.make_ipsw(manifest())
        r = run(PATCH, "patch", src)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = self.tmp / "fw_mod.ipsw"
        with zipfile.ZipFile(out) as z, zipfile.ZipFile(src) as o:
            self.assertEqual(msps(plistlib.loads(z.read("BuildManifest.plist"))),
                             [("Erase", 8914), ("Update", 8914 + 1387)])
            for n in o.namelist():
                if n != "BuildManifest.plist":
                    self.assertEqual(o.read(n), z.read(n), n)

    def test_dir_and_value(self):
        d = self.tmp / "ex"; d.mkdir()
        (d / "BuildManifest.plist").write_bytes(plistlib.dumps(manifest()))
        r = run(PATCH, "patch", d, "--value", "10301")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertEqual(msps(plistlib.loads((d / "BuildManifest.plist").read_bytes())),
                         [("Erase", 8914), ("Update", 10301)])
        self.assertTrue((d / "BuildManifest.plist.orig").exists())

    def test_multi_board_requires_choice(self):
        d = self.tmp / "ex"; d.mkdir()
        (d / "BuildManifest.plist").write_bytes(plistlib.dumps(manifest(("d73ap", "d74ap"))))
        self.assertNotEqual(run(PATCH, "patch", d).returncode, 0)
        r = run(PATCH, "patch", d, "--device-class", "d74ap")
        self.assertEqual(r.returncode, 0, r.stderr)
        got = msps(plistlib.loads((d / "BuildManifest.plist").read_bytes()))
        self.assertEqual(got, [("Erase", 8914), ("Update", 8914), ("Erase", 8914), ("Update", 10301)])

    def test_refuses_smaller_value(self):
        d = self.tmp / "ex"; d.mkdir()
        (d / "BuildManifest.plist").write_bytes(plistlib.dumps(manifest()))
        self.assertNotEqual(run(PATCH, "patch", d, "--value", "100").returncode, 0)

    def test_suggest(self):
        log = self.tmp / "r.log"
        log.write_text("MinimumSystemPartition => <CFNumber 0x1 [0x2]>{value = +8914, type = x}\n"
                       "SpaceNeededForRestore: 6321 MB ContainerFreeSpace: 6716 MBSufficient\n"
                       "Transfer: Failed preallocation of 6318718976 bytes for x\n")
        r = run(PATCH, "suggest", log)
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("10434", r.stdout)


class RedactTests(unittest.TestCase):
    def test_redact(self):
        tmp = Path(tempfile.mkdtemp())
        log = tmp / "a.log"
        log.write_text("ECID:000A1B2C3D4E5F60_IBFL SRNM:[ABCD1234EFGH] ECID: 0xD4E5F60 "
                       "x-intnt-apecid=1234567890123456 C:\\Users\\Some Name\\AppData me@example.com\n")
        r = run(REDACT, log)
        self.assertEqual(r.returncode, 0, r.stderr)
        out = (tmp / "a.redacted.log").read_text()
        for secret in ("A1B2C3D4E5F60", "ABCD1234EFGH", "D4E5F60", "1234567890123456", "Some Name", "me@example.com"):
            self.assertNotIn(secret, out)


if __name__ == "__main__":
    unittest.main()
