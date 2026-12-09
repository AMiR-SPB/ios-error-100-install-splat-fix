#!/usr/bin/env python3
"""
patch_msp.py — raise MinimumSystemPartition in the *Upgrade* build identity of an
iPhone/iPad IPSW so the device's pre-install space check fails and the restore
ramdisk purges caches before installing the Cryptex (fixes Error 100 / 0x06A6
install_splat "Failed preallocation due to space" while keeping user data).

Works on Windows, macOS and Linux. Python 3.10+ standard library only.

Usage
-----
  # Inspect (works on a .ipsw file, an extracted folder, or a BuildManifest.plist)
  python3 patch_msp.py show  <IPSW | DIR | BuildManifest.plist>

  # Patch an extracted folder in place (for idevicerestore)
  python3 patch_msp.py patch <DIR> --add 1387 [--device-class d74ap]

  # Patch a .ipsw and write a new .ipsw next to it (for 3uTools / Windows)
  python3 patch_msp.py patch <file.ipsw> --add 1387 [--device-class d74ap] [-o out.ipsw]

  # Suggest a value from a restore log that contains the device space check
  python3 patch_msp.py suggest <restore.log>

Only identities whose Info.Variant contains "Upgrade" AND whose
Info.RestoreBehavior == "Update" are ever modified. Erase identities are never touched.
"""
from __future__ import annotations

import argparse
import math
import os
import plistlib
import re
import shutil
import sys
import zipfile
from pathlib import Path

MANIFEST = "BuildManifest.plist"
DEFAULT_ADD = 1387  # value used by most successful reports
MARGIN_MB = 1200    # target: estimated need ~1.2 GB above free space


# ----------------------------------------------------------------- helpers
def die(msg: str, code: int = 1):
    print(f"ERROR: {msg}", file=sys.stderr)
    sys.exit(code)


def load_manifest(target: Path):
    """Return (manifest_dict, kind) where kind is 'ipsw', 'dir' or 'plist'."""
    if target.is_dir():
        p = target / MANIFEST
        if not p.is_file():
            die(f"{p} not found. Is this an extracted IPSW folder?")
        return plistlib.loads(p.read_bytes()), "dir"
    if target.is_file() and target.name.endswith(".plist"):
        return plistlib.loads(target.read_bytes()), "plist"
    if target.is_file() and zipfile.is_zipfile(target):
        with zipfile.ZipFile(target) as z:
            try:
                return plistlib.loads(z.read(MANIFEST)), "ipsw"
            except KeyError:
                die(f"{MANIFEST} not found inside {target}")
    die(f"{target} is not an IPSW, an extracted IPSW folder, or a plist")


def identities(data):
    out = []
    for i, ident in enumerate(data.get("BuildIdentities", [])):
        info = ident.get("Info", {})
        out.append((i, info.get("DeviceClass"), info.get("Variant"),
                    info.get("RestoreBehavior"), info.get("MinimumSystemPartition")))
    return out


def is_upgrade(variant, behavior) -> bool:
    return bool(variant) and "Upgrade" in variant and behavior == "Update"


def print_table(data):
    print(f"ProductVersion : {data.get('ProductVersion')}  ({data.get('ProductBuildVersion')})")
    print(f"ProductTypes   : {', '.join(data.get('SupportedProductTypes', []))}\n")
    print(f"{'#':>3}  {'DeviceClass':<12} {'RestoreBehavior':<16} {'MinSysPart':>10}  Variant")
    for i, dc, var, rb, msp in identities(data):
        mark = "  <- upgrade" if is_upgrade(var, rb) else ""
        print(f"{i:>3}  {str(dc):<12} {str(rb):<16} {str(msp):>10}  {var}{mark}")


def pick_targets(data, device_class):
    t = [x for x in identities(data) if is_upgrade(x[2], x[3])]
    if device_class:
        t = [x for x in t if x[1] == device_class]
    classes = sorted({x[1] for x in t})
    if not t:
        die("No matching Upgrade/Update identity found. Run 'show' and check --device-class.")
    if len(classes) > 1:
        if sys.stdin.isatty():
            print("This IPSW supports several boards:")
            for n, c in enumerate(classes, 1):
                print(f"  {n}) {c}")
            ans = input("Which board is your device? (number or name, see docs/en/faq.md): ").strip()
            pick = classes[int(ans) - 1] if ans.isdigit() and 0 < int(ans) <= len(classes) else ans
            if pick not in classes:
                die(f"Unknown board {pick!r}.")
            t = [x for x in t if x[1] == pick]
        else:
            die("This IPSW supports several boards: " + ", ".join(classes) +
                "\nRe-run with --device-class <one of them> (see docs for how to find yours).")
    return [x[0] for x in t]


def apply_patch(data, idxs, add, value):
    for i in idxs:
        info = data["BuildIdentities"][i]["Info"]
        old = info.get("MinimumSystemPartition")
        if not isinstance(old, int):
            die(f"Identity [{i}] has no integer MinimumSystemPartition (got {old!r}).")
        new = value if value is not None else old + add
        if new <= old:
            die(f"New value {new} must be larger than the current value {old}.")
        info["MinimumSystemPartition"] = new
        print(f"[{i}] {info.get('DeviceClass')} {info.get('Variant')}: "
              f"MinimumSystemPartition {old} -> {new}")


def dump(data) -> bytes:
    return plistlib.dumps(data, fmt=plistlib.FMT_XML, sort_keys=False)


def repack_ipsw(src: Path, dst: Path, manifest_bytes: bytes):
    """Copy every member to a new zip (stored, zip64), replacing BuildManifest.plist.
    IPSW payloads are already compressed/encrypted, so storing costs little space
    and is much faster than recompressing."""
    total = sum(i.file_size for i in zipfile.ZipFile(src).infolist())
    done = 0
    with zipfile.ZipFile(src) as zin, \
         zipfile.ZipFile(dst, "w", compression=zipfile.ZIP_STORED, allowZip64=True) as zout:
        for info in zin.infolist():
            zi = zipfile.ZipInfo(info.filename, date_time=info.date_time)
            zi.external_attr = info.external_attr
            zi.compress_type = zipfile.ZIP_STORED
            if info.filename == MANIFEST:
                zout.writestr(zi, manifest_bytes)
            elif info.is_dir():
                zout.writestr(zi, b"")
            else:
                with zin.open(info) as fi, zout.open(zi, "w", force_zip64=True) as fo:
                    shutil.copyfileobj(fi, fo, 8 * 1024 * 1024)
            done += info.file_size
            pct = 100 * done / total if total else 100
            print(f"\r  repacking... {pct:5.1f}%", end="", flush=True)
    print()


# ----------------------------------------------------------------- commands
def cmd_show(a):
    data, _ = load_manifest(Path(a.target))
    print_table(data)


def cmd_patch(a):
    target = Path(a.target)
    if a.value is None and a.add is None:
        a.add = DEFAULT_ADD
    data, kind = load_manifest(target)
    idxs = pick_targets(data, a.device_class)
    apply_patch(data, idxs, a.add or 0, a.value)
    new_bytes = dump(data)

    if kind == "dir":
        p = target / MANIFEST
        bak = target / (MANIFEST + ".orig")
        if not bak.exists():
            shutil.copy2(p, bak)
            print(f"Backup: {bak}")
        p.write_bytes(new_bytes)
        print(f"Patched: {p}")
    elif kind == "plist":
        bak = target.with_name(target.name + ".orig")
        if not bak.exists():
            shutil.copy2(target, bak)
            print(f"Backup: {bak}")
        target.write_bytes(new_bytes)
        print(f"Patched: {target}")
    else:  # ipsw
        out = Path(a.output) if a.output else target.with_name(target.stem + "_mod.ipsw")
        if out.resolve() == target.resolve():
            die("Output must be a different file from the original IPSW.")
        need = target.stat().st_size * 1.1
        free = shutil.disk_usage(out.parent if out.parent.exists() else Path.cwd()).free
        if free < need:
            die(f"Not enough disk space for {out} (need ~{need/1e9:.1f} GB, have {free/1e9:.1f} GB).")
        print(f"Writing {out} (this copies the whole IPSW, a few minutes)...")
        repack_ipsw(target, out, new_bytes)
        # verify
        check, _ = load_manifest(out)
        for i in idxs:
            got = check["BuildIdentities"][i]["Info"]["MinimumSystemPartition"]
            print(f"Verified [{i}] in new IPSW: MinimumSystemPartition = {got}")
        print(f"Done. Use this file: {out}")

    print("\nUpgrade identity patched; Erase identities untouched.")
    print("Restore with KEEP DATA / UPDATE only. Never use erase mode.")


def cmd_suggest(a):
    text = Path(a.log).read_text(errors="ignore")
    m = re.findall(r"SpaceNeededForRestore:\s*(\d+)\s*MB\s*ContainerFreeSpace:\s*(\d+)\s*MB", text)
    msp = re.findall(r"MinimumSystemPartition\s*=>.*?\{value = \+?(\d+)", text)
    pre = re.search(r"Failed preallocation of (\d+) bytes", text)
    if pre:
        print(f"Found: Failed preallocation of {int(pre.group(1))/1048576:.0f} MB (this is the error this fix targets)")
    if not m:
        print("No 'SpaceNeededForRestore ... ContainerFreeSpace' line found in this log.")
        print(f"Use the community default: current value + {DEFAULT_ADD}.")
        return
    needed, free = map(int, m[-1])
    print(f"SpaceNeededForRestore = {needed} MB, ContainerFreeSpace = {free} MB "
          f"(check passed with only {free - needed} MB to spare)")
    add = math.ceil((free - needed + MARGIN_MB) / 1.05)
    add = max(add, DEFAULT_ADD)
    if msp:
        cur = int(msp[-1])
        print(f"Current MinimumSystemPartition = {cur}")
        print(f"Suggested new value            = {cur + add}  (= {cur} + {add})")
    else:
        print(f"Suggested increase: +{add}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("show", help="list build identities")
    s.add_argument("target")
    s.set_defaults(func=cmd_show)

    p = sub.add_parser("patch", help="raise MinimumSystemPartition in the Upgrade identity")
    p.add_argument("target", help=".ipsw file, extracted IPSW folder, or BuildManifest.plist")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--add", type=int, help=f"amount to add (default {DEFAULT_ADD})")
    g.add_argument("--value", type=int, help="absolute new value")
    p.add_argument("--device-class", help="board config, e.g. d74ap (needed if the IPSW covers several boards)")
    p.add_argument("-o", "--output", help="output .ipsw path (only when target is a .ipsw)")
    p.set_defaults(func=cmd_patch)

    q = sub.add_parser("suggest", help="suggest a value from a restore log")
    q.add_argument("log")
    q.set_defaults(func=cmd_suggest)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()
