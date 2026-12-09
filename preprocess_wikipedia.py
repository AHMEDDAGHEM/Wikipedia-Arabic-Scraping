# -*- coding: utf-8 -*-
"""
مشروع جمع ومعالجة بيانات ويكيبيديا
المرحلة الأولى: قراءة البيانات وفحص جودتها وتنظيفها وحفظ النتائج.

ضع هذا الملف بجانب:
wikipedia_100000_with_columns.csv

ثم شغّله:
python preprocess_wikipedia.py
"""

from pathlib import Path
import pandas as pd
import json

# --------------------------------------------------
# 1) إعداد أسماء الملفات
# --------------------------------------------------

# المجلد الذي يوجد فيه هذا البرنامج
PROJECT_DIR = Path(__file__).resolve().parent

# ملف البيانات الخام الناتج من Web Scraping
INPUT_FILE = PROJECT_DIR / "wikipedia_100000_with_columns.csv"

# ملفات النتائج بعد المعالجة
CLEAN_CSV = PROJECT_DIR / "wikipedia_cleaned.csv"
CLEAN_JSON = PROJECT_DIR / "wikipedia_cleaned.json"
QUALITY_REPORT = PROJECT_DIR / "data_quality_report.txt"
MISSING_REPORT = PROJECT_DIR / "missing_values.csv"
DUPLICATES_REPORT = PROJECT_DIR / "duplicate_rows.csv"


# --------------------------------------------------
# 2) قراءة البيانات
# --------------------------------------------------

print("Reading dataset...")

if not INPUT_FILE.exists():
    raise SystemExit(
        f"Input dataset not found: {INPUT_FILE.name}\n"
        "Run `python scrape_wikipedia.py --limit 500` first to collect sample data."
    )

# نقرأ ملف CSV مع الحفاظ على الترميز العربي
df = pd.read_csv(INPUT_FILE, encoding="utf-8-sig")

print("Original rows:", len(df))
print("Original columns:", len(df.columns))


# --------------------------------------------------
# 3) التأكد من وجود الأعمدة المطلوبة
# --------------------------------------------------

required_columns = [
    "رقم السجل",
    "عنوان المقال",
    "رابط المقال",
    "أول حرف",
    "طول العنوان",
    "طول الرابط"
]

missing_columns = [
    column for column in required_columns
    if column not in df.columns
]

if missing_columns:
    raise ValueError(
        f"Missing required columns: {missing_columns}"
    )


# --------------------------------------------------
# 4) فحص القيم المفقودة قبل التنظيف
# --------------------------------------------------

missing_before = df.isna().sum()

# حفظ تقرير القيم المفقودة قبل المعالجة
missing_before.to_csv(
    MISSING_REPORT,
    header=["عدد القيم المفقودة"],
    encoding="utf-8-sig"
)


# --------------------------------------------------
# 5) تنظيف النصوص وتوحيدها
# --------------------------------------------------

text_columns = ["عنوان المقال", "رابط المقال", "أول حرف"]

for column in text_columns:
    # تحويل القيم إلى نص وإزالة المسافات الزائدة
    df[column] = df[column].fillna("").astype(str).str.strip()


# --------------------------------------------------
# 6) إزالة السجلات التي لا تحتوي عنوانًا أو رابطًا
# --------------------------------------------------

before_required_filter = len(df)

df = df[
    (df["عنوان المقال"] != "") &
    (df["رابط المقال"] != "")
].copy()

removed_empty = before_required_filter - len(df)


# --------------------------------------------------
# 7) فحص التكرارات وحفظها قبل حذفها
# --------------------------------------------------

duplicates = df[df.duplicated(subset=["رابط المقال"], keep="first")].copy()

duplicates.to_csv(
    DUPLICATES_REPORT,
    index=False,
    encoding="utf-8-sig"
)

duplicate_count = len(duplicates)

# الاحتفاظ بأول ظهور لكل رابط
df = df.drop_duplicates(
    subset=["رابط المقال"],
    keep="first"
).copy()


# --------------------------------------------------
# 8) فحص اتساق البيانات وإعادة حساب الأعمدة المشتقة
# --------------------------------------------------

# توحيد شكل الرابط بإزالة المسافات
df["رابط المقال"] = df["رابط المقال"].str.strip()

# إعادة حساب أول حرف وطول العنوان وطول الرابط
# حتى لا نعتمد على قيم قديمة أو غير متسقة
df["أول حرف"] = df["عنوان المقال"].str[0].fillna("")
df["طول العنوان"] = df["عنوان المقال"].str.len()
df["طول الرابط"] = df["رابط المقال"].str.len()

# إعادة ترقيم السجلات بعد الحذف والتنظيف
df["رقم السجل"] = range(1, len(df) + 1)


# --------------------------------------------------
# 9) فحص القيم غير المنطقية في أطوال العناوين والروابط
# --------------------------------------------------

# لا نحذف هذه السجلات تلقائيًا؛ نكتفي بحسابها والإبلاغ عنها.
invalid_title_length = (
    (df["طول العنوان"] <= 0) |
    (df["طول العنوان"].isna())
).sum()

invalid_url_length = (
    (df["طول الرابط"] <= 0) |
    (df["طول الرابط"].isna())
).sum()

# تحديد القيم المتطرفة بطريقة IQR لأغراض الفحص فقط
def count_iqr_outliers(series):
    q1 = series.quantile(0.25)
    q3 = series.quantile(0.75)
    iqr = q3 - q1

    lower = q1 - 1.5 * iqr
    upper = q3 + 1.5 * iqr

    return int(((series < lower) | (series > upper)).sum())

title_length_outliers = count_iqr_outliers(df["طول العنوان"])
url_length_outliers = count_iqr_outliers(df["طول الرابط"])


# --------------------------------------------------
# 10) حفظ مجموعة البيانات النظيفة
# --------------------------------------------------

df.to_csv(
    CLEAN_CSV,
    index=False,
    encoding="utf-8-sig"
)

df.to_json(
    CLEAN_JSON,
    orient="records",
    force_ascii=False,
    indent=2
)


# --------------------------------------------------
# 11) إنشاء تقرير جودة البيانات
# --------------------------------------------------

missing_after = df.isna().sum()

with open(QUALITY_REPORT, "w", encoding="utf-8") as report:
    report.write("WIKIPEDIA DATA QUALITY REPORT\n")
    report.write("=" * 40 + "\n\n")

    report.write(f"Rows before cleaning: {len(pd.read_csv(INPUT_FILE, encoding='utf-8-sig'))}\n")
    report.write(f"Rows after cleaning: {len(df)}\n")
    report.write(f"Columns: {len(df.columns)}\n")
    report.write(f"Removed rows with empty title or URL: {removed_empty}\n")
    report.write(f"Duplicate URLs removed: {duplicate_count}\n\n")

    report.write("Missing values after cleaning:\n")
    report.write(missing_after.to_string())
    report.write("\n\n")

    report.write(f"Invalid title lengths: {invalid_title_length}\n")
    report.write(f"Invalid URL lengths: {invalid_url_length}\n")
    report.write(f"Potential title-length outliers (IQR): {title_length_outliers}\n")
    report.write(f"Potential URL-length outliers (IQR): {url_length_outliers}\n\n")

    report.write("Note: IQR outliers are reported, not automatically deleted.\n")


# --------------------------------------------------
# 12) عرض ملخص النتائج
# --------------------------------------------------

print("\n========== CLEANING RESULTS ==========")
print("Rows before cleaning:", len(pd.read_csv(INPUT_FILE, encoding="utf-8-sig")))
print("Rows after cleaning:", len(df))
print("Columns:", len(df.columns))
print("Removed empty records:", removed_empty)
print("Duplicate URLs removed:", duplicate_count)
print("\nMissing values after cleaning:")
print(df.isna().sum())

print("\nGenerated files:")
print(CLEAN_CSV.name)
print(CLEAN_JSON.name)
print(QUALITY_REPORT.name)
print(MISSING_REPORT.name)
print(DUPLICATES_REPORT.name)

print("\nPreview:")
print(df.head())
