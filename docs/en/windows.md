# Windows guide (3uTools)

[← Back to README](../../README.md) · [فارسی](../fa/windows.md)

✅ Tested: iPhone 14 Pro Max (`d74ap`), iOS 18.6 → 27.2.1, 256 GB with about 8 GB free, 3uTools 9.x on Windows 11. All data was kept.

## What you need

- The **exact** IPSW for your device and the target iOS version (from [ipsw.me](https://ipsw.me) or Apple). It must be the same version or newer than the one you were updating to. Downgrades are not possible with keep data.
- **3uTools** (it drives Apple's own restore engine).
- **Python 3**: during installation, tick **“Add python.exe to PATH”**.
- About **2× the IPSW size** in free disk space.
- An original, good-quality cable plugged directly into the PC (no hub).

## Step 1: Put the files in one folder

For example `E:\iphone\` with:
- `fw.ipsw`: your IPSW, renamed for convenience
- `patch_msp.py`: from this repository

## Step 2: Check the build identities

Open **Command Prompt** (not the Python window):
```bat
cd /d E:\iphone
python patch_msp.py show fw.ipsw
```
You should see something like:
```
  0  d74ap        Erase                  8914  Customer Erase Install (IPSW)
  1  d74ap        Update                 8914  Customer Upgrade Install (IPSW)  <- upgrade
```
If more than one board appears, find yours: 3uTools shows the *Model Identifier* (for example `iPhone15,3`). The board config (for example `d74ap`) is printed in the 3uTools flash log as `boardConfig=…`.

## Step 3: Create the patched IPSW

### Easiest: drag & drop
Drag `fw.ipsw` onto **`patch_ipsw.cmd`** (from this repo, kept next to `patch_msp.py`). It shows the identities, asks for your board if needed, and writes `fw_mod.ipsw` with +1387. Then go to step 4.

### Option A: the script (recommended)
```bat
python patch_msp.py patch fw.ipsw --add 1387 --device-class d74ap
```
This writes `fw_mod.ipsw` and verifies the new value inside it. The original file is not changed.

### Option B: by hand with 7-Zip (the method the author actually used)

No Python at all? Edit the file in Notepad++ instead → [manual.md](manual.md).
1. Copy `fw.ipsw` to `fw_mod.ipsw`.
2. Right-click `fw_mod.ipsw` → 7-Zip → **Open archive**, then drag `BuildManifest.plist` out into `E:\iphone`.
3. `python patch_msp.py patch BuildManifest.plist --add 1387 --device-class d74ap`
4. Open `fw_mod.ipsw` in 7-Zip again and drag the patched `BuildManifest.plist` **into the root** of the archive. Confirm the replacement. Do **not** drag the `.orig` backup.
5. Check the result: extract `BuildManifest.plist` from `fw_mod.ipsw` into a new folder `check\` and run `python patch_msp.py show check`. The Upgrade row must show the new value.

> The archive must stay a **ZIP** (`.ipsw`). Never re-save it as `.7z`.

## Step 4: Flash with 3uTools

1. Close **iTunes / Apple Devices** completely. Only one tool may talk to the phone at a time.
2. Connect the device (in Recovery Mode) and open 3uTools → **Smart Flash** tab.
3. If the original IPSW is in the firmware list, **delete it from the list**, so that only the modified file can be chosen.
4. **Import Local Firmware** → choose `fw_mod.ipsw`, and make sure it is **selected**.
5. On the right side: **Keep** must be selected (*Keep Data or Not*). Leave **every** *Advanced Settings* box unticked, especially **Secure erase**.
6. Click **Flash**, then open **View Log**.

## What you will see

- `Flashing method: Keep User Data Flash` and `Found variant: Customer Upgrade Install (IPSW)`: correct.
- The firmware path in the log contains `fw_mod`, for example `C:\3uToolsV3\Firmcache\fw_mod\…`: correct.
- At `space_checks`, **3uTools may freeze** (“Not Responding”). **Do not close it.** If Windows asks, click **Wait**. The device is purging caches at this point.
- `Sending file system via ASR 0…100%`, then `Cryptex1,SystemOS` progress 0…100.
- ✅ `Completed checkpoint id: 0x6A6 (install_splat)`: the problem is solved.
- ✅ `device returned success` → `Flashing completed`.

Then on the device: **Swipe up to recover**, enter your passcode, and **Attempting Data Recovery** can take 1–3 hours, with reboots. Keep the device connected.

## If it fails again at `install_splat`

- Open the log. Did the *current* attempt reach `space_checks`, and did it take longer than before?
- Run `python patch_msp.py suggest log.txt` (save the log to a file first) and try a larger value, for example **+2000**.
- Make sure 3uTools really used `fw_mod` (check the path in the log).
