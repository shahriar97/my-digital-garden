import os
import re
import yfinance as yf
from datetime import datetime
import pytz

COMPANY_METRICS = {
    'NVDA': {'name': 'NVIDIA', 'note': 'NVIDIA', 'country': '🇺🇸 آمریکا', 'gm': '75.1%', 'rd': '11.8%', 'sector': 'Fabless / GPU & AI'},
    'TSM':  {'name': 'TSMC', 'note': 'TSMC', 'country': '🇹🇼 تایوان', 'gm': '54.3%', 'rd': '8.2%', 'sector': 'Foundry / Manufacturing'},
    'AVGO': {'name': 'Broadcom', 'note': 'Broadcom', 'country': '🇺🇸 آمریکا', 'gm': '62.5%', 'rd': '14.5%', 'sector': 'Fabless / Networking & AI'},
    'ASML': {'name': 'ASML', 'note': 'ASML', 'country': '🇳🇱 هلند', 'gm': '51.3%', 'rd': '15.1%', 'sector': 'WFE / Lithography'},
    'AMD':  {'name': 'AMD', 'note': 'AMD', 'country': '🇺🇸 آمریکا', 'gm': '50.2%', 'rd': '23.4%', 'sector': 'Fabless / CPU & GPU'},
    'QCOM': {'name': 'Qualcomm', 'note': 'Qualcomm', 'country': '🇺🇸 آمریکا', 'gm': '56.1%', 'rd': '22.3%', 'sector': 'Fabless / Mobile & SoC'},
    'AMAT': {'name': 'Applied Materials', 'note': 'Applied Materials', 'country': '🇺🇸 آمریکا', 'gm': '47.4%', 'rd': '11.2%', 'sector': 'WFE / Deposition & Etch'},
    'TOELY':{'name': 'Tokyo Electron', 'note': 'Tokyo Electron (TEL)', 'country': '🇯🇵 ژاپن', 'gm': '45.8%', 'rd': '11.5%', 'sector': 'WFE / Track & Thermal'},
    'LRCX': {'name': 'Lam Research', 'note': 'Lam Research', 'country': '🇺🇸 آمریکا', 'gm': '48.0%', 'rd': '11.8%', 'sector': 'WFE / Etch & Clean'},
    'INTC': {'name': 'Intel', 'note': 'Intel', 'country': '🇺🇸 آمریکا', 'gm': '39.2%', 'rd': '30.1%', 'sector': 'IDM / Processors'}
}

def format_market_cap(cap):
    if not cap:
        return "—"
    if cap >= 1e12:
        return f"${cap/1e12:.1f}T"
    elif cap >= 1e9:
        return f"${cap/1e9:.1f}B"
    return f"${cap/1e6:.1f}M"

def fetch_data():
    data = []
    for ticker, meta in COMPANY_METRICS.items():
        try:
            t = yf.Ticker(ticker)
            info = t.info
            price = info.get('currentPrice') or info.get('regularMarketPrice') or 0.0
            cap = info.get('marketCap') or 0
            pe = info.get('trailingPE')
            pe_str = f"{pe:.1f}" if pe else "—"
            
            data.append({
                'ticker': ticker,
                'name': meta['name'],
                'note': meta['note'],
                'country': meta['country'],
                'price': f"${price:.2f}",
                'market_cap': format_market_cap(cap),
                'pe': pe_str,
                'gm': meta['gm'],
                'rd': meta['rd'],
                'sector': meta['sector'],
                'raw_cap': cap
            })
        except Exception as e:
            print(f"Error fetching {ticker}: {e}")
            
    data.sort(key=lambda x: x['raw_cap'], reverse=True)
    return data

def generate_table(data):
    tehran_tz = pytz.timezone('Asia/Tehran')
    now_tehran = datetime.now(tehran_tz).strftime('%Y-%m-%d %H:%M')
    
    header = (
        f"> [!INFO] **سیستم مانیتورینگ خودکار داده‌های مالی و بنیادی**\n"
        f"> این داشبورد وضعیت مالی، بازدهی و شدت نوآوری غول‌های زنجیره ارزش نیمه‌هادی را مانیتور می‌کند.\n"
        f"> **آخرین وضعیت همگام‌سازی:** بروزرسانی خودکار فعال است ({now_tehran} به وقت تهران)\n\n"
        f"---\n\n"
        f"### جدول مقایسه شرکت‌های شاخص زنجیره ارزش\n\n"
        f"| رتبه | شرکت | نماد | کشور | ارزش بازار | قیمت ($) | نسبت P/E | حاشیه سود ناخالص | سهم R&D از درآمد | بخش زنجیره ارزش |\n"
        f"| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |\n"
    )
    
    rows = []
    for rank, item in enumerate(data, 1):
        # لینک استاندارد ابسیدین که پلاگین دیجیتال گاردن مستقیماً آن را تبدیل به صفحه داخلی می‌کند
        company_link = f"[[{item['note']}|{item['name']}]]"
        rows.append(
            f"| {rank} | {company_link} | `{item['ticker']}` | {item['country']} | "
            f"{item['market_cap']} | {item['price']} | {item['pe']} | {item['gm']} | {item['rd']} | {item['sector']} |"
        )
    
    return header + "\n".join(rows)

def update_all_matching_files():
    notes_dir = 'src/site/notes'
    data = fetch_data()
    if not data:
        print("No market data fetched.")
        return

    new_table = generate_table(data)
    updated_count = 0

    # اسکن تمام فایل‌های md داخل مخزن بر اساس محتوا (نه صرفاً اسم فایل)
    for root, dirs, files in os.walk(notes_dir):
        for f in files:
            if f.endswith('.md'):
                file_path = os.path.join(root, f)
                try:
                    with open(file_path, 'r', encoding='utf-8') as file:
                        content = file.read()
                    
                    # اگر این فایل شامل جدول مقایسه شرکت‌ها بود
                    if 'جدول مقایسه شرکت‌های شاخص زنجیره ارزش' in content or 'جدول مقایسه شرکتهای شاخص زنجیره ارزش' in content:
                        print(f"Target found: {file_path}")
                        
                        # جایگزینی بخش جدول
                        pattern = r'(> \[!INFO\][\s\S]*?)(?=### 🗺|### راهنما|$)'
                        if re.search(pattern, content):
                            updated_content = re.sub(pattern, new_table + "\n\n", content)
                            with open(file_path, 'w', encoding='utf-8') as file:
                                file.write(updated_content)
                            print(f"Successfully updated: {file_path}")
                            updated_count += 1
                except Exception as err:
                    print(f"Error reading {file_path}: {err}")

    print(f"Finished. Total files updated: {updated_count}")

if __name__ == '__main__':
    update_all_matching_files()
