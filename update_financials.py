
import os
import glob
import yfinance as yf
import yaml

# نگاشت نام فایل‌ها و پوشه‌ها به نماد بورسی شرکت‌ها
TICKERS = {
    'ASML': 'ASML',
    'Tokyo Electron (TEL)': '8035.T',
    'NVIDIA': 'NVDA',
    'TSMC': 'TSM',
    'Broadcom': 'AVGO',
    'AMD': 'AMD',
    'Qualcomm': 'QCOM',
    'Applied Materials': 'AMAT',
    'Lam Research': 'LRCX',
    'Intel': 'INTC',
}

ROLE_MAP = {
    'NVDA': 'پیشرو شتاب‌دهنده‌های هوش مصنوعی و GPU',
    'TSM': 'غول انحصاری تولید قراردادی تراشه‌های پیشرفته',
    'AVGO': 'تراشه‌های سفارشی AI و شبکه ارتباطی دیتا‌سنتر',
    'ASML': 'انحصار مطلق ماشین‌آلات لیتوگرافی EUV',
    'AMD': 'رقیب مستقیم پردازنده‌های دیتا‌سنتر و GPU',
    'QCOM': 'رهبر تراشه‌های موبایل و ارتباطات 5G',
    'AMAT': 'تجهیزات حیاتی لایه‌نشانی و قلم‌زنی ویفر',
    '8035.T': 'تجهیزات پوشش‌دهی و توسعه فتورزیست',
    'LRCX': 'تجهیزات تخصصی اچینگ در حافظه‌های پیشرفته',
    'INTC': 'تولیدکننده یکپارچه (IDM) در حال گذار به فاندری'
}

def format_num(val, divisor=1e9, prefix='$', suffix='B'):
    if val is None or val == 'N/A':
        return '—'
    try:
        return f"{prefix}{val / divisor:,.1f}{suffix}"
    except:
        return '—'

def get_stats():
    data = {}
    for name, symbol in TICKERS.items():
        try:
            print(f"Fetching data for {name} ({symbol})...")
            tk = yf.Ticker(symbol)
            info = tk.info
            data[name] = {
                'symbol': symbol,
                'market_cap': info.get('marketCap'),
                'revenue_ttm': info.get('totalRevenue'),
                'gross_margin': info.get('grossMargins'),
                'pe_ratio': info.get('trailingPE')
            }
        except Exception as e:
            print(f"Error for {name}: {e}")
    return data

def update_markdown_files(stats):
    md_files = glob.glob('src/site/notes/**/*.md', recursive=True)
    for filepath in md_files:
        filename = os.path.basename(filepath)
        for name, data in stats.items():
            if name.lower() in filename.lower() and not filename.startswith('داشبورد'):
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                if content.startswith('---'):
                    parts = content.split('---', 2)
                    try:
                        frontmatter = yaml.safe_load(parts[1]) or {}
                    except Exception:
                        continue
                    
                    frontmatter['market_cap'] = format_num(data['market_cap'])
                    frontmatter['revenue_ttm'] = format_num(data['revenue_ttm'])
                    frontmatter['gross_margin'] = f"{data['gross_margin']*100:.1f}%" if data.get('gross_margin') else '—'
                    frontmatter['pe_ratio'] = round(data['pe_ratio'], 1) if data.get('pe_ratio') else '—'

                    new_yaml = yaml.dump(frontmatter, allow_unicode=True, sort_keys=False)
                    new_content = f"---\n{new_yaml}---{parts[2]}"
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(new_content)
                    print(f"Updated metadata for {filename}")

def update_dashboard_table(stats):
    dashboard_files = glob.glob('src/site/notes/**/داشبورد*.md', recursive=True)
    if not dashboard_files:
        return
    dash_path = dashboard_files[0]
    
    # مرتب‌سازی بر اساس ارزش بازار نزولی
    sorted_companies = sorted(
        stats.items(),
        key=lambda x: x[1].get('market_cap') or 0,
        reverse=True
    )

    table_rows = [
        "| رتبه | شرکت | نماد | نقش در زنجیره ارزش | ارزش بازار | درآمد سالانه | حاشیه سود ناخالص | P/E |",
        "| :---: | :--- | :---: | :--- | :---: | :---: | :---: | :---: |"
    ]

    for rank, (name, d) in enumerate(sorted_companies, 1):
        mcap = format_num(d['market_cap'])
        rev = format_num(d['revenue_ttm'])
        gm = f"{d['gross_margin']*100:.1f}%" if d.get('gross_margin') else '—'
        pe = f"{d['pe_ratio']:.1f}" if d.get('pe_ratio') else '—'
        role = ROLE_MAP.get(d['symbol'], '—')
        table_rows.append(f"| {rank} | [[{name}]] | `{d['symbol']}` | {role} | {mcap} | {rev} | {gm} | {pe} |")

    table_content = "\n".join(table_rows)

    with open(dash_path, 'r', encoding='utf-8') as f:
        text = f.read()

    # جایگزینی بخش جدول
    header_marker = "### 🏛️ جدول مقایسه‌ای ارکان زنجیره ارزش"
    footer_marker = "---"

    if header_marker in text:
        parts = text.split(header_marker)
        after_header = parts[1]
        if footer_marker in after_header:
            footer_part = after_header.split(footer_marker, 1)[1]
            new_dash_content = f"{parts[0]}{header_marker}\n\n{table_content}\n\n---{footer_part}"
            with open(dash_path, 'w', encoding='utf-8') as f:
                f.write(new_dash_content)
            print(f"Updated dashboard table at {dash_path}")

if __name__ == '__main__':
    data = get_stats()
    update_markdown_files(data)
    update_dashboard_table(data)
