# Linux guide (idevicerestore)

[← Back to README](../../README.md) · [فارسی](../fa/linux.md)

⚠️ This uses the same `idevicerestore` as the macOS reports, but fewer people have tested it on Linux. Use a **real machine or a live USB, not a VM**. The device reconnects several times during the restore, and USB passthrough in a VM often drops it.

Commands are written for Ubuntu/Debian (Ubuntu 24.04 / 26.04 LTS). Distro packages of libimobiledevice are usually **too old** for current iOS versions, so the steps below build from git.

## Live USB tip

“Try Ubuntu” works without installing, but its writable space lives in RAM. Keep the IPSW and the extracted folder on a real disk instead. On Windows, run `powercfg /h off` first, so that Linux can mount the NTFS drive read-write. Then mount the drive (Files app, or `udisksctl mount -b /dev/sdXN`).

## Step 1: Build dependencies

```bash
sudo apt update
sudo apt install -y build-essential pkg-config git autoconf automake libtool-bin \
  libssl-dev libcurl4-openssl-dev libusb-1.0-0-dev libzip-dev zlib1g-dev \
  libreadline-dev python3 unzip udev
sudo apt remove -y usbmuxd libimobiledevice6 2>/dev/null || true   # avoid old versions
```

## Step 2: Build the libimobiledevice stack (order matters)

```bash
mkdir -p ~/src && cd ~/src
for r in libplist libimobiledevice-glue libusbmuxd libtatsu libimobiledevice libirecovery idevicerestore usbmuxd; do
  git clone --depth 1 https://github.com/libimobiledevice/$r
  (cd $r && ./autogen.sh --prefix=/usr/local $( [ $r = libplist ] && echo --without-cython ) \
     && make -j"$(nproc)" && sudo make install) || { echo "FAILED: $r"; break; }
  sudo ldconfig
done
idevicerestore --version
```

## Step 3: Start usbmuxd

```bash
sudo systemctl daemon-reload
sudo systemctl restart usbmuxd 2>/dev/null || sudo usbmuxd -f -v &
```
(In Recovery Mode the device is reached directly through libirecovery. usbmuxd is needed once the restore ramdisk boots.)

## Step 4: Extract and patch

```bash
mkdir ~/ios-mod && cd ~/ios-mod
unzip -q /path/to/YOUR_DEVICE_Restore.ipsw
python3 /path/to/patch_msp.py show .
python3 /path/to/patch_msp.py patch . --add 1387 --device-class YOUR_BOARD   # e.g. d74ap
```

## Step 5: Restore (KEEP DATA)

```bash
sudo idevicerestore -d --variant "Customer Upgrade Install (IPSW)" \
  --logfile ~/restore.log ~/ios-mod
```
- ⚠️ **Never add `-e` / `--erase`.**
- Check that `This restore will update the device without erasing user data.` appears at the start. If it does not, press **Ctrl+C**.
- Look for `install_splat … result=0` and then `Restore Finished`.

Then on the device: **Swipe up to recover** → passcode → **Attempting Data Recovery** (1–3 h, may reboot). Keep it connected.
