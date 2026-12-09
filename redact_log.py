#!/usr/bin/env python3
"""
redact_log.py — remove personal identifiers from an iPhone restore log before you share it.

Masks: serial numbers (SRNM:[...], SerialNumber), ECID (hex and decimal), UDID,
IMEI/MEID, Apple ID e-mails, Windows user names in paths, nonces.

Usage:  python3 redact_log.py restore.log            -> writes restore.redacted.log
        python3 redact_log.py restore.log -o out.txt
Always skim the output yourself before posting it.
"""
from __future__ import annotations

import argparse
import re
from pathlib import Path

RULES = [
    (r"SRNM:\[[^\]]*\]", "SRNM:[REDACTED]"),
    (r"(?i)(serial\s*(?:number)?\s*[:=]\s*)[A-Z0-9]{8,14}", r"\1REDACTED"),
    (r"(?i)(ECID[\s:=_]*)(0x)?[0-9a-f]{6,16}\b", r"\1REDACTED"),
    (r"(?i)(ECID[\s:=_]*)(0x)?[0-9a-f]{6,16}(?=_)", r"\1REDACTED"),
    (r"(?i)(apecid=)\d+", r"\1REDACTED"),
    (r"(?i)(UniqueChipID[^0-9a-fx]{0,20})(0x)?[0-9a-f]{6,}", r"\1REDACTED"),
    (r"(?i)\b[0-9a-f]{8}-[0-9a-f]{16}\b", "UDID-REDACTED"),          # new-style UDID
    (r"(?i)\b[0-9a-f]{40}\b", "HEX40-REDACTED"),                     # old UDID / nonces
    (r"(?i)(IMEI\d?\s*[:=]\s*)\d{14,16}", r"\1REDACTED"),
    (r"(?i)(MEID\s*[:=]\s*)[0-9a-f]{14}", r"\1REDACTED"),
    (r"(?i)(nonce[^:=\n]{0,20}[:=]\s*<?)[0-9a-f ]{16,}", r"\1REDACTED"),
    (r"[\w.+-]+@[\w-]+\.[\w.]+", "EMAIL-REDACTED"),
    (r"(?i)(C:\\{1,2}Users\\{1,2})[^\\\n]+?(?=\\)", r"\1USER"),
    (r"(/Users/|/home/)[^/\s]+", r"\1USER"),
]


def redact(text: str) -> tuple[str, int]:
    total = 0
    for pat, rep in RULES:
        text, n = re.subn(pat, rep, text)
        total += n
    return text, total


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("-o", "--output")
    a = ap.parse_args()
    src = Path(a.log)
    out = Path(a.output) if a.output else src.with_name(src.stem + ".redacted" + src.suffix)
    text, n = redact(src.read_text(errors="replace"))
    out.write_text(text)
    print(f"Masked {n} item(s). Written to: {out}")
    print("Please skim the file yourself before sharing it.")


if __name__ == "__main__":
    main()
