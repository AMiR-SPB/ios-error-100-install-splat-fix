<div dir="rtl">

# تشخیص: آیا مشکل تو همین کمبود فضا در `install_splat` است؟

[← بازگشت به README](../../README.fa.md) · [English](../en/diagnose.md)

## لاگ را از کجا بگیرم؟

| ابزار | محل لاگ |
|---|---|
| **3uTools** | در Smart Flash دکمه‌ی **View Log** را بزن (حین فلش یا بعد از آن)، بعد Ctrl+A و Ctrl+C. |
| **idevicerestore** | با گزینه‌های `-d --logfile restore.log` اجرا کن. |
| **Finder در مک** | در برنامه‌ی Console دنبال `install_splat` بگرد، یا به پوشه‌ی `~/Library/Logs/` سر بزن. |
| **iTunes یا Apple Devices** | معمولاً فقط `An unknown error occurred (100)` نشان می‌دهند و جزئیات ندارند. برای دیدن علت از 3uTools یا idevicerestore استفاده کن. |

## دنبال چه بگردم؟

**اگر این‌ها در لاگ بود، این روش مربوط به توست:**

<div dir="ltr">

```
Checkpoint FAILURE id: 0x6A6 result=100: [0]D(failed to install splat)
Transfer: Failed preallocation of NNNNNNNNNN bytes for /mnt9/cryptex1/current/os.dmg
Transfer: Failed preallocation due to space. No hope in this succeeding, bailing.
```

</div>

معمولاً کمی بالاتر در همان لاگ این خط هم هست:

<div dir="ltr">

```
SpaceNeededForRestore: 6321 MB ContainerFreeSpace: 6716 MBSufficient space available for upgrade install
```

</div>

در این مثال، چک فضا فقط با **۳۹۵ مگابایت** اختلاف قبول شده است. ایراد همین‌جاست.

> 💡 گوشی معمولاً لاگ **تلاش ناموفق قبلی** را اول تلاش جدید برای کامپیوتر می‌فرستد (مرحله‌ی `check_for_restore_log`). برای همین حتی در لاگ 3uTools هم ممکن است این خط‌ها را ببینی، با ساعت‌هایی که به وقت GMT نوشته شده‌اند.

**اگر این‌طور بود، مشکل چیز دیگری است:**
- خطا قبل از `install_splat` آمده، مثل `4013`، `4014`، `9`، `14` یا `-1`. این‌ها معمولاً از کابل، پورت یا سخت‌افزارند.
- `install_splat` شکست خورده ولی عبارت `preallocation due to space` نیامده. ممکن است مشکل از امضا یا شبکه باشد.
- با **Erase** ریستور کرده بودی. در این حالت اطلاعات از قبل پاک شده و این روش کاری نمی‌کند.

## گرفتن عدد پیشنهادی از لاگ

<div dir="ltr">

```bash
python3 patch_msp.py suggest restore.log
```

</div>

اگر لاگ اعداد فضا را نداشت، از عدد رایج **‎+1387** استفاده کن. در همه‌ی گزارش‌ها، چک فضا فقط با حدود ۴۰۰ مگ اختلاف قبول شده بود. ‎+1387 فضای لازم را حدود ۱۴۵۶ مگ (یعنی ۱۳۸۷ × ۱.۰۵) بیشتر نشان می‌دهد، که برای شکست خوردن چک کافی است.

### فرمول (از idevicerestore issue #734)

<div dir="ltr">

```
needed ≈ MinimumSystemPartition × 1.05 + cryptex_size − current_System − current_Preboot
```

</div>

برای اینکه چک شکست بخورد، `needed` باید از `ContainerFreeSpace` بیشتر شود. هدف خوب این است که حدود ۱ تا ۱.۵ گیگ بیشتر باشد.

</div>
