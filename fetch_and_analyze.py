import os
import json
import time
from datetime import datetime, timedelta, timezone
import requests
import yfinance as yf
from google import genai
from google.genai import types
from groq import Groq

SUPABASE_URL = os.environ["SUPABASE_URL"].strip().rstrip("/")
SUPABASE_SECRET_KEY = os.environ["SUPABASE_SECRET_KEY"].strip()
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"].strip()
GROQ_API_KEY = os.environ["GROQ_API_KEY"].strip()
FINNHUB_API_KEY = os.environ["FINNHUB_API_KEY"].strip()

FINNHUB_HOST = "https://finnhub.io"

ASSETS = (
    # Tech & AI USA (14)
    {"ticker": "AAPL", "source": "finnhub_company", "symbol": "AAPL", "name": "Apple Inc.", "category": "Tech & AI"},
    {"ticker": "MSFT", "source": "finnhub_company", "symbol": "MSFT", "name": "Microsoft Corp.", "category": "Tech & AI"},
    {"ticker": "NVDA", "source": "finnhub_company", "symbol": "NVDA", "name": "Nvidia Corp.", "category": "Tech & AI"},
    {"ticker": "GOOGL", "source": "finnhub_company", "symbol": "GOOGL", "name": "Alphabet Inc.", "category": "Tech & AI"},
    {"ticker": "AMZN", "source": "finnhub_company", "symbol": "AMZN", "name": "Amazon.com Inc.", "category": "Tech & AI"},
    {"ticker": "META", "source": "finnhub_company", "symbol": "META", "name": "Meta Platforms", "category": "Tech & AI"},
    {"ticker": "TSLA", "source": "finnhub_company", "symbol": "TSLA", "name": "Tesla Inc.", "category": "Tech & AI"},
    {"ticker": "PLTR", "source": "finnhub_company", "symbol": "PLTR", "name": "Palantir Technologies", "category": "Tech & AI"},
    {"ticker": "ORCL", "source": "finnhub_company", "symbol": "ORCL", "name": "Oracle Corp.", "category": "Tech & AI"},
    {"ticker": "CRM", "source": "finnhub_company", "symbol": "CRM", "name": "Salesforce Inc.", "category": "Tech & AI"},
    {"ticker": "NFLX", "source": "finnhub_company", "symbol": "NFLX", "name": "Netflix Inc.", "category": "Tech & AI"},
    {"ticker": "ADBE", "source": "finnhub_company", "symbol": "ADBE", "name": "Adobe Inc.", "category": "Tech & AI"},
    {"ticker": "UBER", "source": "finnhub_company", "symbol": "UBER", "name": "Uber Technologies", "category": "Tech & AI"},
    {"ticker": "SNOW", "source": "finnhub_company", "symbol": "SNOW", "name": "Snowflake Inc.", "category": "Tech & AI"},
    # Semiconduttori (8)
    {"ticker": "AMD", "source": "finnhub_company", "symbol": "AMD", "name": "AMD Inc.", "category": "Semiconduttori"},
    {"ticker": "INTC", "source": "finnhub_company", "symbol": "INTC", "name": "Intel Corp.", "category": "Semiconduttori"},
    {"ticker": "AVGO", "source": "finnhub_company", "symbol": "AVGO", "name": "Broadcom Inc.", "category": "Semiconduttori"},
    {"ticker": "QCOM", "source": "finnhub_company", "symbol": "QCOM", "name": "Qualcomm Inc.", "category": "Semiconduttori"},
    {"ticker": "MU", "source": "finnhub_company", "symbol": "MU", "name": "Micron Technology", "category": "Semiconduttori"},
    {"ticker": "ARM", "source": "finnhub_company", "symbol": "ARM", "name": "Arm Holdings", "category": "Semiconduttori"},
    {"ticker": "TSM", "source": "finnhub_company", "symbol": "TSM", "name": "TSMC (Taiwan)", "category": "Semiconduttori"},
    {"ticker": "ASML", "source": "finnhub_company", "symbol": "ASML", "name": "ASML Holding (EU)", "category": "Semiconduttori"},
    # Finanza & Banche (10)
    {"ticker": "JPM", "source": "finnhub_company", "symbol": "JPM", "name": "JPMorgan Chase", "category": "Finanza"},
    {"ticker": "GS", "source": "finnhub_company", "symbol": "GS", "name": "Goldman Sachs", "category": "Finanza"},
    {"ticker": "BAC", "source": "finnhub_company", "symbol": "BAC", "name": "Bank of America", "category": "Finanza"},
    {"ticker": "MS", "source": "finnhub_company", "symbol": "MS", "name": "Morgan Stanley", "category": "Finanza"},
    {"ticker": "V", "source": "finnhub_company", "symbol": "V", "name": "Visa Inc.", "category": "Finanza"},
    {"ticker": "MA", "source": "finnhub_company", "symbol": "MA", "name": "Mastercard Inc.", "category": "Finanza"},
    {"ticker": "BLK", "source": "finnhub_company", "symbol": "BLK", "name": "BlackRock Inc.", "category": "Finanza"},
    {"ticker": "BRK.B", "source": "finnhub_company", "symbol": "BRK.B", "name": "Berkshire Hathaway", "category": "Finanza"},
    {"ticker": "UCG.MI", "source": "yfinance", "symbol": "UCG.MI", "name": "UniCredit (IT)", "category": "Finanza"},
    {"ticker": "ISP.MI", "source": "yfinance", "symbol": "ISP.MI", "name": "Intesa Sanpaolo (IT)", "category": "Finanza"},
    # Europa & Italia (10)
    {"ticker": "RACE.MI", "source": "yfinance", "symbol": "RACE.MI", "name": "Ferrari (IT)", "category": "Europa"},
    {"ticker": "ENI.MI", "source": "yfinance", "symbol": "ENI.MI", "name": "Eni S.p.A. (IT)", "category": "Europa"},
    {"ticker": "ENEL.MI", "source": "yfinance", "symbol": "ENEL.MI", "name": "Enel S.p.A. (IT)", "category": "Europa"},
    {"ticker": "STLAM.MI", "source": "yfinance", "symbol": "STLAM.MI", "name": "Stellantis (EU)", "category": "Europa"},
    {"ticker": "MC.PA", "source": "yfinance", "symbol": "MC.PA", "name": "LVMH (Francia)", "category": "Europa"},
    {"ticker": "SAP.DE", "source": "yfinance", "symbol": "SAP.DE", "name": "SAP SE (Germania)", "category": "Europa"},
    {"ticker": "SIE.DE", "source": "yfinance", "symbol": "SIE.DE", "name": "Siemens AG (Germania)", "category": "Europa"},
    {"ticker": "NVO", "source": "finnhub_company", "symbol": "NVO", "name": "Novo Nordisk (EU)", "category": "Europa"},
    {"ticker": "AZN", "source": "finnhub_company", "symbol": "AZN", "name": "AstraZeneca (UK)", "category": "Europa"},
    {"ticker": "SHEL", "source": "finnhub_company", "symbol": "SHEL", "name": "Shell plc (UK/EU)", "category": "Europa"},
    # Asia (6)
    {"ticker": "BABA", "source": "finnhub_company", "symbol": "BABA", "name": "Alibaba Group (Cina)", "category": "Asia"},
    {"ticker": "JD", "source": "finnhub_company", "symbol": "JD", "name": "JD.com (Cina)", "category": "Asia"},
    {"ticker": "SONY", "source": "finnhub_company", "symbol": "SONY", "name": "Sony Group (Giappone)", "category": "Asia"},
    {"ticker": "TM", "source": "finnhub_company", "symbol": "TM", "name": "Toyota Motor (Giappone)", "category": "Asia"},
    {"ticker": "9988.HK", "source": "yfinance", "symbol": "9988.HK", "name": "Alibaba HK (Hong Kong)", "category": "Asia"},
    {"ticker": "005930.KS", "source": "yfinance", "symbol": "005930.KS", "name": "Samsung Electronics (Corea)", "category": "Asia"},
    # Energia, Salute & Consumo (8)
    {"ticker": "XOM", "source": "finnhub_company", "symbol": "XOM", "name": "Exxon Mobil", "category": "Energia"},
    {"ticker": "CVX", "source": "finnhub_company", "symbol": "CVX", "name": "Chevron Corp.", "category": "Energia"},
    {"ticker": "LLY", "source": "finnhub_company", "symbol": "LLY", "name": "Eli Lilly", "category": "Salute"},
    {"ticker": "JNJ", "source": "finnhub_company", "symbol": "JNJ", "name": "Johnson & Johnson", "category": "Salute"},
    {"ticker": "UNH", "source": "finnhub_company", "symbol": "UNH", "name": "UnitedHealth Group", "category": "Salute"},
    {"ticker": "WMT", "source": "finnhub_company", "symbol": "WMT", "name": "Walmart Inc.", "category": "Consumo"},
    {"ticker": "KO", "source": "finnhub_company", "symbol": "KO", "name": "Coca-Cola Co.", "category": "Consumo"},
    {"ticker": "MCD", "source": "finnhub_company", "symbol": "MCD", "name": "McDonald's Corp.", "category": "Consumo"},
    # Indici, Materie Prime & Crypto (10)
    {"ticker": "SPY", "source": "finnhub_company", "symbol": "SPY", "name": "S&P 500 ETF", "category": "Indici"},
    {"ticker": "QQQ", "source": "finnhub_company", "symbol": "QQQ", "name": "Nasdaq 100 ETF", "category": "Indici"},
    {"ticker": "IWM", "source": "finnhub_company", "symbol": "IWM", "name": "Russell 2000 ETF", "category": "Indici"},
    {"ticker": "FTSEMIB.MI", "source": "yfinance", "symbol": "FTSEMIB.MI", "name": "FTSE MIB Milano", "category": "Indici"},
    {"ticker": "XAU", "source": "finnhub_general", "keywords": ("gold", "bullion", "xau", "precious"), "fallback_yf": "GC=F", "name": "Oro (Gold)", "category": "Materie Prime"},
    {"ticker": "XAG", "source": "finnhub_general", "keywords": ("silver", "xag", "precious"), "fallback_yf": "SI=F", "name": "Argento (Silver)", "category": "Materie Prime"},
    {"ticker": "WTI", "source": "finnhub_general", "keywords": ("oil", "crude", "wti", "opec"), "fallback_yf": "CL=F", "name": "Petrolio WTI", "category": "Materie Prime"},
    {"ticker": "BTC", "source": "finnhub_crypto", "keywords": ("bitcoin", "btc"), "fallback_yf": "BTC-USD", "name": "Bitcoin", "category": "Crypto"},
    {"ticker": "ETH", "source": "finnhub_crypto", "keywords": ("ethereum", "eth"), "fallback_yf": "ETH-USD", "name": "Ethereum", "category": "Crypto"},
    {"ticker": "SOL", "source": "finnhub_crypto", "keywords": ("solana", "sol"), "fallback_yf": "SOL-USD", "name": "Solana", "category": "Crypto"},
)

SYSTEM_PROMPT = """Sei un analista finanziario senior. Analizza esclusivamente le notizie fornite degli ultimi 3 giorni sull'asset indicato.
Regole obbligatorie:
1. Tono 100% informativo, oggettivo ed educativo. NON dare mai consigli di acquisto/vendita o parole come 'compra', 'vendi', 'segnale'.
2. Rispondi ESCLUSAMENTE con un oggetto JSON valido con questa struttura esatta:
{
  "trend": "BULLISH" | "NEUTRAL" | "BEARISH",
  "score": <numero intero da -100 a 100>,
  "summary": "<sintesi chiara in italiano di 3-4 frasi sui driver principali emersi dalle notizie>"
}"""

def fetch_yfinance_news(yf_symbol, max_items=6):
    articles = list()
    sources = list()
    try:
        ticker_obj = yf.Ticker(yf_symbol)
        news_list = ticker_obj.news or ()
        for item in news_list:
            if len(articles) >= max_items:
                break
            content = item.get("content") if isinstance(item.get("content"), dict) else item
            title = (content.get("title") or "").strip()
            summary = (content.get("summary") or content.get("description") or "").strip()
            provider = content.get("provider") if isinstance(content.get("provider"), dict) else {}
            source_name = provider.get("displayName") or content.get("publisher") or "Yahoo Finance"
            canon = content.get("canonicalUrl") if isinstance(content.get("canonicalUrl"), dict) else {}
            link = canon.get("url") or content.get("link") or ""
            if not title:
                continue
            articles.append(f"- ({source_name}) {title}: {summary[:120]}")
            sources.append({"title": title, "source": source_name, "url": link})
    except Exception as e:
        print(f"Avviso yfinance su {yf_symbol}: {e}")
    return "\n".join(articles), sources

def fetch_recent_news(asset, max_items=6):
    today = datetime.now(timezone.utc).date()
    three_days_ago = today - timedelta(days=3)
    src = asset.get("source")

    if src == "yfinance":
        return fetch_yfinance_news(asset.get("symbol"), max_items=max_items)

    items = list()
    try:
        if src == "finnhub_company":
            url = "/".join((FINNHUB_HOST, "api", "v1", "company-news"))
            params = {
                "symbol": asset.get("symbol"),
                "from": three_days_ago.strftime("%Y-%m-%d"),
                "to": today.strftime("%Y-%m-%d"),
                "token": FINNHUB_API_KEY,
            }
            resp = requests.get(url, params=params, timeout=20)
            resp.raise_for_status()
            items = resp.json() or list()
        else:
            category = "crypto" if src == "finnhub_crypto" else "general"
            url = "/".join((FINNHUB_HOST, "api", "v1", "news"))
            params = {"category": category, "token": FINNHUB_API_KEY}
            resp = requests.get(url, params=params, timeout=20)
            resp.raise_for_status()
            raw_items = resp.json() or list()
            kws = asset.get("keywords", ())
            for it in raw_items:
                text_blob = f"{it.get('headline', '')} {it.get('summary', '')}".lower()
                if any(k in text_blob for k in kws):
                    items.append(it)
    except Exception as e:
        print(f"Avviso Finnhub su {asset.get('ticker')}: {e}")

    articles = list()
    sources = list()
    for it in items:
        if len(articles) >= max_items:
            break
        headline = (it.get("headline") or "").strip()
        summary = (it.get("summary") or "").strip()
        source_name = it.get("source") or "Finnhub"
        link = it.get("url") or ""
        if not headline:
            continue
        articles.append(f"- ({source_name}) {headline}: {summary[:120]}")
        sources.append({"title": headline, "source": source_name, "url": link})

    if not articles:
        fb_sym = asset.get("fallback_yf") or asset.get("symbol")
        if fb_sym:
            return fetch_yfinance_news(fb_sym, max_items=max_items)

    return "\n".join(articles), sources

def get_gemini_models(client):
    models = list()
    try:
        for m in client.models.list():
            name = getattr(m, "name", "").replace("models/", "")
            if "gemini" in name.lower() and "flash" in name.lower() and not any(x in name.lower() for x in ("image", "audio", "tts", "live")):
                models.append(name)
    except Exception:
        pass
    for fallback in ("gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-2.0-flash"):
        if fallback not in models:
            models.append(fallback)
    return tuple(models)

def analyze_with_alpha(client, model_candidates, asset_name, news_text):
    prompt = f"{SYSTEM_PROMPT}\n\nAsset: {asset_name}\nNotizie recenti:\n{news_text}"
    last_err = None
    for model_name in model_candidates:
        try:
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json",
                    temperature=0.1,
                ),
            )
            return json.loads(response.text)
        except Exception as err:
            last_err = err
            time.sleep(2)
    raise last_err

def analyze_with_beta(asset_name, news_text):
    client = Groq(api_key=GROQ_API_KEY)
    groq_models = ("llama-3.3-70b-versatile", "openai/gpt-oss-120b", "qwen/qwen3-32b", "openai/gpt-oss-20b")
    last_err = None
    for g_model in groq_models:
        try:
            completion = client.chat.completions.create(
                model=g_model,
                messages=(
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": f"Asset: {asset_name}\nNotizie recenti:\n{news_text}"}
                ),
                response_format={"type": "json_object"},
                temperature=0.1,
            )
            first_choice = next(iter(completion.choices))
            return json.loads(first_choice.message.content)
        except Exception as err:
            last_err = err
            time.sleep(2)
    raise last_err

def compute_consensus(alpha, beta):
    diff = abs(alpha.get("score", 0) - beta.get("score", 0))
    agreement = max(0, min(100, round(100 - (diff / 2))))
    a_trend = alpha.get("trend", "NEUTRAL")
    b_trend = beta.get("trend", "NEUTRAL")
    labels = {"BULLISH": "rialzista", "BEARISH": "ribassista", "NEUTRAL": "laterale/cauto"}
    if a_trend == b_trend:
        label = labels.get(a_trend, "laterale/cauto")
        consensus_text = f"Alta convergenza ({agreement}%): entrambi gli analisti rilevano un sentiment prevalente {label} dalle notizie degli ultimi 3 giorni."
    else:
        consensus_text = f"Lettura divergente ({agreement}%): Analista Alpha ({a_trend}) e Analista Beta ({b_trend}) interpretano in modo diverso l'impatto delle notizie recenti."
    return agreement, consensus_text

def upsert_supabase(row):
    base_url = "/".join((SUPABASE_URL, "rest", "v1", "daily_reports"))
    headers = {
        "apikey": SUPABASE_SECRET_KEY,
        "Authorization": f"Bearer {SUPABASE_SECRET_KEY}",
        "Content-Type": "application/json",
        "Prefer": "resolution=merge-duplicates"
    }
    res = requests.post(base_url, params={"on_conflict": "report_date,ticker"}, headers=headers, json=row, timeout=20)
    if not res.ok:
        raise RuntimeError(f"Supabase error {res.status_code}: {res.text}")

def cleanup_old_records():
    cutoff = (datetime.now(timezone.utc) - timedelta(days=30)).strftime("%Y-%m-%d")
    base_url = "/".join((SUPABASE_URL, "rest", "v1", "daily_reports"))
    headers = {
        "apikey": SUPABASE_SECRET_KEY,
        "Authorization": f"Bearer {SUPABASE_SECRET_KEY}"
    }
    requests.delete(base_url, params={"report_date": f"lt.{cutoff}"}, headers=headers, timeout=20)

def main():
    today_str = datetime.now(timezone.utc).strftime("%Y-%m-%d")
    gemini_client = genai.Client(api_key=GEMINI_API_KEY)
    gemini_models = get_gemini_models(gemini_client)
    seen_tickers = set()
    saved_count = 0

    for asset in ASSETS:
        ticker = asset.get("ticker")
        if ticker in seen_tickers:
            continue
        seen_tickers.add(ticker)
        print(f"Elaborazione {ticker} ({asset.get('name')})...")
        try:
            news_text, sources = fetch_recent_news(asset)
            if not news_text:
                print(f"Nessuna notizia per {ticker}, salto.")
                continue
            alpha = analyze_with_alpha(gemini_client, gemini_models, asset.get("name"), news_text)
            beta = analyze_with_beta(asset.get("name"), news_text)
            agreement, consensus_text = compute_consensus(alpha, beta)
            row = {
                "report_date": today_str,
                "ticker": ticker,
                "asset_name": asset.get("name"),
                "category": asset.get("category"),
                "alpha_trend": alpha.get("trend", "NEUTRAL"),
                "alpha_score": int(alpha.get("score", 0)),
                "alpha_summary": alpha.get("summary", ""),
                "beta_trend": beta.get("trend", "NEUTRAL"),
                "beta_score": int(beta.get("score", 0)),
                "beta_summary": beta.get("summary", ""),
                "consensus_summary": consensus_text,
                "agreement_pct": agreement,
                "sources_json": sources,
            }
            upsert_supabase(row)
            saved_count += 1
            print(f"[{saved_count}] Salvato {ticker} con successo!")
        except Exception as e:
            print(f"Errore su {ticker}: {e}")
        time.sleep(9)

    print(f"Completato: {saved_count} titoli salvati su Supabase.")
    cleanup_old_records()

if __name__ == "__main__":
    main()
  
