<div dir="rtl">

# راهنمای مک (idevicerestore)

[← بازگشت به README](../../README.fa.md) · [English](../en/macos.md)

بیشتر گزارش‌های موفق با همین روش بوده‌اند. مک خودش `usbmuxd` را دارد، پس فقط `idevicerestore` لازم است.

## مرحله‌ی ۱: نصب idevicerestore

با [Homebrew](https://brew.sh):

<div dir="ltr">

```bash
brew install idevicerestore
idevicerestore --version
```

</div>

اگر نسخه‌ی Homebrew برای iOS تو قدیمی بود (مثلاً همان اول کار خطای فریمور ناشناخته یا TSS داد)، آخرین نسخه را از git بساز:

<div dir="ltr">

```bash
brew install autoconf automake libtool pkg-config openssl@3 libzip curl libusb
for r in libplist libimobiledevice-glue libusbmuxd libtatsu libimobiledevice libirecovery idevicerestore; do
  git clone --depth 1 https://github.com/libimobiledevice/$r
  (cd $r && ./autogen.sh --prefix=/usr/local $( [ $r = libplist ] && echo --without-cython ) \
     && make -j"$(sysctl -n hw.ncpu)" && sudo make install) || break
done
```

</div>

روی مک‌های Apple Silicon شاید لازم باشد قبل از ساختن این را بزنی:
`export PKG_CONFIG_PATH="$(brew --prefix openssl@3)/lib/pkgconfig:/usr/local/lib/pkgconfig"`

## مرحله‌ی ۲: باز کردن IPSW و تغییر عدد

<div dir="ltr">

```bash
mkdir ~/ios-mod && cd ~/ios-mod
unzip -q ~/Downloads/YOUR_DEVICE_Restore.ipsw
python3 /path/to/patch_msp.py show .
python3 /path/to/patch_msp.py patch . --add 1387 --device-class YOUR_BOARD   # e.g. d74ap
```

</div>

## مرحله‌ی ۳: ریستور با حفظ اطلاعات

پنجره‌های Finder را که گوشی را نشان می‌دهند ببند. بعد:

<div dir="ltr">

```bash
sudo idevicerestore -d --variant "Customer Upgrade Install (IPSW)" \
  --logfile ~/Desktop/restore.log ~/ios-mod
```

</div>

- اگر IPSW تو بتا است، اسم variant ممکن است `Developer Upgrade Install (IPSW)` باشد. همان اسمی را بزن که دستور `show` برای ردیف `Update` نشان داد.
- ⚠️ **هیچ‌وقت `-e` یا `--erase` اضافه نکن.**
- همان اول کار باید این خط بیاید:
  `This restore will update the device without erasing user data.`
  اگر نیامد، فوراً **Ctrl+C** بزن.

فلش ۳۰ تا ۴۵ دقیقه طول می‌کشد. دنبال `install_splat … result=0` و بعد `Status: Restore Finished` بگرد.

بعد روی گوشی: صفحه‌ی **Swipe up to recover** را بکش بالا، رمز را وارد کن، و صبر کن تا **Attempting Data Recovery** تمام شود (۱ تا ۳ ساعت، ممکن است ری‌استارت شود). کابل را جدا نکن.

</div>
