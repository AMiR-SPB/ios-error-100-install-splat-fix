<div dir="rtl">

# راهنمای لینوکس (idevicerestore)

[← بازگشت به README](../../README.fa.md) · [English](../en/linux.md)

⚠️ این روش همان `idevicerestore` است که در گزارش‌های مک استفاده شده، ولی روی لینوکس کمتر تست شده است. از **سیستم واقعی یا Live USB** استفاده کن، **نه ماشین مجازی**. گوشی در طول ریستور چند بار قطع و وصل می‌شود و اتصال USB در ماشین مجازی معمولاً از دست می‌رود.

دستورها برای اوبونتو و دبیان نوشته شده‌اند (Ubuntu 24.04 و 26.04 LTS). نسخه‌هایی از libimobiledevice که در مخزن‌های توزیع‌ها هستند معمولاً برای iOS جدید **قدیمی‌اند**، پس همه را از git می‌سازیم.

## نکته برای Live USB

حالت «Try Ubuntu» بدون نصب کار می‌کند، ولی هر چیزی که در خود اوبونتو ذخیره کنی در RAM می‌رود و با ریستارت پاک می‌شود. پس فایل IPSW و پوشه‌ی باز‌شده‌اش را روی هارد واقعی نگه دار. اگر هارد مال ویندوز است، اول در ویندوز دستور `powercfg /h off` را بزن تا لینوکس بتواند روی درایو NTFS بنویسد. بعد درایو را در لینوکس mount کن (از برنامه‌ی Files، یا با `udisksctl mount -b /dev/sdXN`).

## مرحله‌ی ۱: پیش‌نیازها

<div dir="ltr">

```bash
sudo apt update
sudo apt install -y build-essential pkg-config git autoconf automake libtool-bin \
  libssl-dev libcurl4-openssl-dev libusb-1.0-0-dev libzip-dev zlib1g-dev \
  libreadline-dev python3 unzip udev
sudo apt remove -y usbmuxd libimobiledevice6 2>/dev/null || true   # avoid old versions
```

</div>

## مرحله‌ی ۲: ساخت ابزارها (ترتیب مهم است)

<div dir="ltr">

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

</div>

## مرحله‌ی ۳: اجرای usbmuxd

<div dir="ltr">

```bash
sudo systemctl daemon-reload
sudo systemctl restart usbmuxd 2>/dev/null || sudo usbmuxd -f -v &
```

</div>

(در حالت Recovery، ارتباط با گوشی مستقیماً از طریق libirecovery است. وقتی محیط ریستور روی گوشی بالا آمد، usbmuxd لازم می‌شود.)

## مرحله‌ی ۴: باز کردن IPSW و تغییر عدد

<div dir="ltr">

```bash
mkdir ~/ios-mod && cd ~/ios-mod
unzip -q /path/to/YOUR_DEVICE_Restore.ipsw
python3 /path/to/patch_msp.py show .
python3 /path/to/patch_msp.py patch . --add 1387 --device-class YOUR_BOARD   # e.g. d74ap
```

</div>

## مرحله‌ی ۵: ریستور با حفظ اطلاعات

<div dir="ltr">

```bash
sudo idevicerestore -d --variant "Customer Upgrade Install (IPSW)" \
  --logfile ~/restore.log ~/ios-mod
```

</div>

- ⚠️ **هیچ‌وقت `-e` یا `--erase` اضافه نکن.**
- همان اول کار باید خط `This restore will update the device without erasing user data.` بیاید. اگر نیامد، فوراً **Ctrl+C** بزن.
- دنبال `install_splat … result=0` و بعد `Restore Finished` بگرد.

بعد روی گوشی: صفحه‌ی **Swipe up to recover** را بکش بالا، رمز را وارد کن، و صبر کن تا **Attempting Data Recovery** تمام شود (۱ تا ۳ ساعت، ممکن است ری‌استارت شود). کابل را جدا نکن.

</div>
