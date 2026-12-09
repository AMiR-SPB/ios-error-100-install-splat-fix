# Fix iPhone Error 100 / 0x06A6 `install_splat` without losing data

[![tests](https://github.com/AMiR-SPB/ios-error-100-install-splat-fix/actions/workflows/test.yml/badge.svg)](https://github.com/AMiR-SPB/ios-error-100-install-splat-fix/actions/workflows/test.yml)
![platforms](https://img.shields.io/badge/platform-Windows%20%7C%20macOS%20%7C%20Linux-blue)
![python](https://img.shields.io/badge/python-3.10%2B-informational)
![license](https://img.shields.io/badge/license-MIT-green)
![lang](https://img.shields.io/badge/docs-English%20%7C%20%D9%81%D8%A7%D8%B1%D8%B3%DB%8C-orange)

**English** | [فارسی](README.fa.md)

Your iPhone or iPad was updating with **keep data** (Finder, iTunes, Apple Devices, 3uTools…), the update failed at about 90–95 %, and now the device is stuck in Recovery Mode or on the Apple logo. Each retry fails at the same point with **Error 100**. If you have no backup, this guide may get the device booting again **with all user data still there**.

> ⚠️ **Experimental, no guarantee. You use it at your own risk.** The method is based on community reports and one tested case (listed below). Read [Is this your problem?](#1-is-this-your-problem) first. If your log shows a different error, this fix will not help you.

---

## ⚡ Quick start (Windows, about 15 minutes)

1. Install [Python 3](https://python.org) (tick **Add python.exe to PATH**) and [3uTools](https://www.3u.com).
2. Download this repo (**Code → Download ZIP**) and the IPSW for your device and target iOS from [ipsw.me](https://ipsw.me).
3. **Drag the `.ipsw` onto `patch_ipsw.cmd`.** It creates `…_mod.ipsw` with the fix applied.
4. 3uTools → **Smart Flash → Import Local Firmware → `…_mod.ipsw` → Keep → Flash**.
5. On the phone: **Swipe up to recover** → passcode → wait 1–3 h → **back up**.

Full guide: [docs/en/windows.md](docs/en/windows.md)

## How it fails

When an upgrade restore runs, the device first estimates how much free space it needs (`space_checks`). The estimate is based on `MinimumSystemPartition` from the IPSW's `BuildManifest.plist`. On a nearly full device the estimate passes by only a few hundred MB. As a result, the device **does not purge purgeable data (caches)**. A few steps later, the device tries to reserve about 6 GB for the Cryptex (`os.dmg`), runs out of space, and aborts:

```
Transfer: Failed preallocation of 6318718976 bytes for /mnt9/cryptex1/current/os.dmg
Transfer: Failed preallocation due to space. No hope in this succeeding, bailing.
CHECKPOINT FAILURE:(FAILURE:100) [0x06A6] install_splat [0]D(failed to install splat)
```

## The fix

The fix raises `MinimumSystemPartition` **only in the Upgrade (`Update`) build identity** of the IPSW. The space estimate then exceeds the free space, so the check fails. The device purges caches, and after that the Cryptex fits. The Erase identity is never touched, and the restore stays a normal **keep-data update**.

Changing this value does not break Apple's signature. That part of `BuildManifest.plist` is not covered by the personalised TSS signature. The device reads the value from the build identity that the computer sends to it.

---

## 1. Is this your problem?

All of the following must be true:

- You were **updating** (keep data), not restoring/erasing.
- The device had **little free storage** (for example 248 GB used of 256 GB).
- The restore log contains **`install_splat`** together with **`Failed preallocation due to space`**, or at least `FAILURE:100 … install_splat`.
- Retrying with a good cable, another port, another PC or another network fails **at the same step**.

How to get the log and read it → [docs/en/diagnose.md](docs/en/diagnose.md)

```mermaid
flowchart TD
    A[Update with keep data failed at ~94%] --> B{Log shows install_splat +<br/>Failed preallocation due to space?}
    B -- No --> X[Different problem.<br/>See FAQ / diagnose.md]
    B -- Yes --> C[Get the same or newer, still-signed IPSW]
    C --> D[Raise MinimumSystemPartition +1387<br/>in the Upgrade identity only]
    D --> E{Platform}
    E -- Windows --> F[3uTools: Import fw_mod.ipsw → Keep → Flash]
    E -- macOS / Linux --> G[idevicerestore --variant Customer Upgrade Install]
    F --> H[install_splat result=0 → Restore Finished]
    G --> H
    H --> I[Swipe up to recover → passcode → Data Recovery 1–3 h]
    I --> J[Phone boots → BACK UP NOW]
```

## 2. Choose your platform

| Platform | Tool | Guide | Status |
|---|---|---|---|
| **Windows** | 3uTools + this script (or 7-Zip) | [docs/en/windows.md](docs/en/windows.md) | ✅ Tested by the repo author (iPhone 14 Pro Max) |
| **macOS** | `idevicerestore` | [docs/en/macos.md](docs/en/macos.md) | ✅ Most community reports |
| **Linux** | `idevicerestore` (built from source) | [docs/en/linux.md](docs/en/linux.md) | ⚠️ Same tool as macOS; less community testing |
| **Any, no script** | 7-Zip / text editor / PlistBuddy / ProperTree | [docs/en/manual.md](docs/en/manual.md) | ✅ Same result as the script |

Problems or questions? → **[FAQ & troubleshooting](docs/en/faq.md)**

## 3. The tools

| File | What it does |
|---|---|
| [`patch_msp.py`](patch_msp.py) | Shows, patches or suggests the value (`show` / `patch` / `suggest`). |
| [`patch_ipsw.cmd`](patch_ipsw.cmd) | Windows: drag & drop an `.ipsw` onto it → `_mod.ipsw` with +1387. |
| [`redact_log.py`](redact_log.py) | Removes serial, ECID, UDID, e-mails and user names from a log **before you share it**. |

[`patch_msp.py`](patch_msp.py) runs on Windows, macOS and Linux. It needs Python 3.10+ and uses only the standard library.

```bash
python3 patch_msp.py show    fw.ipsw                 # list build identities
python3 patch_msp.py patch   fw.ipsw --add 1387      # writes fw_mod.ipsw (for 3uTools)
python3 patch_msp.py patch   extracted_folder/       # patches in place (for idevicerestore)
python3 patch_msp.py suggest restore.log             # suggests a value from your log
```

The script refuses to change anything except identities whose `Variant` contains `Upgrade` **and** whose `RestoreBehavior` is `Update`. If an IPSW covers several boards, you must pass `--device-class` (for example `d74ap`).

**Which value?** Almost every successful report used **current value + 1387**. If your log contains the line `SpaceNeededForRestore: X MB ContainerFreeSpace: Y MB`, `suggest` calculates a value that puts the estimate about 1.2 GB above your free space.

## 4. After the restore finishes

- The device shows a white screen with **“Swipe up to recover”**. Swipe up and enter your **passcode** carefully.
- **“Attempting Data Recovery”** can take **1–3 hours**, and the device may reboot by itself once or twice. This is normal. **Keep the device connected and do not touch it.**
- When the device boots: **make a full backup right away** (iCloud or computer), then keep **at least 20 GB free**.

## Safety rules

- ❌ Never choose **Erase / Restore / Secure erase**, and never pass `-e` to idevicerestore.
- ✅ Make sure the log says `Customer Upgrade Install (IPSW)` / `Keep User Data` / `This restore will update the device without erasing user data`.
- ✅ Keep the original IPSW unchanged. Work only on a copy.
- ❌ Do not post your raw logs in public. They contain your **serial number and ECID**.
- ⚠️ The fix works by making iOS run its **built-in low-space cleanup**. That cleanup clears caches and logs, and it *may* also purge locally cached photo/mail data or offload apps. Usually it only removes data iOS marks as purgeable, and every report so far says nothing important was lost. Still, nobody can promise that.

## Reported results

These are community reports (not independently verified), plus the author's own case:

| Device | Update | `MinimumSystemPartition` | Tool | Source |
|---|---|---|---|---|
| iPhone 14 Pro Max (256 GB, ~8 GB free) | 18.6 → 27.2.1 | 8914 → 10301 (+1387) | Windows, 3uTools | ✅ **this repo's author: confirmed, all data intact** |
| iPhone 12 | → beta | 8691 → 10078 (+1387) | macOS, idevicerestore | Reddit guide author |
| iPhone 13 mini | 26.5.2 → 27.0.1 | 8569 → 9956 (+1387) | idevicerestore | Reddit |
| iPhone 13 | 26.6.1 → 27.0.1 | 8572 → 10400 (+1828) | macOS, idevicerestore | idevicerestore issue #734 |
| iPhone 11 | → 27.2 | 8334 → 9721 (+1387) | — | Reddit |
| iPhone 16 / 16 Plus | 26.6.2 / 27.0.1 → 27.2.x | 9289 → 10676 (+1387) | idevicerestore | Reddit |
| iPhone 16 Pro | — | +1387 | — | Reddit |

One user with an iPhone 14 Pro reported that the method did not work for them, without details. Results can vary.

## Help others

Did it work, or not? **[Report your result](../../issues/new?template=result.yml)** (run `redact_log.py` first). Each report makes the results table more reliable for the next person.

## Related projects (same root cause, different approach)

| Project | Approach | Platform | Status |
|---|---|---|---|
| [3SENN/iphone-stuck-in-recovery-full-storage](https://github.com/3SENN/iphone-stuck-in-recovery-full-storage) | Patches **idevicerestore** to declare a larger `Cryptex1,SystemOSSize` (`IDEVICERESTORE_CRYPTEX_SIZE_MIB=…`), and includes a value calculator | macOS (Linux should work) | Tested by the author on an iPhone 15 Pro, iOS 27.0.1 |
| [SalmanTSP/SRecovery](https://github.com/SalmanTSP/SRecovery) · [website](https://salmantsp.github.io/SRecovery/error-100.html) | Windows GUI around the 3SENN patch, with log diagnostics, firmware download and checks | Windows 10/11 | Preview. One CLI case reported (iPhone 11, 27.2.1); the GUI is not yet validated on a real device |

**Which one should I use?** All of them work the same way: they make the device's space check fail so that iOS cleans up first. This repo changes **`MinimumSystemPartition` in the IPSW**, so it needs **no patched tools**: stock 3uTools on Windows or stock idevicerestore is enough. The 3SENN method changes the **declared Cryptex size** inside a patched idevicerestore. If one method does not work for you, the other is a reasonable second try.

## Credits

- **u/CursumPerficioX** on r/applehelp — original guide: *“[GUIDE] Fixed iPhone Error 100 / 06A6 install_splat without losing data”*
- Commenter on [libimobiledevice/idevicerestore#734](https://github.com/libimobiledevice/idevicerestore/issues/734) — analysis of the `space_checks` formula
- The [libimobiledevice](https://libimobiledevice.org) project — `idevicerestore`

This repository contains no Apple firmware and no 3uTools binaries. Download the IPSW for your device yourself, from [ipsw.me](https://ipsw.me) for example.

## License

[MIT](LICENSE). Provided **as is**, without warranty of any kind. The authors are not responsible for any data loss or damage.
