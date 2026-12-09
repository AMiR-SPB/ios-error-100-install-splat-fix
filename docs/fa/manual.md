<div dir="rtl">

# روش دستی (بدون اسکریپت)

[← بازگشت به README](../../README.fa.md) · [English](../en/manual.md)

اگر نمی‌توانی یا نمی‌خواهی `patch_msp.py` را اجرا کنی، می‌توانی عدد را دستی عوض کنی. نتیجه دقیقاً همان است. این راهنما برای **ویندوز، مک و لینوکس** است.

**چه چیزی را عوض می‌کنیم:** در فایل `BuildManifest.plist`، داخل بخشی که `Variant` آن **`Customer Upgrade Install (IPSW)`** است (در فریمور بتا: `Developer Upgrade Install (IPSW)`) و `RestoreBehavior` آن **`Update`** است، مقدار `MinimumSystemPartition` را **۱۳۸۷ تا بیشتر** می‌کنیم.
**چه چیزی را هرگز عوض نمی‌کنیم:** بخش `Erase` و هر چیز دیگری در فایل.

---

## فهرست
- [الف. بیرون آوردن BuildManifest.plist از IPSW](#الف-بیرون-آوردن-buildmanifestplist-از-ipsw)
- [ب. ویرایش فایل (یکی از این روش‌ها)](#ب-ویرایش-فایل)
  - [ب۱. هر ویرایشگر متنی (Notepad، Notepad++، TextEdit، nano، VS Code)](#ب۱-ویرایشگر-متنی)
  - [ب۲. ابزار PlistBuddy در مک (خط فرمان)](#ب۲-plistbuddy-در-مک)
  - [ب۳. ProperTree (گرافیکی، همه‌ی سیستم‌عامل‌ها)](#ب۳-propertree)
- [ج. چک کردن تغییر](#ج-چک-کردن-تغییر)
- [د. استفاده از فایل](#د-استفاده-از-فایل)

---

## الف. بیرون آوردن BuildManifest.plist از IPSW

اول از فایل IPSW یک کپی بساز (مثلاً با اسم `fw_mod.ipsw`) و **به فایل اصلی دست نزن**.

| سیستم‌عامل | روش |
|---|---|
| **ویندوز** | روی `fw_mod.ipsw` راست‌کلیک کن، بعد **7-Zip** و بعد **Open archive**. فایل `BuildManifest.plist` را با درگ به یک پوشه بکش (مثلاً `E:\iphone`). |
| **مک یا لینوکس، برای ساختن IPSW اصلاح‌شده** | دستور `unzip fw_mod.ipsw BuildManifest.plist` |
| **مک یا لینوکس، برای idevicerestore** | کل فایل را باز کن: `mkdir ios-mod && cd ios-mod && unzip -q ../fw.ipsw`. فایل `BuildManifest.plist` داخل همین پوشه است. |

> اگر فایل با حروف `bplist00` شروع می‌شود، یعنی فرمتش *باینری* است و باید اول آن را به متن تبدیل کنی:
> در مک: `plutil -convert xml1 BuildManifest.plist`
> در لینوکس: `plistutil -i BuildManifest.plist -o BuildManifest.plist -f xml` (از بسته‌ی `libplist-utils`)
> در ویندوز: از [ب۳. ProperTree](#ب۳-propertree) استفاده کن.
> فایل BuildManifest اپل تقریباً همیشه از قبل XML است.

---

## ب. ویرایش فایل

### ب۱. ویرایشگر متنی

فایل بزرگ است (چند مگابایت). **Notepad++** یا **VS Code** بهتر از Notepad قدیمی بازش می‌کنند.

1. `BuildManifest.plist` را در ویرایشگر باز کن.
2. با Ctrl+F (یا ⌘F در مک) دنبال این عبارت بگرد: `Customer Upgrade Install (IPSW)`
3. وسط بلوکی شبیه نمونه‌ی زیر پیدایش می‌کنی. کلیدها **به ترتیب الفبا** مرتب شده‌اند، پس `MinimumSystemPartition` در همان بلوک **بالاتر** از `Variant` است:

<div dir="ltr">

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

</div>

4. از جایی که عبارت پیدا شد **به سمت بالا اسکرول کن**، ولی داخل همان `<dict>…</dict>` بمان (از خط `<key>Info</key>` بالاتر نرو)، تا به `<key>MinimumSystemPartition</key>` برسی.
5. قبل از تغییر، مطمئن شو که **در همین بلوک** این دو مورد هست:
   - `<key>RestoreBehavior</key>` و زیرش `<string>Update</string>`
   - `<key>DeviceClass</key>` و زیرش برد گوشی تو (مثلاً `d74ap`)
6. فقط عدد خط زیرش را عوض کن: `<integer>8914</integer>` بشود `<integer>10301</integer>` (عدد قبلی + ۱۳۸۷).
7. اگر IPSW برای چند برد است، دوباره دنبال `Customer Upgrade Install (IPSW)` بگرد و فقط بلوک **برد خودت** را تغییر بده. بقیه را رها کن.
8. ذخیره کن. انکودینگ را روی **UTF-8** نگه دار و به هیچ چیز دیگری دست نزن.

> ❌ بلوکی که `Variant` آن `Customer Erase Install (IPSW)` و `RestoreBehavior` آن `Erase` است را **تغییر نده**، حتی اگر همان عدد را دارد.

### ب۲. PlistBuddy در مک

<div dir="ltr">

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

</div>

شماره‌ی (`N`) ردیفی را پیدا کن که `Update` و `Customer Upgrade Install (IPSW)` و برد خودت را دارد. بعد بزن:

<div dir="ltr">

```bash
$PB -c "Set :BuildIdentities:N:Info:MinimumSystemPartition 10301" "$F"   # old + 1387
```

</div>

### ب۳. ProperTree

[ProperTree](https://github.com/corpnewt/ProperTree) یک ویرایشگر گرافیکی و رایگان برای فایل‌های plist است که روی ویندوز، مک و لینوکس اجرا می‌شود (با Python و Tk). یکی از کاربرها با همین برنامه موفق شده بود.

1. فایل `BuildManifest.plist` را در ProperTree باز کن.
2. `BuildIdentities` را باز کن. هر آیتم شماره‌دار یک `Info` دارد.
3. آیتمی را پیدا کن که در `Info` آن `Variant = Customer Upgrade Install (IPSW)` و `RestoreBehavior = Update` و `DeviceClass` برد خودت باشد.
4. مقدار `MinimumSystemPartition` (از نوع Number) را عدد قبلی + ۱۳۸۷ کن.
5. ذخیره کن و فرمت را XML نگه دار.

---

## ج. چک کردن تغییر

با یک چک سریع مطمئن شو که **فقط یک عدد** عوض شده است:

| سیستم‌عامل | دستور |
|---|---|
| ویندوز (PowerShell) | `Select-String -Path BuildManifest.plist -Pattern 'MinimumSystemPartition' -Context 0,1` |
| مک یا لینوکس | `grep -A1 MinimumSystemPartition BuildManifest.plist` |

برای یک برد باید هم عدد قدیمی (مال بخش Erase) **و** هم عدد جدید (مال بخش Upgrade) را ببینی. اگر عدد جدید را دو بار دیدی، یعنی بخش Erase را هم عوض کرده‌ای. آن تغییر را برگردان.

اگر Python داری، این چک واضح‌تر است:

<div dir="ltr">

```bash
python3 patch_msp.py show BuildManifest.plist
```

</div>

---

## د. استفاده از فایل

### برای 3uTools در ویندوز: برگرداندن فایل داخل IPSW
1. روی `fw_mod.ipsw` راست‌کلیک کن، بعد **7-Zip** و بعد **Open archive**.
2. `BuildManifest.plist` ویرایش‌شده را با درگ در **ریشه‌ی** آرشیو بینداز (کنار پوشه‌ی `Firmware` و فایل‌های `.dmg`، نه داخل یک پوشه). وقتی پرسید فایل جایگزین شود، **Yes** را بزن و صبر کن تا کار 7-Zip تمام شود.
3. 7-Zip را ببند. برای اطمینان، `BuildManifest.plist` را دوباره از `fw_mod.ipsw` در یک پوشه‌ی جدید بیرون بکش و [مرحله‌ی ج](#ج-چک-کردن-تغییر) را تکرار کن.
4. در 3uTools: **Smart Flash** ← **Import Local Firmware** ← فایل `fw_mod.ipsw` ← گزینه‌ی **Keep** ← هیچ تیکی در Advanced Settings ← **Flash**. جزئیات کامل: [windows.md](windows.md)

> فایل باید **‎.ipsw (ZIP)** بماند. هیچ‌وقت از «Add to archive» با فرمت 7z استفاده نکن.

### برای مک یا لینوکس: به‌روز کردن مستقیم فایل IPSW

<div dir="ltr">

```bash
zip -u fw_mod.ipsw BuildManifest.plist     # run in the folder that contains the edited file
unzip -p fw_mod.ipsw BuildManifest.plist | grep -A1 MinimumSystemPartition
```

</div>

### برای idevicerestore (مک یا لینوکس)
چون `BuildManifest.plist` را داخل پوشه‌ی باز‌شده ویرایش کرده‌ای، فقط این را اجرا کن:

<div dir="ltr">

```bash
sudo idevicerestore -d --variant "Customer Upgrade Install (IPSW)" --logfile restore.log ./ios-mod
```

</div>

هیچ‌وقت از `-e` استفاده نکن. جزئیات کامل: [macos.md](macos.md) · [linux.md](linux.md)

</div>
