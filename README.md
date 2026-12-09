# مشروع جمع ومعالجة بيانات ويكيبيديا (Wikipedia Web Scraping & Preprocessing)

مشروع عملي بلغة **Python** و**Jupyter Notebook** يغطي دورة استخراج عناوين مقالات ويكيبيديا وروابطها، ثم تخزينها وفحص جودتها وتنظيفها وتصدير تقارير الجودة.

## محتويات المشروع
- `scrape_wikipedia.py` — سكربت Python جاهز لجمع المقالات (يدعم `--lang ar` أو `en` و`--limit`) وحفظها بصيغتي CSV وJSON.
- `Wikipedia_Extraction_Only.ipynb` — النسخة التفاعلية لعملية الاستخراج والتخزين في SQLite وExcel.
- `preprocess_wikipedia.py` — سكربت فحص جودة البيانات وتنظيفها وتصدير التقارير.
- `Wikipedia_Data_Preprocessing.ipynb` — النسخة التفاعلية لخطوات التنظيف والتحليل في Jupyter.
- `requirements.txt` — المكتبات المطلوبة.

## طريقة التشغيل

1. تثبيت المكتبات:
```bash
pip install -r requirements.txt
```

2. جمع عينة من مقالات ويكيبيديا:
```bash
python scrape_wikipedia.py --lang ar --limit 500
```
*(ينتج `wikipedia_100000_with_columns.csv` و`wikipedia_100000.json` محلياً).*

3. تشغيل سكربت التنظيف وتقارير الجودة:
```bash
python preprocess_wikipedia.py
```

## المخرجات المتولدة محلياً (مستبعدة من المستودع)
- `wikipedia_cleaned.csv` و`wikipedia_cleaned.json` — البيانات بعد التنظيف.
- `data_quality_report.txt` — تقرير جودة البيانات.
- `missing_values.csv` و`duplicate_rows.csv` — تقارير القيم المفقودة والتكرارات.
