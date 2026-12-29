import os
import re
import yfinance as yf
from datetime import datetime
import pytz

COMPANY_METRICS = {
    'NVDA': {'name': 'NVIDIA', 'slug': 'NVIDIA.md', 'country': '🇺🇸 آمریکا', 'gm': '75.1%', 'rd': '11.8%', 'sector': 'Fabless / GPU & AI'},
    'TSM': {'name': 'TSMC', 'slug': 'TSMC', 'country': '🇹🇼 تایوان', 'gm': '54.3%', 'rd': '8.2%', 'sector': 'Foundry / Manufacturing'},
    'AVGO': {'name': 'Broadcom', 'slug': 'Broadcom', 'country': '🇺🇸 آمریکا', 'gm': '62.5%', 'rd': '14.5%', 'sector': 'Fabless / Networking & AI'},
    'ASML': {'name': 'ASML', 'slug': 'ASML.md', 'country': '🇳🇱 هلند', 'gm': '51.3%', 'rd': '15.1%', 'sector': 'WFE / Lithography'},
    'AMD': {'name': 'AMD', 'slug': 'AMD', 'country': '🇺🇸 آمریکا', 'gm': '50.2%', 'rd': '23.4%', 'sector': 'Fabless / CPU & GPU'},
    'QCOM': {'name': 'Qualcomm', 'slug': 'Qualcomm', 'country': '🇺🇸 آمریکا', 'gm': '56.1%', 'rd': '22.3%', 'sector': 'Fabless / Mobile & SoC'},
    'AMAT': {'name': 'Applied Materials', 'slug': 'Applied Materials.md', 'country': '🇺🇸 آمریکا', 'gm': '47.4%', 'rd': '11.2%', 'sector': 'WFE / Deposition & Etch'},
    'TOELY': {'name': 'Tokyo Electron', 'slug': 'Tokyo Electron (TEL)', 'country': '🇯🇵 ژاپن', 'gm': '45.8%', 'rd': '11.5%', 'sector': 'WFE / Track & Thermal'},
    'LRCX': {'name': 'Lam Research', 'slug': 'Lam Research', 'country': '🇺🇸 آمریکا', 'gm': '48.0%', 'rd': '11.8%', 'sector': 'WFE / Etch & Clean'},
    'INTC': {'name': 'Intel', 'slug': 'Intel.md', 'country': '🇺🇸 آمریکا', 'gm': '39.2%', 'rd': '30.1%', 'sector': 'IDM / Processors'}
}

def format_market_cap(cap):
    if not cap: return "—"
    if cap >= 1e12: return f"${cap / 1e12:.2f}T"
    elif cap >= 1e9: return f"${cap / 1e9:.1f}B"
    return f"${cap:,.0f}"

def fetch_data():
    data = []
    for ticker, meta in COMPANY_METRICS.items():
        try:
            t = yf.Ticker(ticker)
            info = t.info
            price = info.get('currentPrice') or info.get('regularMarketPrice') or 0.0
            cap = info.get('marketCap') or 0
            pe = info.get('trailingPE')
            data.append({
                'ticker': ticker, 
                'name': meta['name'], 
                'slug': meta['slug'],
                'country': meta['country'], 
                'price': f"${price:.2f}",
                'market_cap': format_market_cap(cap), 
                'pe': f"{pe:.1f}" if pe else "—",
                'gm': meta['gm'], 
                'rd': meta['rd'], 
                'sector': meta['sector'], 
                'raw_cap': cap
            })
        except Exception as e:
            print(f"Error {ticker}: {e}")
    data.sort(key=lambda x: x['raw_cap'], reverse=True)
    return data

def generate_table(data):
    tz = pytz.timezone('Asia/Tehran')
    now = datetime.now(tz).strftime('%Y-%m-%d %H:%M')
    
    lines = [
        f"> [!INFO] **سیستم مانیتورینگ خودکار داده‌های مالی و بنیادی**",
        f"> این داشبورد وضعیت مالی، بازدهی و شدت نوآوری غول‌های زنجیره ارزش نیمه‌هادی را مانیتور می‌کند.",
        f"> **آخرین وضعیت همگام‌سازی:** بروزرسانی خودکار فعال است ({now} به وقت تهران)\n",
        f"### جدول مقایسه شرکت‌های شاخص زنجیره ارزش\n",
        f"| رتبه | شرکت | نماد | کشور | ارزش بازار | قیمت ($) | نسبت P/E | حاشیه سود ناخالص | سهم R&D از درآمد | بخش زنجیره ارزش |",
        f"| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |"
    ]
    
    for rank, item in enumerate(data, 1):
        link = f"<a href='/{item['slug']}'>{item['name']}</a>"
        lines.append(f"| {rank} | {link} | `{item['ticker']}` | {item['country']} | {item['market_cap']} | {item['price']} | {item['pe']} | {item['gm']} | {item['rd']} | {item['sector']} |")
    
    return "\n".join(lines)

def update_files():
    notes_dir = 'src/site/notes'
    data = fetch_data()
    if not data: return
    new_table = generate_table(data)
    
    for root, _, files in os.walk(notes_dir):
        for f in files:
            if f.endswith('.md'):
                path = os.path.join(root, f)
                try:
                    with open(path, 'r', encoding='utf-8') as file:
                        content = file.read()
                    
                    if 'جدول مقایسه شرکت‌های شاخص زنجیره ارزش' in content or 'جدول مقایسه شرکتهای شاخص زنجیره ارزش' in content:
                        pattern = r'(> \[!INFO\][\s\S]*?)(?=\n### 🗺|\n### راهنما|$)'
                        if re.search(pattern, content):
                            updated = re.sub(pattern, new_table + "\n\n", content)
                            with open(path, 'w', encoding='utf-8') as file:
                                file.write(updated)
                            print(f"Updated: {path}")
                except Exception as err:
                    print(f"Error {path}: {err}")

if __name__ == '__main__':
    update_files()
