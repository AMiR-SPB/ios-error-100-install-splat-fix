# Manual method (no script)

[← Back to README](../../README.md) · [فارسی](../fa/manual.md)

If you can't or don't want to run `patch_msp.py`, you can change the value by hand. The result is exactly the same. This page covers **Windows, macOS and Linux**.

**What we change:** in `BuildManifest.plist`, inside the build identity whose `Variant` is **`Customer Upgrade Install (IPSW)`** (beta firmware: `Developer Upgrade Install (IPSW)`) and whose `RestoreBehavior` is **`Update`**, we raise `MinimumSystemPartition` by **1387**.
**What we never change:** the `Erase` identity, or anything else.

---

## Contents
- [A. Get BuildManifest.plist out of the IPSW](#a-get-buildmanifestplist-out-of-the-ipsw)
- [B. Edit it (pick one way)](#b-edit-it)
  - [B1. Any text editor (Notepad, Notepad++, TextEdit, nano, VS Code)](#b1-text-editor)
  - [B2. macOS PlistBuddy (command line)](#b2-macos-plistbuddy)
  - [B3. ProperTree (graphical, all platforms)](#b3-propertree)
- [C. Check your edit](#c-check-your-edit)
- [D. Use it](#d-use-it)

---

## A. Get BuildManifest.plist out of the IPSW

First make a copy of the IPSW (for example `fw_mod.ipsw`) and **never touch the original**.

| Platform | How |
|---|---|
| **Windows** | Right-click `fw_mod.ipsw` → **7-Zip → Open archive** → drag `BuildManifest.plist` to a folder (for example `E:\iphone`). |
| **macOS / Linux, to make a modified .ipsw** | `unzip fw_mod.ipsw BuildManifest.plist` |
| **macOS / Linux, for idevicerestore** | Extract the whole IPSW: `mkdir ios-mod && cd ios-mod && unzip -q ../fw.ipsw`. `BuildManifest.plist` is in the folder. |

> If the file starts with the letters `bplist00`, it is a *binary* plist. Convert it to text first:
> macOS: `plutil -convert xml1 BuildManifest.plist` · Linux: `plistutil -i BuildManifest.plist -o BuildManifest.plist -f xml` (package `libplist-utils`) · Windows: use [B3. ProperTree](#b3-propertree).
> Apple's BuildManifests are almost always XML already.

---

## B. Edit it

### B1. Text editor

The file is large (several MB). **Notepad++** or **VS Code** handle it better than old Notepad.

1. Open `BuildManifest.plist` in the editor.
2. Search (Ctrl+F / ⌘F) for: `Customer Upgrade Install (IPSW)`
3. You land inside a block that looks like this. Keys are sorted **alphabetically**, so `MinimumSystemPartition` appears **above** `Variant`, in the same block:

```xml
<key>Info</key>
<dict>
    <key>BuildNumber</key>
    <string>24B156</string>
    <key>CodeName</key>
    <string>...</string>
    <key>DeviceClass</key>
    <string>d74ap</string>                  <!-- your board -->
    ...
    <key>MinimumSystemPartition</key>
    <integer>8914</integer>                 <!-- ⬅ CHANGE THIS ONE -->
    ...
    <key>RestoreBehavior</key>
    <string>Update</string>                 <!-- must be Update -->
    ...
    <key>Variant</key>
    <string>Customer Upgrade Install (IPSW)</string>   <!-- your search hit -->
    ...
</dict>
```

4. **Scroll up** from your search hit, but stay inside the same `<dict>…</dict>` (do not go past the `<key>Info</key>` line above it), until you find `<key>MinimumSystemPartition</key>`.
5. Before you change anything, confirm that **the same block** contains:
   - `<key>RestoreBehavior</key>` → `<string>Update</string>`
   - `<key>DeviceClass</key>` → your board (for example `d74ap`)
6. Change only the number on the line under it: `<integer>8914</integer>` → `<integer>10301</integer>` (old value + 1387).
7. If the IPSW covers several boards, search again for `Customer Upgrade Install (IPSW)` and repeat for **your** board only. You may skip the other boards.
8. Save. Keep the encoding as **UTF-8** and do not change line endings or anything else.

> ❌ Do **not** change the block whose `Variant` is `Customer Erase Install (IPSW)` and whose `RestoreBehavior` is `Erase`, even though it has the same number.

### B2. macOS PlistBuddy

```bash
PB=/usr/libexec/PlistBuddy
F=BuildManifest.plist
# list all identities
i=0; while $PB -c "Print :BuildIdentities:$i:Info:Variant" "$F" >/dev/null 2>&1; do
  echo "$i  $($PB -c "Print :BuildIdentities:$i:Info:DeviceClass" "$F")  \
$($PB -c "Print :BuildIdentities:$i:Info:RestoreBehavior" "$F")  \
$($PB -c "Print :BuildIdentities:$i:Info:MinimumSystemPartition" "$F")  \
$($PB -c "Print :BuildIdentities:$i:Info:Variant" "$F")"; i=$((i+1)); done
```
Find the index (`N`) of the row with `Update` + `Customer Upgrade Install (IPSW)` + your board, then:
```bash
$PB -c "Set :BuildIdentities:N:Info:MinimumSystemPartition 10301" "$F"   # old + 1387
```

### B3. ProperTree

[ProperTree](https://github.com/corpnewt/ProperTree) is a free graphical plist editor that runs on Windows, macOS and Linux (Python + Tk). One community member used it for this fix.

1. Open `BuildManifest.plist` in ProperTree.
2. Expand `BuildIdentities`. Each numbered item has an `Info` dictionary.
3. Find the item whose `Info` shows `Variant = Customer Upgrade Install (IPSW)`, `RestoreBehavior = Update` and your `DeviceClass`.
4. Change `MinimumSystemPartition` (Number) to old value + 1387.
5. Save. Keep the format as XML.

---

## C. Check your edit

Quick check that **exactly one** value changed:

| Platform | Command |
|---|---|
| Windows (PowerShell) | `Select-String -Path BuildManifest.plist -Pattern 'MinimumSystemPartition' -Context 0,1` |
| macOS / Linux | `grep -A1 MinimumSystemPartition BuildManifest.plist` |

For one board you should see the old number (Erase) **and** the new number (Upgrade). If you see the new number twice, you changed the Erase block too. Undo that change.

If Python is available, this check is even clearer:
```bash
python3 patch_msp.py show BuildManifest.plist
```

---

## D. Use it

### For 3uTools (Windows): put the file back into the IPSW
1. Right-click `fw_mod.ipsw` → **7-Zip → Open archive**.
2. Drag the edited `BuildManifest.plist` into the **root** of the archive (next to `Firmware`, the `.dmg` files and so on), not into a subfolder. Confirm **Yes** to replace it. Wait until 7-Zip finishes.
3. Close 7-Zip. To verify, extract `BuildManifest.plist` from `fw_mod.ipsw` again into a new folder and repeat [step C](#c-check-your-edit).
4. In 3uTools: **Smart Flash → Import Local Firmware → `fw_mod.ipsw`** → **Keep** → no Advanced Settings → Flash. Full details: [windows.md](windows.md#step-4-flash-with-3utools).

> The file must stay a **.ipsw (ZIP)**. Never use “Add to archive → 7z”.

### For macOS / Linux: update the .ipsw in place
```bash
zip -u fw_mod.ipsw BuildManifest.plist     # run in the folder that contains the edited file
unzip -p fw_mod.ipsw BuildManifest.plist | grep -A1 MinimumSystemPartition
```

### For idevicerestore (macOS / Linux)
You edited `BuildManifest.plist` inside the extracted folder, so just run:
```bash
sudo idevicerestore -d --variant "Customer Upgrade Install (IPSW)" --logfile restore.log ./ios-mod
```
Never use `-e`. Full details: [macos.md](macos.md) · [linux.md](linux.md)
