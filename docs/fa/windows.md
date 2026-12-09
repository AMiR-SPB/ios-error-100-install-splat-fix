<div dir="rtl">

# راهنمای ویندوز (3uTools)

[← بازگشت به README](../../README.fa.md) · [English](../en/windows.md)

✅ تست‌شده روی iPhone 14 Pro Max (برد `d74ap`)، آپدیت از iOS 18.6 به 27.2.1، حافظه‌ی ۲۵۶ گیگ با حدود ۸ گیگ فضای خالی، 3uTools نسخه‌ی 9.x روی ویندوز ۱۱. همه‌ی اطلاعات حفظ شد.

## چه چیزهایی لازم است

- فایل IPSW **دقیق** مخصوص مدل گوشیت و نسخه‌ای که می‌خواستی به آن آپدیت کنی (از [ipsw.me](https://ipsw.me) یا اپل). باید همان نسخه یا جدیدتر باشد، چون با حفظ اطلاعات نمی‌شود به نسخه‌ی پایین‌تر رفت.
- **3uTools**. این برنامه از موتور ریستور خود اپل استفاده می‌کند.
- **Python 3**. موقع نصب تیک **«Add python.exe to PATH»** را بزن.
- فضای خالی روی هارد به اندازه‌ی **حدود دو برابر حجم IPSW**.
- کابل اورجینال و سالم، که مستقیم به کامپیوتر وصل شود (بدون هاب).

## مرحله‌ی ۱: فایل‌ها را در یک پوشه بگذار

مثلاً در `E:\iphone\`:
- `fw.ipsw`: همان فایل IPSW که برای راحتی اسمش را عوض کرده‌ای
- `patch_msp.py`: از همین ریپو

## مرحله‌ی ۲: بخش‌های فایل را ببین

**Command Prompt** را باز کن (نه پنجره‌ی Python):

<div dir="ltr">

```bat
cd /d E:\iphone
python patch_msp.py show fw.ipsw
```

</div>

خروجی باید شبیه این باشد:

<div dir="ltr">

```
  0  d74ap        Erase                  8914  Customer Erase Install (IPSW)
  1  d74ap        Update                 8914  Customer Upgrade Install (IPSW)  <- upgrade
```

</div>

اگر چند برد مختلف دیدی، برد گوشی خودت را پیدا کن. 3uTools مدل گوشی را نشان می‌دهد (مثلاً `iPhone15,3`)، و کد برد (مثلاً `d74ap`) در لاگ فلش 3uTools به شکل `boardConfig=…` نوشته می‌شود.

## مرحله‌ی ۳: ساختن IPSW اصلاح‌شده

### ساده‌ترین روش: بکش و رها کن
فایل `fw.ipsw` را روی **`patch_ipsw.cmd`** بکش و رها کن (این فایل در همین ریپو است و باید کنار `patch_msp.py` باشد). بخش‌های فایل را نشان می‌دهد، اگر لازم باشد برد گوشی را می‌پرسد، و فایل `fw_mod.ipsw` را با ‎+1387 می‌سازد. بعد برو سراغ مرحله‌ی ۴.

### روش الف: با اسکریپت (پیشنهادی)

<div dir="ltr">

```bat
python patch_msp.py patch fw.ipsw --add 1387 --device-class d74ap
```

</div>

این دستور فایل `fw_mod.ipsw` را می‌سازد و عدد جدید را داخلش چک می‌کند. فایل اصلی تغییری نمی‌کند.

### روش ب: دستی با 7-Zip (روشی که سازنده‌ی ریپو استفاده کرد)

اصلاً Python نداری؟ فایل را با Notepad++ ویرایش کن ← [manual.md](manual.md)

1. از `fw.ipsw` یک کپی بساز به اسم `fw_mod.ipsw`.
2. روی `fw_mod.ipsw` راست‌کلیک کن، بعد 7-Zip و بعد **Open archive**. فایل `BuildManifest.plist` را با درگ به `E:\iphone` بکش بیرون.
3. این دستور را بزن: `python patch_msp.py patch BuildManifest.plist --add 1387 --device-class d74ap`
4. دوباره `fw_mod.ipsw` را با 7-Zip باز کن و `BuildManifest.plist` تغییریافته را با درگ **در ریشه‌ی آرشیو** بینداز. وقتی پرسید فایل جایگزین شود، تأیید کن. فایل بکاپ `.orig` را **درگ نکن**.
5. نتیجه را چک کن: `BuildManifest.plist` را از `fw_mod.ipsw` در یک پوشه‌ی جدید به اسم `check\` بیرون بکش و دستور `python patch_msp.py show check` را بزن. در ردیف Upgrade باید عدد جدید را ببینی.

> فایل باید **ZIP** بماند (با پسوند `.ipsw`). هیچ‌وقت آن را با فرمت `.7z` ذخیره نکن.

## مرحله‌ی ۴: فلش با 3uTools

1. **iTunes و Apple Devices** را کامل ببند. هر بار فقط یک برنامه باید به گوشی وصل باشد.
2. گوشی را (در حالت Recovery Mode) وصل کن و در 3uTools برو به تب **Smart Flash**.
3. اگر فایل IPSW اصلی در لیست فریمورها هست، **آن را از لیست پاک کن** تا فقط فایل اصلاح‌شده قابل انتخاب باشد.
4. **Import Local Firmware** را بزن، `fw_mod.ipsw` را انتخاب کن و مطمئن شو که همان **انتخاب شده** است.
5. سمت راست صفحه: زیر *Keep Data or Not* گزینه‌ی **Keep** انتخاب شده باشد. در *Advanced Settings* **هیچ** گزینه‌ای را تیک نزن، به‌خصوص **Secure erase** را.
6. **Flash** را بزن و **View Log** را باز کن.

## در طول کار چه می‌بینی

- `Flashing method: Keep User Data Flash` و `Found variant: Customer Upgrade Install (IPSW)`: یعنی درست است.
- مسیر فریمور در لاگ کلمه‌ی `fw_mod` را دارد، مثلاً `C:\3uToolsV3\Firmcache\fw_mod\…`: یعنی درست است.
- در مرحله‌ی `space_checks` ممکن است **3uTools هنگ کند** (Not Responding). **برنامه را نبند.** اگر ویندوز پرسید، **Wait** را بزن. در این لحظه گوشی دارد کش‌ها را پاک می‌کند.
- `Sending file system via ASR 0…100%` و بعد پیشرفت `Cryptex1,SystemOS` از ۰ تا ۱۰۰.
- ✅ `Completed checkpoint id: 0x6A6 (install_splat)`: یعنی مشکل حل شد.
- ✅ `device returned success` و بعد `Flashing completed`.

بعد روی گوشی: صفحه‌ی **Swipe up to recover** می‌آید، رمز گوشی را وارد کن، و مرحله‌ی **Attempting Data Recovery** ممکن است ۱ تا ۳ ساعت طول بکشد و گوشی وسطش ری‌استارت شود. کابل را جدا نکن.

## اگر باز هم در `install_splat` خطا داد

- لاگ را باز کن و ببین تلاش *فعلی* به `space_checks` رسیده یا نه، و آیا این مرحله این بار بیشتر از قبل طول کشیده است.
- لاگ را در یک فایل ذخیره کن، دستور `python patch_msp.py suggest log.txt` را بزن و عدد بزرگ‌تری امتحان کن، مثلاً **‎+2000**.
- مطمئن شو 3uTools واقعاً از `fw_mod` استفاده کرده است (مسیر فایل را در لاگ نگاه کن).

</div>
