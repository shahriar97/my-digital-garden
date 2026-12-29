
import os
import re
import urllib.parse
import yfinance as yf
from datetime import datetime
import pytz

COMPANY_METRICS = {
    'NVDA': {'name': 'NVIDIA', 'file_name': 'NVIDIA.md', 'country': '🇺🇸 آمریکا', 'gm': '75.1%', 'rd': '11.8%', 'sector': 'Fabless / GPU & AI'},
    'TSM': {'name': 'TSMC', 'file_name': 'TSMC.md', 'country': '🇹🇼 تایوان', 'gm': '54.3%', 'rd': '8.2%', 'sector': 'Foundry / Manufacturing'},
    'AVGO': {'name': 'Broadcom', 'file_name': 'Broadcom.md', 'country': '🇺🇸 آمریکا', 'gm': '62.5%', 'rd': '14.5%', 'sector': 'Fabless / Networking & AI'},
    'ASML': {'name': 'ASML', 'file_name': 'ASML.md', 'country': '🇳🇱 هلند', 'gm': '51.3%', 'rd': '15.1%', 'sector': 'WFE / Lithography'},
    'AMD': {'name': 'AMD', 'file_name': 'AMD.md', 'country': '🇺🇸 آمریکا', 'gm': '50.2%', 'rd': '23.4%', 'sector': 'Fabless / CPU & GPU'},
    'QCOM': {'name': 'Qualcomm', 'file_name': 'Qualcomm.md', 'country': '🇺🇸 آمریکا', 'gm': '56.1%', 'rd': '22.3%', 'sector': 'Fabless / Mobile & SoC'},
    'AMAT': {'name': 'Applied Materials', 'file_name': 'Applied Materials.md', 'country': '🇺🇸 آمریکا', 'gm': '47.4%', 'rd': '11.2%', 'sector': 'WFE / Deposition & Etch'},
    'TOELY': {'name': 'Tokyo Electron', 'file_name': 'Tokyo Electron.md', 'country': '🇯🇵 ژاپن', 'gm': '45.8%', 'rd': '11.5%', 'sector': 'WFE / Track & Thermal'},
    'LRCX': {'name': 'Lam Research', 'file_name': 'Lam Research.md', 'country': '🇺🇸 آمریکا', 'gm': '48.0%', 'rd': '11.8%', 'sector': 'WFE / Etch & Clean'},
    'INTC': {'name': 'Intel', 'file_name': 'Intel.md', 'country': '🇺🇸 آمریکا', 'gm': '39.2%', 'rd': '30.1%', 'sector': 'IDM / Processors'}
}

def format_market_cap(cap):
    if not cap:
        return "—"
    if cap >= 1e12:
        return f"${cap / 1e12:.2f}T"
    elif cap >= 1e9:
        return f"${cap / 1e9:.1f}B"
    return f"${cap:,.0f}"

def find_file_map(base_dir):
    file_map = {}
    for root, dirs, files in os.walk(base_dir):
        for f in files:
            if f.endswith('.md'):
                file_map[f.lower()] = os.path.join(root, f)
    return file_map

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
                'file_name': meta['file_name'],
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

def generate_table(data, target_file_path, file_map):
    tehran_tz = pytz.timezone('Asia/Tehran')
    now_tehran = datetime.now(tehran_tz).strftime('%Y-%m-%d %H:%M')
    target_dir = os.path.dirname(target_file_path)

    lines = [
        f"> [!INFO] **سیستم مانیتورینگ خودکار داده‌های مالی و بنیادی**",
        f"> این داشبورد وضعیت مالی، بازدهی و شدت نوآوری غول‌های زنجیره ارزش نیمه‌هادی را مانیتور می‌کند.",
        f"> **آخرین وضعیت همگام‌سازی:** بروزرسانی خودکار فعال است ({now_tehran} به وقت تهران)\n",
        f"### جدول مقایسه شرکت‌های شاخص زنجیره ارزش\n",
        f"| رتبه | شرکت | نماد | کشور | ارزش بازار | قیمت ($) | نسبت P/E | حاشیه سود ناخالص | سهم R&D از درآمد | بخش زنجیره ارزش |",
        f"| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
    ]

    for rank, item in enumerate(data, 1):
        target_path = file_map.get(item['file_name'].lower())
        if target_path:
            # محاسبه مسیر نسبی دقیق برای مرورگر
            rel_path = os.path.relpath(target_path, target_dir).replace('\\', '/')
            # اینکد کردن کاراکترهای خاص و فاصله‌ها برای لینک وب
            url_path = urllib.parse.quote(rel_path, safe='/#?=&')
            company_link = f"[{item['name']}]({url_path})"
        else:
            # در صورتی که فایل هنوز ایجاد نشده باشد
            company_link = item['name']

        lines.append(
            f"| {rank} | {company_link} | `{item['ticker']}` | {item['country']} | "
            f"{item['market_cap']} | {item['price']} | {item['pe']} | {item['gm']} | {item['rd']} | {item['sector']} |"
        )

    return "\n".join(lines)

def update_all_matching_files():
    notes_dir = 'src/site/notes'
    if not os.path.exists(notes_dir):
        print(f"Directory {notes_dir} not found.")
        return

    file_map = find_file_map(notes_dir)
    print(f"Found {len(file_map)} markdown files in notes.")

    data = fetch_data()
    if not data:
        print("No market data fetched.")
        return

    updated_count = 0

    for root, dirs, files in os.walk(notes_dir):
        for f in files:
            if f.endswith('.md'):
                file_path = os.path.join(root, f)
                try:
                    with open(file_path, 'r', encoding='utf-8') as file:
                        content = file.read()

                    if 'جدول مقایسه شرکت‌های شاخص زنجیره ارزش' in content or 'جدول مقایسه شرکتهای شاخص زنجیره ارزش' in content:
                        print(f"Target found: {file_path}")
                        new_table = generate_table(data, file_path, file_map)
                        pattern = r'(> \[!INFO\][\s\S]*?)(?=\n### 🗺|\n### راهنما|$)'
                        if re.search(pattern, content):
                            updated_content = re.sub(pattern, new_table + "\n\n", content)
                            with open(file_path, 'w', encoding='utf-8') as file:
                                file.write(updated_content)
                            print(f"Successfully updated: {file_path}")
                            updated_count += 1
                except Exception as err:
                    print(f"Error updating {file_path}: {err}")

    print(f"Finished. Total files updated: {updated_count}")

if __name__ == '__main__':
    update_all_matching_files()
