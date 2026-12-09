# FAQ & troubleshooting

[← Back to README](../../README.md) · [فارسی](../fa/faq.md)

### Will this erase my data?
No, as long as you restore with **Keep / Update**. The fix only changes a number in the **Upgrade** identity. Erase only happens if you choose Erase / Restore / Secure erase, or pass `-e`. **Do not do any of these.**

### Which IPSW do I need?
The IPSW for **your exact model** (for example `iPhone15,3`) and **the same version or newer** than the one the failed update was installing. With keep data you cannot go back to an older version.
Apple must also still be **signing** that version. Check on [ipsw.me](https://ipsw.me): signed versions are shown in green. If Apple stopped signing it, use the newest signed version.

### What value should I use?
Use **current + 1387**. Almost every success used this value. If your log has the `SpaceNeededForRestore … ContainerFreeSpace …` line, run `patch_msp.py suggest log.txt`. If +1387 still fails at `install_splat`, try **+2000**. A higher value does not hurt your data. At worst the check fails again with the same error.

### Can I delete files (like Telegram cache) from Recovery Mode?
No. In Recovery Mode the device accepts only firmware commands, and user data is encrypted with your passcode. Your only option is this fix: let the device clean its own caches during the update.

### 3uTools freezes (“Not Responding”)
This is normal at `space_checks`. **Do not close it.** If Windows asks, click **Wait**. The restore keeps running in the background.

### “The iPhone software update server could not be contacted” (iTunes)
- Check the Windows `hosts` file: `findstr /i apple C:\Windows\System32\drivers\etc\hosts`. Remove any Apple lines.
- `ipconfig /flushdns`, then restart iTunes.
- Make sure the Windows clock is correct and set automatically.
- Try with and without a VPN. A VPN in TUN/global mode is sometimes needed, and sometimes it is the problem.

### `python` opens the Microsoft Store / “python is not recognized”
Python was installed without **“Add python.exe to PATH”**. Run the installer again → **Modify** → enable PATH, then open a **new** Command Prompt. Or use `py` instead of `python`.

### `patch_msp.py` says “several boards”
Add `--device-class YOUR_BOARD`. Find the board in a 3uTools or idevicerestore log (`boardConfig=d74ap`), or look it up on [theapplewiki.com](https://theapplewiki.com) by model identifier.

### The log shows a different error (4013, 4014, 9, 14, -1…)
Those usually mean a cable, port, driver or hardware problem, not this bug. Try another original cable, a rear USB port, no hub, and another PC.

### “Swipe up to recover” / “Attempting Data Recovery” takes forever
This step can take **1–3 hours** or more, especially after a big jump (for example iOS 18 → 27). The device may reboot by itself. Keep it connected and charging, and don't press anything.

### It worked! What now?
1. **Back up immediately** (iCloud or computer).
2. Keep **20 GB+ free** before any future update.
3. Please consider opening an issue with your result (device, versions, value used). **Remove your serial and ECID first.** Your report helps the next person.

### It still fails
Open an issue with your device model, iOS versions, the tool you used, the value you set, and the log lines around `space_checks` and `install_splat`. **Remove the serial number and ECID first.**
