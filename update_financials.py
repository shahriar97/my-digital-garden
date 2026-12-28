
import os
import re
from datetime import datetime
import yfinance as yf
import yaml

# لیست نمادها و اطلاعات تکمیلی در زنجیره ارزش
COMPANIES = {
    'NVDA': {
        'name': 'NVIDIA',
        'role': 'پیشرو شتاب‌دهنده‌های هوش مصنوعی و GPU',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/NVIDIA.md'
    },
    'TSM': {
        'name': 'TSMC',
        'role': 'غول انحصاری تولید قراردادی پیشرفته (Foundry)',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/TSMC.md'
    },
    'ASML': {
        'name': 'ASML',
        'role': 'انحصار لیتوگرافی فرابنفش فرین (EUV)',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/ASML.md'
    },
    'AVGO': {
        'name': 'Broadcom',
        'role': 'زیرساخت شبکه، سوییچ‌های نوری و تراشه‌های اختصاصی AI (ASIC)',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Broadcom.md'
    },
    'QCOM': {
        'name': 'Qualcomm',
        'role': 'معماری پردازنده‌های موبایل، مودم‌های 5G و پردازش لبه (Edge AI)',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Qualcomm.md'
    },
    'AMD': {
        'name': 'AMD',
        'role': 'تراشه‌های محاسباتی دیتاسنتر، شتاب‌دهنده‌ها و CPU',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/AMD.md'
    },
    'AMAT': {
        'name': 'Applied Materials',
        'role': 'تجهیزات رسوب، اچینگ و مهندسی مواد ویفر',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Applied Materials.md'
    },
    'INTC': {
        'name': 'Intel',
        'role': 'معماری پردازنده سنتی x86 و توسعه کارخانجات تراشه‌سازی',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Intel.md'
    }
}

DASHBOARD_PATH = 'src/site/notes/داشبورد مالی نیمه‌هادی.md'

def fetch_data():
    data = []
    print("در حال دریافت داده‌های زنده از بازار سهام...")
    for ticker_symbol, meta in COMPANIES.items():
        try:
            ticker = yf.Ticker(ticker_symbol)
            info = ticker.info
            
            market_cap = info.get('marketCap', 0)
            revenue = info.get('totalRevenue', 0)
            gross_margin = info.get('grossMargins', 0.0)
            pe_ratio = info.get('trailingPE', None)
            
            data.append({
                'ticker': ticker_symbol,
                'name': meta['name'],
                'role': meta['role'],
                'file_path': meta['file_path'],
                'market_cap': market_cap,
                'revenue': revenue,
                'gross_margin': gross_margin,
                'pe_ratio': pe_ratio
            })
            print(f"✓ داده‌های {ticker_symbol} دریافت شد.")
        except Exception as e:
            print(f" خطا در دریافت {ticker_symbol}: {e}")
            
    # مرتب‌سازی نزولی بر اساس ارزش بازار
    data.sort(key=lambda x: x['market_cap'] if x['market_cap'] else 0, reverse=True)
    return data

def update_individual_notes(companies_data):
    for comp in companies_data:
        path = comp['file_path']
        if not os.path.exists(path):
            continue
            
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()

        match = re.match(r'^---\n(.*?)\n---\n(.*)', content, re.DOTALL)
        if match:
            frontmatter_str = match.group(1)
            body = match.group(2)
            try:
                fm = yaml.safe_load(frontmatter_str) or {}
            except Exception:
                fm = {}
        else:
            fm = {}
            body = content

        fm['market_cap_b'] = round(comp['market_cap'] / 1e9, 2) if comp['market_cap'] else None
        fm['revenue_ttm_b'] = round(comp['revenue'] / 1e9, 2) if comp['revenue'] else None
        fm['gross_margin_pct'] = round(comp['gross_margin'] * 100, 2) if comp['gross_margin'] else None
        fm['pe_ratio'] = round(comp['pe_ratio'], 2) if comp['pe_ratio'] else None
        fm['last_financial_update'] = datetime.utcnow().strftime('%Y-%m-%d')

        new_frontmatter = yaml.dump(fm, allow_unicode=True, sort_keys=False).strip()
        new_content = f"---\n{new_frontmatter}\n---\n{body}"

        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"بروزرسانی نوت اختصاصی: {path}")

def update_dashboard(companies_data):
    if not os.path.exists(DASHBOARD_PATH):
        print(f"فایل داشبورد در مسیر {DASHBOARD_PATH} پیدا نشد!")
        return

    now_str = datetime.utcnow().strftime('%Y-%m-%d %H:%M UTC')
    
    table_rows = []
    for rank, comp in enumerate(companies_data, 1):
        mcap = f"{comp['market_cap'] / 1e9:,.1f}" if comp['market_cap'] else "-"
        rev = f"{comp['revenue'] / 1e9:,.1f}" if comp['revenue'] else "-"
        margin = f"{comp['gross_margin'] * 100:.1f}%" if comp['gross_margin'] else "-"
        pe = f"{comp['pe_ratio']:.1f}" if comp['pe_ratio'] else "-"
        
        row = f"| {rank} | [[{comp['name']}]] | `{comp['ticker']}` | {comp['role']} | {mcap} | {rev} | {margin} | {pe} |"
        table_rows.append(row)
        
    table_content = "\n".join(table_rows)

    with open(DASHBOARD_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    # جایگزینی یا افزودن زمان بروزرسانی
    update_badge = f"> 🕒 **آخرین به‌روزرسانی زنده:** `{now_str}`\n"
    if "> 🕒 **آخرین به‌روزرسانی زنده:**" in content:
        content = re.sub(r'> 🕒 \*\*آخرین به‌روزرسانی زنده:\*\*.*?\n', update_badge, content)
    else:
        content = content.replace("### 🏛️ جدول مقایسه‌ای ارکان زنجیره ارزش\n", f"### 🏛️ جدول مقایسه‌ای ارکان زنجیره ارزش\n\n{update_badge}")

    # جایگزینی محتوای جدول
    pattern = r'(\| رتبه \| شرکت \| نماد \| نقش در زنجیره ارزش \| ارزش بازار \(\$B\) \| درآمد سالانه \(\$B\) \| حاشیه سود ناخالص \| P/E \|\n\|:---:\|:---:\|:---:\|:---\|:---:\|:---:\|:---:\|:---:\|\n)([\s\S]*?)(?=\n\n|\Z)'
    
    replacement = r'\g<1>' + table_content
    new_content = re.sub(pattern, replacement, content)

    with open(DASHBOARD_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("داشبورد اصلی مقایسه‌ای با موفقیت بازنویسی شد.")

if __name__ == '__main__':
    data = fetch_data()
    update_individual_notes(data)
    update_dashboard(data)
