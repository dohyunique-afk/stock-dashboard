import json
import math
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import yfinance as yf

# =========================================================
# 1. 종목 유니버스 설정 (나중에 여기서 편하게 종목 추가/삭제 가능!)
# =========================================================
US_SECTORS = [
    {"ticker": "SMH", "name": "AI·반도체"},
    {"ticker": "XLK", "name": "빅테크·IT"},
    {"ticker": "CIBR", "name": "사이버보안"},
    {"ticker": "BOTZ", "name": "로보틱스·AI"},
    {"ticker": "XLI", "name": "산업재·전력"},
    {"ticker": "ITA", "name": "우주·방산"},
    {"ticker": "XLV", "name": "헬스케어"},
    {"ticker": "XLP", "name": "필수소비재"},
    {"ticker": "XLF", "name": "금융"},
    {"ticker": "XLE", "name": "에너지"},
]

US_STOCKS = [
    # AI 반도체
    {"ticker": "NVDA", "name": "엔비디아", "sector": "AI·반도체"},
    {"ticker": "AVGO", "name": "브로드컴", "sector": "AI·반도체"},
    {"ticker": "MU", "name": "마이크론", "sector": "AI·반도체"},
    {"ticker": "TSM", "name": "TSMC", "sector": "AI·반도체"},
    {"ticker": "AMD", "name": "AMD", "sector": "AI·반도체"},
    {"ticker": "ANET", "name": "아리스타네트웍스", "sector": "AI·반도체"},
    {"ticker": "MRVL", "name": "마벨테크놀로지", "sector": "AI·반도체"},
    {"ticker": "ASML", "name": "ASML", "sector": "AI·반도체"},
    {"ticker": "LRCX", "name": "램리서치", "sector": "AI·반도체"},
    {"ticker": "AMAT", "name": "어플라이드머티리얼즈", "sector": "AI·반도체"},
    # 빅테크·SW·보안
    {"ticker": "META", "name": "메타", "sector": "빅테크·IT"},
    {"ticker": "MSFT", "name": "마이크로소프트", "sector": "빅테크·IT"},
    {"ticker": "GOOGL", "name": "알파벳", "sector": "빅테크·IT"},
    {"ticker": "AMZN", "name": "아마존", "sector": "빅테크·IT"},
    {"ticker": "PLTR", "name": "팔란티어", "sector": "빅테크·IT"},
    {"ticker": "ORCL", "name": "오라클", "sector": "빅테크·IT"},
    {"ticker": "PANW", "name": "팔로알토네트웍스", "sector": "사이버보안"},
    {"ticker": "CRWD", "name": "크라우드스트라이크", "sector": "사이버보안"},
    {"ticker": "FTNT", "name": "포티넷", "sector": "사이버보안"},
    {"ticker": "ZS", "name": "지스케일러", "sector": "사이버보안"},
    # 로보틱스·피지컬AI
    {"ticker": "TSLA", "name": "테슬라", "sector": "로보틱스·AI"},
    {"ticker": "ISRG", "name": "인튜이티브서지컬", "sector": "로보틱스·AI"},
    {"ticker": "TER", "name": "테라다인", "sector": "로보틱스·AI"},
    # 산업재·전력인프라·방산
    {"ticker": "GEV", "name": "GE버노바", "sector": "산업재·전력"},
    {"ticker": "ETN", "name": "이튼", "sector": "산업재·전력"},
    {"ticker": "VRT", "name": "버티브홀딩스", "sector": "산업재·전력"},
    {"ticker": "CEG", "name": "콘스텔레이션에너지", "sector": "산업재·전력"},
    {"ticker": "VST", "name": "비스트라에너지", "sector": "산업재·전력"},
    {"ticker": "CAT", "name": "캐터필러", "sector": "산업재·전력"},
    {"ticker": "PWR", "name": "콴타서비스", "sector": "산업재·전력"},
    {"ticker": "GE", "name": "GE에어로스페이스", "sector": "우주·방산"},
    {"ticker": "RTX", "name": "RTX", "sector": "우주·방산"},
    {"ticker": "LMT", "name": "록히드마틴", "sector": "우주·방산"},
    # 헬스케어·바이오
    {"ticker": "LLY", "name": "일라이릴리", "sector": "헬스케어"},
    {"ticker": "ABBV", "name": "애브비", "sector": "헬스케어"},
    {"ticker": "UNH", "name": "유나이티드헬스", "sector": "헬스케어"},
    {"ticker": "VRTX", "name": "버텍스파마", "sector": "헬스케어"},
    {"ticker": "TMO", "name": "써모피셔", "sector": "헬스케어"},
    {"ticker": "AMGN", "name": "암젠", "sector": "헬스케어"},
    # 필수소비재
    {"ticker": "WMT", "name": "월마트", "sector": "필수소비재"},
    {"ticker": "COST", "name": "코스트코", "sector": "필수소비재"},
]

KR_SECTORS = [
    {"ticker": "091160.KS", "name": "AI반도체"},
    {"ticker": "445290.KS", "name": "로봇"},
    {"ticker": "487240.KS", "name": "전력기기"},
    {"ticker": "244580.KS", "name": "바이오"},
    {"ticker": "494670.KS", "name": "조선"},
]

KR_STOCKS = [
    # AI반도체
    {"ticker": "005930.KS", "name": "삼성전자", "sector": "AI반도체"},
    {"ticker": "000660.KS", "name": "SK하이닉스", "sector": "AI반도체"},
    {"ticker": "042700.KS", "name": "한미반도체", "sector": "AI반도체"},
    {"ticker": "036930.KQ", "name": "주성엔지니어링", "sector": "AI반도체"},
    {"ticker": "058470.KQ", "name": "리노공업", "sector": "AI반도체"},
    {"ticker": "039030.KQ", "name": "이오테크닉스", "sector": "AI반도체"},
    {"ticker": "403870.KQ", "name": "HPSP", "sector": "AI반도체"},
    {"ticker": "007660.KS", "name": "이수페타시스", "sector": "AI반도체"},
    {"ticker": "489790.KS", "name": "한화비전", "sector": "AI반도체"},
    # 로봇
    {"ticker": "277810.KQ", "name": "레인보우로보틱스", "sector": "로봇"},
    {"ticker": "108490.KQ", "name": "로보티즈", "sector": "로봇"},
    {"ticker": "454910.KS", "name": "두산로보틱스", "sector": "로봇"},
    {"ticker": "058610.KQ", "name": "에스피지", "sector": "로봇"},
    {"ticker": "012330.KS", "name": "현대모비스", "sector": "로봇"},
    {"ticker": "005380.KS", "name": "현대차", "sector": "로봇"},
    # 전력기기·원전
    {"ticker": "267260.KS", "name": "HD현대일렉트릭", "sector": "전력기기"},
    {"ticker": "010120.KS", "name": "LS ELECTRIC", "sector": "전력기기"},
    {"ticker": "103590.KS", "name": "일진전기", "sector": "전력기기"},
    {"ticker": "298040.KS", "name": "효성중공업", "sector": "전력기기"},
    {"ticker": "034020.KS", "name": "두산에너빌리티", "sector": "전력기기"},
    {"ticker": "000150.KS", "name": "두산", "sector": "전력기기"},
    # 보안·통신
    {"ticker": "053800.KQ", "name": "안랩", "sector": "보안·통신"},
    {"ticker": "170790.KQ", "name": "파이오링크", "sector": "보안·통신"},
    {"ticker": "032500.KQ", "name": "케이엠더블유", "sector": "보안·통신"},
    {"ticker": "218410.KQ", "name": "RFHIC", "sector": "보안·통신"},
    # 바이오
    {"ticker": "207940.KS", "name": "삼성바이오로직스", "sector": "바이오"},
    {"ticker": "196170.KQ", "name": "알테오젠", "sector": "바이오"},
    {"ticker": "000250.KQ", "name": "삼천당제약", "sector": "바이오"},
    {"ticker": "310210.KQ", "name": "보로노이", "sector": "바이오"},
    {"ticker": "347850.KQ", "name": "디앤디파마텍", "sector": "바이오"},
    {"ticker": "141080.KQ", "name": "리가켐바이오", "sector": "바이오"},
    {"ticker": "298380.KQ", "name": "에이비엘바이오", "sector": "바이오"},
    {"ticker": "068270.KS", "name": "셀트리온", "sector": "바이오"},
    # 조선·방산
    {"ticker": "329180.KS", "name": "HD현대중공업", "sector": "조선"},
    {"ticker": "010140.KS", "name": "삼성중공업", "sector": "조선"},
    {"ticker": "009540.KS", "name": "HD한국조선해양", "sector": "조선"},
    {"ticker": "042660.KS", "name": "한화오션", "sector": "조선"},
    {"ticker": "443060.KS", "name": "HD현대마린솔루션", "sector": "조선"},
    {"ticker": "012450.KS", "name": "한화에어로스페이스", "sector": "조선"},
]


def safe_float(val, default=0.0):
    try:
        v = float(val)
        return default if (math.isnan(v) or math.isinf(v)) else v
    except Exception:
        return default


def download_batch(tickers):
    unique = list(dict.fromkeys(tickers))
    raw = yf.download(
        unique,
        period="18mo",
        interval="1d",
        group_by="ticker",
        auto_adjust=True,
        threads=True,
        progress=False,
    )
    data_map = {}
    is_multi = isinstance(raw.columns, pd.MultiIndex)
    for t in unique:
        try:
            if is_multi:
                if t not in raw.columns.get_level_values(0):
                    continue
                df = raw[t].copy()
            else:
                df = raw.copy()
            df = df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])
            df = df[df["Volume"].fillna(0) >= 0]
            if len(df) >= 60:
                data_map[t] = df
        except Exception:
            continue
    return data_map


def pct_return(series, days):
    if len(series) <= days:
        return 0.0
    prev = safe_float(series.iloc[-1 - days])
    curr = safe_float(series.iloc[-1])
    if prev <= 0:
        return 0.0
    return ((curr / prev) - 1.0) * 100.0


def find_swing_low(lows):
    """최근 45일(최근 3일 제외) 중 가장 최근의 프랙탈 저점을 탐색"""
    if len(lows) < 15:
        return safe_float(lows.min())
    window = lows.iloc[-45:-3].values if len(lows) >= 45 else lows.iloc[:-3].values
    swing_lows = []
    for i in range(2, len(window) - 2):
        if window[i] <= min(window[i - 2 : i + 3]):
            swing_lows.append(float(window[i]))
    if swing_lows:
        return swing_lows[-1]
    fallback = lows.iloc[-25:-3] if len(lows) >= 25 else lows.iloc[:-3]
    return safe_float(fallback.min())


def analyze_sector(item, df, bench_1m, bench_3m):
    close = df["Close"]
    ma50 = close.rolling(50).mean().iloc[-1]
    curr = safe_float(close.iloc[-1])
    ret_1d = pct_return(close, 1)
    ret_1m = pct_return(close, 21)
    ret_3m = pct_return(close, 63)
    rs_1m = ret_1m - bench_1m
    rs_3m = ret_3m - bench_3m
    rs_score = rs_1m * 0.4 + rs_3m * 0.6
    return {
        "ticker": item["ticker"],
        "name": item["name"],
        "price": round(curr, 2),
        "ret_1d": round(ret_1d, 2),
        "ret_1m": round(ret_1m, 2),
        "ret_3m": round(ret_3m, 2),
        "rs_1m": round(rs_1m, 2),
        "rs_score": round(rs_score, 2),
        "above_ma50": bool(curr > safe_float(ma50)),
    }


def analyze_stock(item, df, bench_1m, bench_3m, market):
    close = df["Close"]
    open_p = df["Open"]
    high = df["High"]
    low = df["Low"]
    vol = df["Volume"].fillna(0)

    curr = safe_float(close.iloc[-1])
    prev_close = safe_float(close.iloc[-2])
    curr_open = safe_float(open_p.iloc[-1])
    curr_vol = safe_float(vol.iloc[-1])
    prev_vol = safe_float(vol.iloc[-2])

    ma20 = safe_float(close.rolling(20).mean().iloc[-1])
    ma50 = safe_float(close.rolling(50).mean().iloc[-1])
    ma200 = safe_float(close.rolling(200).mean().iloc[-1]) if len(close) >= 200 else safe_float(close.rolling(120).mean().iloc[-1])

    ret_1d = pct_return(close, 1)
    ret_1m = pct_return(close, 21)
    ret_3m = pct_return(close, 63)
    rs_1m = ret_1m - bench_1m
    rs_3m = ret_3m - bench_3m

    high_20d = safe_float(high.iloc[-20:].max())
    dd_20d = ((curr / high_20d) - 1.0) * 100.0 if high_20d > 0 else 0.0
    swing_low = find_swing_low(low)
    stop_dist_pct = ((curr - swing_low) / curr) * 100.0 if curr > 0 else 0.0

    # 거래량 지표 (당일 반등 거래량 급증이 '조정 중 거래량 감소' 판정을 덮지 않도록 직전 구간 기준)
    vol_20d = safe_float(vol.iloc[-21:-1].mean())
    vol_prev5d = safe_float(vol.iloc[-6:-1].mean())
    vol_ratio = (curr_vol / vol_prev5d) if vol_prev5d > 0 else 1.0

    # 5대 핵심 체크리스트 판정
    c1_trend = bool(curr > ma50 and ma50 > ma200)
    c2_rs = bool(ret_1m > bench_1m)
    c3_vol_dry = bool(vol_20d > 0 and vol_prev5d < vol_20d * 0.95)
    c4_low_hold = bool(curr > swing_low)
    c5_rebound = bool(
        (curr > prev_close)
        and (curr >= curr_open)
        and (curr_vol > max(vol_prev5d * 1.15, prev_vol * 1.05))
    )

    checks = {
        "c1_trend": c1_trend,
        "c2_rs": c2_rs,
        "c3_vol_dry": c3_vol_dry,
        "c4_low_hold": c4_low_hold,
        "c5_rebound": c5_rebound,
    }
    score = sum(checks.values())

    # 5단계 퍼널 분류
    near_ma = (abs((curr / ma20) - 1.0) <= 0.045) or (abs((curr / ma50) - 1.0) <= 0.05)
    in_pullback_zone = (-16.0 <= dd_20d <= -2.0) or near_ma

    breakdown_reasons = []
    if curr < ma50:
        breakdown_reasons.append("50일선 이탈")
    if not c4_low_hold:
        breakdown_reasons.append("직전 저점 이탈")

    if breakdown_reasons:
        stage = "breakdown"
    elif c1_trend and c2_rs and c4_low_hold and c5_rebound and (dd_20d <= -1.0 or c3_vol_dry):
        stage = "rebound"
    elif c1_trend and c2_rs and c4_low_hold and in_pullback_zone:
        stage = "pullback"
    elif c1_trend and (c2_rs or rs_3m > 0):
        stage = "leader"
    else:
        stage = "neutral"

    last_date = df.index[-1].strftime("%Y-%m-%d")

    return {
        "ticker": item["ticker"],
        "code": item["ticker"].split(".")[0],
        "name": item["name"],
        "sector": item["sector"],
        "market": market,
        "price": round(curr, 2) if market == "US" else int(round(curr)),
        "ret_1d": round(ret_1d, 2),
        "ret_1m": round(ret_1m, 2),
        "ret_3m": round(ret_3m, 2),
        "rs_1m": round(rs_1m, 2),
        "rs_3m": round(rs_3m, 2),
        "ma20": round(ma20, 2) if market == "US" else int(round(ma20)),
        "ma50": round(ma50, 2) if market == "US" else int(round(ma50)),
        "ma200": round(ma200, 2) if market == "US" else int(round(ma200)),
        "dd_20d": round(dd_20d, 2),
        "swing_low": round(swing_low, 2) if market == "US" else int(round(swing_low)),
        "stop_dist_pct": round(stop_dist_pct, 2),
        "vol_ratio": round(vol_ratio, 2),
        "checks": checks,
        "score": score,
        "stage": stage,
        "breakdown_reasons": breakdown_reasons,
        "last_date": last_date,
    }


def build_market_data(market, bench_tickers, sector_list, stock_list):
    all_tickers = (
        list(bench_tickers.values())
        + [s["ticker"] for s in sector_list]
        + [s["ticker"] for s in stock_list]
    )
    data_map = download_batch(all_tickers)

    bench_stats = {}
    for key, t in bench_tickers.items():
        if t in data_map:
            c = data_map[t]["Close"]
            bench_stats[key] = {
                "ticker": t,
                "price": round(safe_float(c.iloc[-1]), 2),
                "ret_1d": round(pct_return(c, 1), 2),
                "ret_1m": round(pct_return(c, 21), 2),
                "ret_3m": round(pct_return(c, 63), 2),
                "last_date": data_map[t].index[-1].strftime("%Y-%m-%d"),
            }
        else:
            bench_stats[key] = {"ticker": t, "price": 0, "ret_1d": 0, "ret_1m": 0, "ret_3m": 0, "last_date": "-"}

    main_bench = bench_stats["main"]

    sectors = []
    for s in sector_list:
        if s["ticker"] in data_map:
            sectors.append(analyze_sector(s, data_map[s["ticker"]], main_bench["ret_1m"], main_bench["ret_3m"]))
    sectors.sort(key=lambda x: x["rs_score"], reverse=True)

    stocks = []
    for st in stock_list:
        if st["ticker"] not in data_map:
            continue
        if market == "KR" and st["ticker"].endswith(".KQ") and "sub" in bench_stats:
            b1m = bench_stats["sub"]["ret_1m"]
            b3m = bench_stats["sub"]["ret_3m"]
        else:
            b1m = main_bench["ret_1m"]
            b3m = main_bench["ret_3m"]
        stocks.append(analyze_stock(st, data_map[st["ticker"]], b1m, b3m, market))

    # 점수 높고 상대강도 강한 순으로 정렬
    stage_order = {"rebound": 0, "pullback": 1, "leader": 2, "breakdown": 3, "neutral": 4}
    stocks.sort(key=lambda x: (stage_order.get(x["stage"], 9), -x["score"], -x["rs_1m"]))

    return {
        "benchmarks": bench_stats,
        "sectors": sectors,
        "stocks": stocks,
    }


def main():
    kst = timezone(timedelta(hours=9))
    now_kst = datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")

    print("Fetching US market data...")
    us_data = build_market_data(
        "US",
        {"main": "SPY"},
        US_SECTORS,
        US_STOCKS,
    )

    print("Fetching KR market data...")
    kr_data = build_market_data(
        "KR",
        {"main": "^KS11", "sub": "^KQ11"},
        KR_SECTORS,
        KR_STOCKS,
    )

    output = {
        "updated_at": now_kst,
        "US": us_data,
        "KR": kr_data,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Done! Saved data.json at {now_kst}")


if __name__ == "__main__":
    main()