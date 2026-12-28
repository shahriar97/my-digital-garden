import os
import re
from datetime import datetime, timezone, timedelta
import yfinance as yf
import yaml

# تعریف شرکت‌ها همراه با نام فایل و لایه زنجیره ارزش
COMPANIES = {
    'NVDA': {
        'name': 'NVIDIA',
        'filename': 'NVIDIA.md',
        'sector': 'طراحی بدون کارخانه (Fabless)',
        'role': 'پیشرو شتاب‌دهنده‌های هوش مصنوعی و GPU'
    },
    'TSM': {
        'name': 'TSMC',
        'filename': 'TSMC.md',
        'sector': 'ریخته‌گری (Foundry)',
        'role': 'غول انحصاری تولید قراردادی پیشرفته'
    },
    'AVGO': {
        'name': 'Broadcom',
        'filename': 'Broadcom.md',
        'sector': 'طراحی بدون کارخانه (Fabless)',
        'role': 'زیرساخت شبکه و تراشه‌های سفارشی AI'
    },
    'ASML': {
        'name': 'ASML',
        'filename': 'ASML.md',
        'sector': 'تجهیزات ساخت (WFE)',
        'role': 'انحصار مطلق ماشین‌آلات لیتوگرافی EUV'
    },
    'AMD': {
        'name': 'AMD',
        'filename': 'AMD.md',
        'sector': 'طراحی بدون کارخانه (Fabless)',
        'role': 'پردازنده‌های دیتاسنتر، شتاب‌دهنده‌ها و CPU'
    },
    'QCOM': {
        'name': 'Qualcomm',
        'filename': 'Qualcomm.md',
        'sector': 'طراحی بدون کارخانه (Fabless)',
        'role': 'رهبر تراشه‌های موبایل، مودم 5G و AI لبه'
    },
    'AMAT': {
        'name': 'Applied Materials',
        'filename': 'Applied Materials.md',
        'sector': 'تجهیزات ساخت (WFE)',
        'role': 'تجهیزات رسوب، اچینگ و مهندسی مواد ویفر'
    },
    'LRCX': {
        'name': 'Lam Research',
        'filename': 'Lam Research.md',
        'sector': 'تجهیزات ساخت (WFE)',
        'role': 'تجهیزات تخصصی اچینگ در حافظه‌های پیشرفته'
    },
    'INTC': {
        'name': 'Intel',
        'filename': 'Intel.md',
        'sector': 'تولیدکننده یکپارچه (IDM)',
        'role': 'تولیدکننده یکپارچه پردازنده و فاندری'
    },
    'TOELY': {
        'name': 'Tokyo Electron (TEL)',
        'filename': 'Tokyo Electron.md',
        'sector': 'تجهیزات ساخت (WFE)',
        'role': 'تجهیزات پوشش‌دهی و توسعه فتورزیست (Track)'
    }
}

DASHBOARD_PATH = 'src/site/notes/داشبورد مالی نیمه‌هادی.md'
SEARCH_ROOT = 'src/site/notes'

def find_file(filename, search_dir):
    """جستجوی خودکار و داینامیک فایل در تمام زیرپوشه‌های نوت‌ها"""
    for root, dirs, files in os.walk(search_dir):
        if filename in files:
            return os.path.join(root, filename)
    return None

def fetch_data():
    data = []
    print("در حال دریافت داده‌های مالی زنده...")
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
                'filename': meta['filename'],
                'sector': meta['sector'],
                'role': meta['role'],
                'market_cap': market_cap,
                'revenue': revenue,
                'gross_margin': gross_margin,
                'pe_ratio': pe_ratio
            })
            print(f"✓ داده‌های {ticker_symbol} دریافت شد.")
        except Exception as e:
            print(f" خطا در دریافت {ticker_symbol}: {e}")
            
    data.sort(key=lambda x: x['market_cap'] if x['market_cap'] else 0, reverse=True)
    return data

def update_individual_notes(companies_data):
    tehran_offset = timezone(timedelta(hours=3, minutes=30))
    today_tehran = datetime.now(tehran_offset).strftime('%Y-%m-%d')
    
    for comp in companies_data:
        actual_path = find_file(comp['filename'], SEARCH_ROOT)
        if not actual_path:
            print(f"⚠️ فایل {comp['filename']} در هیچ پوشه‌ای پیدا نشد.")
            continue
            
        with open(actual_path, 'r', encoding='utf-8') as f:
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
        fm['last_financial_update'] = today_tehran

        new_frontmatter = yaml.dump(fm, allow_unicode=True, sort_keys=False).strip()
        new_content = f"---\n{new_frontmatter}\n---\n{body}"

        with open(actual_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"بروزرسانی فایل در مسیر: {actual_path}")

def update_dashboard(companies_data):
    if not os.path.exists(DASHBOARD_PATH):
        print("داشبورد یافت نشد!")
        return

    tehran_offset = timezone(timedelta(hours=3, minutes=30))
    now_tehran = datetime.now(tehran_offset).strftime('%Y-%m-%d ساعت %H:%M به وقت تهران')
    
    # اضافه شدن ستون لایه زنجیره ارزش متناسب با دسته‌بندی ابسیدین شما
    header = "| رتبه | شرکت | نماد | لایه زنجیره ارزش | نقش و تخصص | ارزش بازار | درآمد سالانه | حاشیه سود ناخالص | P/E |\n|:---:|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---:|"
    
    table_rows = []
    for rank, comp in enumerate(companies_data, 1):
        mcap = f"${comp['market_cap'] / 1e9:,.1f}B" if comp['market_cap'] else "-"
        rev = f"${comp['revenue'] / 1e9:,.1f}B" if comp['revenue'] else "-"
        margin = f"{comp['gross_margin'] * 100:.1f}%" if comp['gross_margin'] else "-"
        pe = f"{comp['pe_ratio']:.1f}" if comp['pe_ratio'] else "-"
        
        row = f"| {rank} | [[{comp['name']}]] | `{comp['ticker']}` | {comp['sector']} | {comp['role']} | {mcap} | {rev} | {margin} | {pe} |"
        table_rows.append(row)
        
    full_table = header + "\n" + "\n".join(table_rows)

    with open(DASHBOARD_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    update_badge = f"> 🕒 **آخرین به‌روزرسانی زنده:** `{now_tehran}`"

    target_header = "### 🏛️ جدول مقایسه‌ای ارکان زنجیره ارزش"
    if target_header in content:
        prefix = content.split(target_header)[0]
        new_content = f"{prefix}{target_header}\n\n{update_badge}\n\n{full_table}\n"
    else:
        new_content = f"{content}\n\n{target_header}\n\n{update_badge}\n\n{full_table}\n"

    with open(DASHBOARD_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("داشبورد با دسته‌بندی دقیق بازنویسی شد.")

if __name__ == '__main__':
    data = fetch_data()
    update_individual_notes(data)
    update_dashboard(data)
