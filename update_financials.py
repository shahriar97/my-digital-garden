

import os
import re
import yfinance as yf
from datetime import datetime
import pytz

COMPANY_METRICS = {
    'NVDA': {'name': 'NVIDIA', 'file': 'NVIDIA.md', 'country': '🇺🇸 آمریکا', 'gm': '75.1%', 'rd': '11.8%', 'sector': 'Fabless / GPU & AI'},
    'TSM':  {'name': 'TSMC', 'file': 'TSMC', 'country': '🇹🇼 تایوان', 'gm': '54.3%', 'rd': '8.2%', 'sector': 'Foundry / Manufacturing'},
    'AVGO': {'name': 'Broadcom', 'file': 'Broadcom', 'country': '🇺🇸 آمریکا', 'gm': '62.5%', 'rd': '14.5%', 'sector': 'Fabless / Networking & AI'},
    'ASML': {'name': 'ASML', 'file': 'ASML.md', 'country': '🇳🇱 هلند', 'gm': '51.3%', 'rd': '15.1%', 'sector': 'WFE / Lithography'},
    'AMD':  {'name': 'AMD', 'file': 'AMD', 'country': '🇺🇸 آمریکا', 'gm': '50.2%', 'rd': '23.4%', 'sector': 'Fabless / CPU & GPU'},
    'QCOM': {'name': 'Qualcomm', 'file': 'Qualcomm', 'country': '🇺🇸 آمریکا', 'gm': '56.1%', 'rd': '22.3%', 'sector': 'Fabless / Mobile & SoC'},
    'AMAT': {'name': 'Applied Materials', 'file': 'Applied-Materials.md', 'country': '🇺🇸 آمریکا', 'gm': '47.4%', 'rd': '11.2%', 'sector': 'WFE / Deposition & Etch'},
    'TOELY':{'name': 'Tokyo Electron', 'file': 'Tokyo-Electron-(TEL)', 'country': '🇯🇵 ژاپن', 'gm': '45.8%', 'rd': '11.5%', 'sector': 'WFE / Track & Thermal'},
    'LRCX': {'name': 'Lam Research', 'file': 'Lam-Research', 'country': '🇺🇸 آمریکا', 'gm': '48.0%', 'rd': '11.8%', 'sector': 'WFE / Etch & Clean'},
    'INTC': {'name': 'Intel', 'file': 'Intel.md', 'country': '🇺🇸 آمریکا', 'gm': '39.2%', 'rd': '30.1%', 'sector': 'IDM / Processors'}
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
                'file': meta['file'],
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
        # تگ لینک مستقیم HTML با رنگ مشخص، بدون اینکه وابستگی به مارک‌داون یا تداخل با جدول داشته باشد
        link_tag = f'<a href="{item["file"]}" style="color: #60a5fa; font-weight: bold; text-decoration: underline;">{item["name"]}</a>'
        rows.append(
            f"| {rank} | {link_tag} | `{item['ticker']}` | {item['country']} | "
            f"{item['market_cap']} | {item['price']} | {item['pe']} | {item['gm']} | {item['rd']} | {item['sector']} |"
        )
    
    return header + "\n".join(rows)

def update_file():
    notes_dir = 'src/site/notes'
    target_files = []
    
    # پیدا کردن تمامی فایل‌هایی که نامشان داشبورد نیمه‌هادی است تا مطمئن شویم فایل فعال روی سایت حتماً تغییر می‌کند
    for root, dirs, files in os.walk(notes_dir):
        for f in files:
            if 'داشبورد' in f and 'نیمه' in f and f.endswith('.md'):
                target_files.append(os.path.join(root, f))
                
    if not target_files:
        print("Target markdown file not found!")
        return

    data = fetch_data()
    if not data:
        print("No market data fetched.")
        return

    new_table = generate_table(data)

    for target_path in target_files:
        print(f"Updating file: {target_path}")
        with open(target_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # جایگزینی کل جدول از شروع کال‌اوت INFO تا انتهای ردیف‌های جدول
        pattern = r'(> \[!INFO\][\s\S]*?)(?=### 🗺|### راهنما|$)'
        if re.search(pattern, content):
            updated_content = re.sub(pattern, new_table + "\n\n", content)
            with open(target_path, 'w', encoding='utf-8') as f:
                f.write(updated_content)
            print(f"Updated: {target_path}")

if __name__ == '__main__':
    update_file()

 
