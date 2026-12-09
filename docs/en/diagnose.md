# Diagnose: is this the `install_splat` space problem?

[← Back to README](../../README.md) · [فارسی](../fa/diagnose.md)

## Where to find the log

| Tool | Where |
|---|---|
| **3uTools** | Smart Flash → **View Log** (during or after flashing). Copy it with Ctrl+A, Ctrl+C. |
| **idevicerestore** | Run it with `-d --logfile restore.log` |
| **Finder (macOS)** | Console.app → search for `install_splat`, or `~/Library/Logs/` |
| **iTunes / Apple Devices** | Usually shows only `An unknown error occurred (100)`, without details. Use 3uTools or idevicerestore to see the reason. |

## What to search for

**Matches (this fix applies):**
```
Checkpoint FAILURE id: 0x6A6 result=100: [0]D(failed to install splat)
Transfer: Failed preallocation of NNNNNNNNNN bytes for /mnt9/cryptex1/current/os.dmg
Transfer: Failed preallocation due to space. No hope in this succeeding, bailing.
```

Very often an earlier line in the same log reads:
```
SpaceNeededForRestore: 6321 MB ContainerFreeSpace: 6716 MBSufficient space available for upgrade install
```
In this example the check passed with only **395 MB** to spare. That is the bug.

> 💡 The device often sends the log of the **previous failed attempt** at the start of a new one (`check_for_restore_log`). So even a 3uTools log can contain these lines with device timestamps in GMT.

**Does NOT match (look elsewhere):**
- Errors before `install_splat`, such as `4013`, `4014`, `9`, `14` or `-1`. These are usually cable, port or hardware problems.
- `install_splat` failing **without** `preallocation due to space`. That could be a signing or network problem with the Cryptex ticket.
- You were restoring with **Erase**. In that case the data is already gone, and this fix does nothing.

## Get a value from your log

```bash
python3 patch_msp.py suggest restore.log
```
Example output:
```
Found: Failed preallocation of 6026 MB (this is the error this fix targets)
SpaceNeededForRestore = 6321 MB, ContainerFreeSpace = 6716 MB (check passed with only 395 MB to spare)
Current MinimumSystemPartition = 8914
Suggested new value            = 10434  (= 8914 + 1520)
```
If the log has no space numbers, use the community default **+1387**. In every report so far, the check had passed with only about 400 MB to spare. An increase of 1387 raises the estimate by about 1456 MB (×1.05), which is enough to make the check fail.

### The formula (from idevicerestore issue #734)
```
needed ≈ MinimumSystemPartition × 1.05 + cryptex_size − current_System − current_Preboot
```
For the check to fail, `needed` must be greater than `ContainerFreeSpace`. A margin of about 1–1.5 GB is a good target.
