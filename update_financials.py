import os
import re
from datetime import datetime
import zoneinfo  # برای تنظیم دقیق ساعت تهران
import yfinance as yf
import yaml

# لیست ۱۰ شرکت کلیدی زنجیره ارزش نیمه‌هادی (با نمادهای دلاری همگن)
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
    'AVGO': {
        'name': 'Broadcom',
        'role': 'زیرساخت شبکه و تراشه‌های سفارشی AI (ASIC)',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Broadcom.md'
    },
    'ASML': {
        'name': 'ASML',
        'role': 'انحصار ماشین‌آلات لیتوگرافی EUV',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/ASML.md'
    },
    'AMD': {
        'name': 'AMD',
        'role': 'پردازنده‌های دیتاسنتر، شتاب‌دهنده‌ها و CPU',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/AMD.md'
    },
    'QCOM': {
        'name': 'Qualcomm',
        'role': 'رهبر تراشه‌های موبایل، مودم 5G و هوش مصنوعی لبه',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Qualcomm.md'
    },
    'AMAT': {
        'name': 'Applied Materials',
        'role': 'تجهیزات رسوب، اچینگ و مهندسی مواد ویفر',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Applied Materials.md'
    },
    'LRCX': {
        'name': 'Lam Research',
        'role': 'تجهیزات تخصصی اچینگ در حافظه‌های پیشرفته',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Lam Research.md'
    },
    'INTC': {
        'name': 'Intel',
        'role': 'تولیدکننده یکپارچه (IDM) و در حال گذار به فاندری',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Intel.md'
    },
    'TOELY': {
        'name': 'Tokyo Electron (TEL)',
        'role': 'تجهیزات پوشش‌دهی و توسعه فتورزیست (Track & Etch)',
        'file_path': 'src/site/notes/Companies- Benchmark-02/هادی جهان/تجهیزات ساخت نیمه هادی/Tokyo Electron.md'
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
            
    # مرتب‌سازی نزولی بر اساس ارزش بازار دلاری
    data.sort(key=lambda x: x['market_cap'] if x['market_cap'] else 0, reverse=True)
    return data

def update_individual_notes(companies_data):
    # تنظیم تاریخ با منطقه زمانی تهران
    tehran_tz = zoneinfo.ZoneInfo("Asia/Tehran")
    today_str = datetime.now(tehran_tz).strftime('%Y-%m-%d')
    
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
        fm['last_financial_update'] = today_str

        new_frontmatter = yaml.dump(fm, allow_unicode=True, sort_keys=False).strip()
        new_content = f"---\n{new_frontmatter}\n---\n{body}"

        with open(path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"بروزرسانی نوت اختصاصی: {path}")

def update_dashboard(companies_data):
    if not os.path.exists(DASHBOARD_PATH):
        print(f"فایل داشبورد در مسیر {DASHBOARD_PATH} پیدا نشد!")
        return

    # ساعت دقیق به وقت تهران
    tehran_tz = zoneinfo.ZoneInfo("Asia/Tehran")
    tehran_now = datetime.now(tehran_tz).strftime('%Y-%m-%d ساعت %H:%M (به وقت تهران)')
    
    header = "| رتبه | شرکت | نماد | نقش در زنجیره ارزش | ارزش بازار ($B) | درآمد سالانه ($B) | حاشیه سود ناخالص | P/E |\n|:---:|:---:|:---:|:---|:---:|:---:|:---:|:---:|"
    
    table_rows = []
    for rank, comp in enumerate(companies_data, 1):
        mcap = f"${comp['market_cap'] / 1e9:,.1f}B" if comp['market_cap'] else "-"
        rev = f"${comp['revenue'] / 1e9:,.1f}B" if comp['revenue'] else "-"
        margin = f"{comp['gross_margin'] * 100:.1f}%" if comp['gross_margin'] else "-"
        pe = f"{comp['pe_ratio']:.1f}" if comp['pe_ratio'] else "-"
        
        row = f"| {rank} | [[{comp['name']}]] | `{comp['ticker']}` | {comp['role']} | {mcap} | {rev} | {margin} | {pe} |"
        table_rows.append(row)
        
    full_table = header + "\n" + "\n".join(table_rows)

    with open(DASHBOARD_PATH, 'r', encoding='utf-8') as f:
        content = f.read()

    update_badge = f"> 🕒 **آخرین به‌روزرسانی زنده:** `{tehran_now}`"

    # جدا کردن بخش‌های قبل از جدول و بازنویسی کامل جدول بدون باقی‌مانده‌های قدیمی
    target_header = "### 🏛️ جدول مقایسه‌ای ارکان زنجیره ارزش"
    if target_header in content:
        prefix = content.split(target_header)[0]
        new_content = f"{prefix}{target_header}\n\n{update_badge}\n\n{full_table}\n"
    else:
        new_content = f"{content}\n\n{target_header}\n\n{update_badge}\n\n{full_table}\n"

    with open(DASHBOARD_PATH, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("داشبورد با ساعت تهران و جدول تمیز بازنویسی شد.")

if __name__ == '__main__':
    data = fetch_data()
    update_individual_notes(data)
    update_dashboard(data)

