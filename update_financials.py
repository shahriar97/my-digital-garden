import os
import re
from datetime import datetime
import yaml
import yfinance as yf

TICKER_MAP = {
    "NVIDIA": "NVDA",
    "TSMC": "TSM",
    "ASML": "ASML",
    "Broadcom": "AVGO",
    "Qualcomm": "QCOM",
    "AMD": "AMD",
    "Intel": "INTC",
    "Arm Holdings": "ARM",
    "Applied Materials": "AMAT",
    "Lam Research": "LRCX",
    "KLA Corporation": "KLAC",
    "Tokyo Electron": "8035.T",
    "Tokyo Electron (TEL)": "8035.T",
    "SK Hynix": "000660.KS",
    "Samsung Electronics": "005930.KS",
    "Marvell Technology": "MRVL",
    "Cisco Systems": "CSCO",
    "Canon": "CAJ",
    "Nikon": "NINOY",
}

# اگر فایل‌های یادداشت داخل پوشه content هستند:
NOTES_DIR = "./content" if os.path.exists("./content") else "."

def get_financial_data(ticker_symbol):
    try:
        ticker = yf.Ticker(ticker_symbol)
        info = ticker.info
        market_cap = info.get("marketCap")
        revenue = info.get("totalRevenue")
        gross_margin = info.get("grossMargins")
        pe_ratio = info.get("trailingPE")

        return {
            "market_cap_billion": round(market_cap / 1e9, 2) if market_cap else None,
            "revenue_ttm_billion": round(revenue / 1e9, 2) if revenue else None,
            "gross_margin": f"{round(gross_margin * 100, 1)}%" if gross_margin else None,
            "pe_ratio": round(pe_ratio, 2) if pe_ratio else None,
            "last_updated": datetime.today().strftime('%Y-%m-%d')
        }
    except Exception as e:
        print(f"Error {ticker_symbol}: {e}")
        return None

def update_file(filepath, ticker):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    frontmatter_match = re.match(r'^---\n(.*?)\n---\n(.*)$', content, re.DOTALL)
    if frontmatter_match:
        yaml_text = frontmatter_match.group(1)
        body = frontmatter_match.group(2)
        try:
            data = yaml.safe_load(yaml_text) or {}
        except Exception:
            data = {}
    else:
        data = {}
        body = content

    metrics = get_financial_data(ticker)
    if not metrics:
        return

    data.update(metrics)
    data["ticker"] = ticker
    new_yaml = yaml.dump(data, default_flow_style=False, allow_unicode=True, sort_keys=False)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(f"---\n{new_yaml}---\n{body}")
    print(f"Updated {filepath}")

def main():
    for root, _, files in os.walk(NOTES_DIR):
        for file in files:
            if not file.endswith(".md"):
                continue
            name = file.replace(".md", "").strip()
            if name in TICKER_MAP:
                update_file(os.path.join(root, file), TICKER_MAP[name])

if __name__ == "__main__":
    main()
