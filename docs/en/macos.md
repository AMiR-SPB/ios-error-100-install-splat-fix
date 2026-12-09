# macOS guide (idevicerestore)

[← Back to README](../../README.md) · [فارسی](../fa/macos.md)

This is the method used in most community reports. macOS already ships `usbmuxd`, so you only need `idevicerestore`.

## Step 1: Install idevicerestore

With [Homebrew](https://brew.sh):
```bash
brew install idevicerestore
idevicerestore --version
```
If the Homebrew version is too old for your iOS version (for example, it fails early with unknown firmware or TSS errors), build the latest code from git:
```bash
brew install autoconf automake libtool pkg-config openssl@3 libzip curl libusb
for r in libplist libimobiledevice-glue libusbmuxd libtatsu libimobiledevice libirecovery idevicerestore; do
  git clone --depth 1 https://github.com/libimobiledevice/$r
  (cd $r && ./autogen.sh --prefix=/usr/local $( [ $r = libplist ] && echo --without-cython ) \
     && make -j"$(sysctl -n hw.ncpu)" && sudo make install) || break
done
```
On Apple Silicon you may need to set `export PKG_CONFIG_PATH="$(brew --prefix openssl@3)/lib/pkgconfig:/usr/local/lib/pkgconfig"` before building.

## Step 2: Extract and patch the IPSW

```bash
mkdir ~/ios-mod && cd ~/ios-mod
unzip -q ~/Downloads/YOUR_DEVICE_Restore.ipsw
python3 /path/to/patch_msp.py show .
python3 /path/to/patch_msp.py patch . --add 1387 --device-class YOUR_BOARD   # e.g. d74ap
```

## Step 3: Restore (KEEP DATA)

Close Finder windows that show the device. Then:
```bash
sudo idevicerestore -d --variant "Customer Upgrade Install (IPSW)" \
  --logfile ~/Desktop/restore.log ~/ios-mod
```
- If your IPSW is a beta, the variant may be `Developer Upgrade Install (IPSW)`. Use whatever `show` printed for the `Update` row.
- ⚠️ **Never add `-e` / `--erase`.**
- At the very beginning, check for the line
  `This restore will update the device without erasing user data.`
  If it is missing, press **Ctrl+C** immediately.

The flash takes 30–45 min. Look for `install_splat … result=0` and `Status: Restore Finished`.

Then on the device: **Swipe up to recover** → passcode → **Attempting Data Recovery** (1–3 h, may reboot). Keep it connected.
