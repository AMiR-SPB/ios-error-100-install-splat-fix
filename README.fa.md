<div dir="rtl">

# رفع خطای ۱۰۰ آیفون (0x06A6 `install_splat`) بدون پاک شدن اطلاعات

[English](README.md) | **فارسی**

داشتی آیفون یا آیپد را **با حفظ اطلاعات** آپدیت می‌کردی (با Finder، iTunes، Apple Devices، 3uTools و…). آپدیت حدود ۹۰ تا ۹۵ درصد جلو رفت و خطا داد. حالا گوشی در **Recovery Mode** یا روی لوگوی اپل گیر کرده است و هر بار که دوباره امتحان می‌کنی، در همان نقطه **خطای ۱۰۰** می‌دهد. اگر بکاپ نداری، این راهنما شاید بتواند گوشی را **با همه‌ی اطلاعاتش** دوباره بالا بیاورد.

> ⚠️ **این روش آزمایشی است و هیچ تضمینی ندارد. مسئولیت استفاده با خودت است.** روش بر اساس گزارش کاربران و یک تجربه‌ی تست‌شده (جدول پایین صفحه) نوشته شده است. اول بخش [آیا مشکل تو همین است؟](#۱-آیا-مشکل-تو-همین-است) را بخوان. اگر خطای لاگ تو چیز دیگری است، این روش کمکی نمی‌کند.

---

## مشکل از کجاست؟

در آپدیت با حفظ اطلاعات، گوشی اول حساب می‌کند چقدر فضا لازم دارد (مرحله‌ی `space_checks`). مبنای این حساب، مقدار `MinimumSystemPartition` در فایل `BuildManifest.plist` داخل IPSW است. وقتی حافظه‌ی گوشی تقریباً پر باشد، این چک با اختلاف خیلی کمی (چند صد مگابایت) قبول می‌شود. نتیجه این است که گوشی **کش‌ها و فایل‌های قابل‌پاک‌شدن را پاک نمی‌کند**. چند مرحله بعد، گوشی می‌خواهد حدود ۶ گیگ برای Cryptex (فایل `os.dmg`) رزرو کند، جا کم می‌آورد و کار متوقف می‌شود:

```
Transfer: Failed preallocation of 6318718976 bytes for /mnt9/cryptex1/current/os.dmg
Transfer: Failed preallocation due to space. No hope in this succeeding, bailing.
CHECKPOINT FAILURE:(FAILURE:100) [0x06A6] install_splat [0]D(failed to install splat)
```

## راه‌حل

عدد `MinimumSystemPartition` را **فقط در بخش Upgrade** (همان بخشی که `RestoreBehavior` آن `Update` است) بزرگ‌تر می‌کنیم. با این کار، فضای لازم بیشتر از فضای خالی تخمین زده می‌شود و چک شکست می‌خورد. گوشی کش‌ها را پاک می‌کند و بعد Cryptex جا می‌شود. بخش Erase دست نمی‌خورد و کار همچنان یک **آپدیت عادی با حفظ اطلاعات** است.

این تغییر امضای اپل را خراب نمی‌کند، چون این قسمت از فایل جزو بخش امضاشده نیست. گوشی این عدد را از اطلاعاتی می‌خواند که کامپیوتر برایش می‌فرستد.

---

## ۱. آیا مشکل تو همین است؟

همه‌ی این شرط‌ها باید درست باشند:

- داشتی **آپدیت** می‌کردی (با حفظ اطلاعات)، نه Restore یا Erase.
- حافظه‌ی گوشی **تقریباً پر** بوده است، مثلاً ۲۴۸ از ۲۵۶ گیگ.
- در لاگ **`install_splat`** همراه با **`Failed preallocation due to space`** آمده است، یا حداقل `FAILURE:100 … install_splat`.
- با کابل دیگر، پورت دیگر، کامپیوتر دیگر یا اینترنت دیگر هم **در همان مرحله** خطا می‌دهد.

گرفتن لاگ و خواندن آن ← [docs/fa/diagnose.md](docs/fa/diagnose.md)

## ۲. سیستم‌عاملت را انتخاب کن

| سیستم‌عامل | ابزار | راهنما | وضعیت |
|---|---|---|---|
| **ویندوز** | 3uTools + این اسکریپت (یا 7-Zip) | [docs/fa/windows.md](docs/fa/windows.md) | ✅ تست‌شده توسط سازنده‌ی ریپو (iPhone 14 Pro Max) |
| **مک** | `idevicerestore` | [docs/fa/macos.md](docs/fa/macos.md) | ✅ بیشترین گزارش موفق |
| **لینوکس** | `idevicerestore` (ساخت از سورس) | [docs/fa/linux.md](docs/fa/linux.md) | ⚠️ همان ابزار مک، ولی کمتر تست شده |
| **همه، بدون اسکریپت** | 7-Zip / ویرایشگر متن / PlistBuddy / ProperTree | [docs/fa/manual.md](docs/fa/manual.md) | ✅ نتیجه دقیقاً مثل اسکریپت |

مشکل یا سؤال داری؟ ← **[سؤال‌های رایج و رفع مشکل](docs/fa/faq.md)**

## ۳. اسکریپت

[`patch_msp.py`](patch_msp.py) روی ویندوز، مک و لینوکس اجرا می‌شود. فقط Python 3.8 یا جدیدتر لازم دارد و به کتابخانه‌ی دیگری نیاز ندارد.

<div dir="ltr">

```bash
python3 patch_msp.py show    fw.ipsw                 # list build identities
python3 patch_msp.py patch   fw.ipsw --add 1387      # writes fw_mod.ipsw (for 3uTools)
python3 patch_msp.py patch   extracted_folder/       # patches in place (for idevicerestore)
python3 patch_msp.py suggest restore.log             # suggests a value from your log
```

</div>

اسکریپت فقط بخشی را تغییر می‌دهد که در `Variant` آن کلمه‌ی `Upgrade` باشد **و** `RestoreBehavior` آن `Update` باشد. اگر IPSW برای چند مدل برد باشد، باید `--device-class` را هم بدهی (مثلاً `d74ap`).

**چه عددی بزنم؟** تقریباً همه‌ی گزارش‌های موفق از **عدد فعلی + 1387** استفاده کرده‌اند. اگر در لاگ تو خط `SpaceNeededForRestore: X MB ContainerFreeSpace: Y MB` هست، دستور `suggest` عددی حساب می‌کند که فضای لازم را حدود ۱.۲ گیگ بیشتر از فضای خالی نشان دهد.

## ۴. بعد از تمام شدن فلش

- صفحه‌ی سفیدی با پیغام **«Swipe up to recover»** می‌آید. صفحه را بکش بالا و **رمز گوشی** را با دقت وارد کن.
- مرحله‌ی **«Attempting Data Recovery»** ممکن است **۱ تا ۳ ساعت** طول بکشد و گوشی وسطش یکی دو بار خودش ری‌استارت شود. **این طبیعی است. کابل را جدا نکن و به گوشی دست نزن.**
- وقتی گوشی بالا آمد، **همان موقع یک بکاپ کامل بگیر** (با iCloud یا کامپیوتر) و بعد **حداقل ۲۰ گیگ** از حافظه را خالی نگه دار.

## قوانین ایمنی

- ❌ هیچ‌وقت **Erase / Restore / Secure erase** را نزن و در idevicerestore از `-e` استفاده نکن.
- ✅ مطمئن شو در لاگ عبارت‌های `Customer Upgrade Install (IPSW)` یا `Keep User Data` یا `This restore will update the device without erasing user data` آمده است.
- ✅ فایل IPSW اصلی را دست نزن و همیشه روی یک کپی کار کن.
- ❌ لاگ خام را جایی عمومی منتشر نکن. لاگ **سریال و ECID گوشی** تو را دارد.
- ⚠️ این روش با وادار کردن iOS به اجرای **پاک‌سازی خودکار کمبود فضا** کار می‌کند. این پاک‌سازی کش‌ها و لاگ‌ها را پاک می‌کند و *ممکن است* نسخه‌های ذخیره‌شده‌ی محلی عکس و ایمیل را هم پاک کند یا بعضی اپ‌ها را offload کند. معمولاً فقط چیزهایی پاک می‌شوند که iOS قابل‌پاک‌شدن علامت زده، و در همه‌ی گزارش‌ها تا الان چیز مهمی از دست نرفته. ولی هیچ‌کس نمی‌تواند تضمین کند.

## نتایج گزارش‌شده

این‌ها گزارش کاربران‌اند (به‌جز ردیف اول، به‌طور مستقل تأیید نشده‌اند):

| گوشی | آپدیت | `MinimumSystemPartition` | ابزار | منبع |
|---|---|---|---|---|
| iPhone 14 Pro Max | 18.6 → 27.2.1 | 8914 → 10301 (+1387) | ویندوز، 3uTools | سازنده‌ی همین ریپو |
| iPhone 12 | → بتا | 8691 → 10078 (+1387) | مک، idevicerestore | نویسنده‌ی راهنمای Reddit |
| iPhone 13 mini | 26.5.2 → 27.0.1 | 8569 → 9956 (+1387) | idevicerestore | Reddit |
| iPhone 13 | 26.6.1 → 27.0.1 | 8572 → 10400 (+1828) | مک، idevicerestore | idevicerestore issue #734 |
| iPhone 11 | → 27.2 | 8334 → 9721 (+1387) | — | Reddit |
| iPhone 16 / 16 Plus | 26.6.2 / 27.0.1 → 27.2.x | 9289 → 10676 (+1387) | idevicerestore | Reddit |
| iPhone 16 Pro | — | +1387 | — | Reddit |

یک کاربر با iPhone 14 Pro گزارش داده که برایش جواب نداده است، ولی جزئیاتی نگفته. نتیجه ممکن است برای هر گوشی فرق کند.

## پروژه‌های مرتبط (همین مشکل، روش متفاوت)

| پروژه | روش | سیستم‌عامل | وضعیت |
|---|---|---|---|
| [3SENN/iphone-stuck-in-recovery-full-storage](https://github.com/3SENN/iphone-stuck-in-recovery-full-storage) | **idevicerestore** را پچ می‌کند تا اندازه‌ی `Cryptex1,SystemOSSize` بزرگ‌تر اعلام شود (`IDEVICERESTORE_CRYPTEX_SIZE_MIB=…`)، و یک ماشین‌حساب برای محاسبه‌ی عدد دارد | مک (احتمالاً لینوکس) | سازنده‌اش روی iPhone 15 Pro با iOS 27.0.1 تست کرده |
| [SalmanTSP/SRecovery](https://github.com/SalmanTSP/SRecovery) · [سایت](https://salmantsp.github.io/SRecovery/error-100.html) | یک برنامه‌ی گرافیکی ویندوزی بر پایه‌ی پچ 3SENN، همراه با تحلیل لاگ، دانلود فریمور و چک‌های ایمنی | ویندوز ۱۰ و ۱۱ | نسخه‌ی پیش‌نمایش. یک مورد موفق با خط فرمان گزارش شده (iPhone 11، iOS 27.2.1)؛ نسخه‌ی گرافیکی هنوز روی گوشی واقعی تست کامل نشده |

**کدام را استفاده کنم؟** همه‌شان یک کار می‌کنند: کاری می‌کنند که چک فضای گوشی شکست بخورد تا iOS اول پاک‌سازی کند. این ریپو **`MinimumSystemPartition` را داخل IPSW** تغییر می‌دهد، پس **هیچ ابزار پچ‌شده‌ای لازم ندارد**: همان 3uTools معمولی در ویندوز یا همان idevicerestore معمولی کافی است. روش 3SENN **اندازه‌ی اعلام‌شده‌ی Cryptex** را داخل یک idevicerestore پچ‌شده تغییر می‌دهد. اگر یکی جواب نداد، دیگری گزینه‌ی خوبی برای تلاش دوم است.

## تشکر

- **u/CursumPerficioX** در r/applehelp، نویسنده‌ی راهنمای اصلی
- کاربری که در [libimobiledevice/idevicerestore#734](https://github.com/libimobiledevice/idevicerestore/issues/734) فرمول `space_checks` را تحلیل کرد
- پروژه‌ی [libimobiledevice](https://libimobiledevice.org) و ابزار `idevicerestore`

این ریپو هیچ فایل فریمور اپل یا 3uTools ندارد. IPSW مخصوص گوشیت را خودت دانلود کن، مثلاً از [ipsw.me](https://ipsw.me).

## لایسنس

[MIT](LICENSE). **بدون هیچ ضمانتی** ارائه شده است و سازندگان مسئول از دست رفتن اطلاعات یا هر آسیبی نیستند.

</div>
