import html
import json
import os
import urllib.request
import urllib.error

DASHBOARD_URL = "https://dohyunique-afk.github.io/stock-dashboard/"


def esc(text):
    return html.escape(str(text))


def fmt_price(val, market):
    if market == "US":
        return f"${float(val):,.2f}"
    return f"{int(round(float(val))):,}원"


def fmt_pct(val):
    v = float(val)
    return f"{'+' if v > 0 else ''}{v:.2f}%"


def send_message(token, chat_id, text):
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    # 텔레그램 1회 최대 글자 수(4096자) 안전 처리
    if len(text) > 3950:
        text = text[:3900] + "\n\n... (전체 종목은 대시보드에서 확인하세요)"

    payload = json.dumps(
        {
            "chat_id": chat_id,
            "text": text,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        url,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            print(f"Telegram sent OK! status={resp.status}")
    except urllib.error.HTTPError as e:
        print(f"Telegram HTTP Error: {e.code} {e.read().decode('utf-8', errors='ignore')}")
        raise
    except Exception as e:
        print(f"Telegram Error: {e}")
        raise


def build_market_report(data, market, my_holdings):
    mdata = data[market]
    flag = "🇺🇸 미국 증시" if market == "US" else "🇰🇷 한국 증시"
    rule_txt = "50·200일선 표준" if market == "US" else "20·60일선 순환매"

    lines = [
        f"<b>📊 [{flag}] 되돌림 스윙 브리핑</b>",
        f"🗓 {esc(data.get('updated_at', ''))} ({rule_txt})",
        "",
    ]

    # 1. 벤치마크 요약
    b = mdata.get("benchmarks", {})
    main_b = b.get("main", {})
    if market == "US":
        lines.append(
            f"📈 <b>S&amp;P 500(SPY):</b> {main_b.get('price', 0):,.2f} ({fmt_pct(main_b.get('ret_1d', 0))} / 1M {fmt_pct(main_b.get('ret_1m', 0))})"
        )
    else:
        sub_b = b.get("sub", {})
        lines.append(
            f"📈 <b>코스피:</b> {main_b.get('price', 0):,.2f} ({fmt_pct(main_b.get('ret_1d', 0))}) | "
            f"<b>코스닥:</b> {sub_b.get('price', 0):,.2f} ({fmt_pct(sub_b.get('ret_1d', 0))})"
        )

    # 2. 내 보유 종목 비밀 점검 (MY_HOLDINGS 설정 시에만 표시)
    stocks = mdata.get("stocks", [])
    if my_holdings:
        held = [s for s in stocks if s["ticker"].upper() in my_holdings or s["code"].upper() in my_holdings]
        if held:
            lines.append("")
            lines.append("<b>⭐ 내 보유 종목 점검</b>")
            stage_icon = {
                "rebound": "🚀반등",
                "undercut": "🔥회복임박",
                "pullback": "🎯눌림목",
                "leader": "👑주도주",
                "breakdown": "⚠️추세이탈",
                "neutral": "관망",
            }
            for s in held:
                icon = stage_icon.get(s["stage"], "")
                reason = ""
                if s["stage"] == "breakdown" and s.get("breakdown_reasons"):
                    reason = f" [{', '.join(s['breakdown_reasons'])}]"
                elif s["stage"] == "undercut" and s.get("undercut_label"):
                    reason = f" [{s['undercut_label']}]"
                lines.append(
                    f"• <b>{esc(s['name'])}</b>({esc(s['code'])}) {icon}{esc(reason)} | {fmt_pct(s['ret_1d'])} ({s['score']}/5)"
                )

    # 3. 1단계: 주도 섹터 TOP 3
    sectors = mdata.get("sectors", [])
    if sectors:
        lines.append("")
        lines.append("<b>🏆 주도 섹터 TOP 3</b>")
        for idx, sec in enumerate(sectors[:3], 1):
            trend_tag = "강세" if sec.get("above_trend", True) else "약세"
            lines.append(
                f"{idx}. {esc(sec['name'])} (RS {fmt_pct(sec['rs_score'])} · {trend_tag})"
            )

    # 4. 🚀 반등 신호 발생
    rebounds = [s for s in stocks if s["stage"] == "rebound"]
    lines.append("")
    lines.append(f"<b>🚀 반등 신호 발생 ({len(rebounds)}종목)</b>")
    if rebounds:
        for s in rebounds[:10]:
            lines.append(
                f"• <b>{esc(s['name'])}</b>({esc(s['code'])}) | {fmt_price(s['price'], market)} ({fmt_pct(s['ret_1d'])}) | {s['score']}/5 | 손절 -{max(0, s['stop_dist_pct']):.1f}%"
            )
        if len(rebounds) > 10:
            lines.append(f"  외 {len(rebounds) - 10}종목 더 있음")
    else:
        lines.append("• 해당 종목 없음")

    # 5. 🔥 회복 임박 (언더컷)
    undercuts = [s for s in stocks if s["stage"] == "undercut"]
    lines.append("")
    lines.append(f"<b>🔥 회복 임박 · 언더컷 ({len(undercuts)}종목)</b>")
    if undercuts:
        for s in undercuts[:8]:
            lines.append(
                f"• <b>{esc(s['name'])}</b>({esc(s['code'])}) | {esc(s.get('undercut_label', ''))} | {s['score']}/5 | 손절 -{max(0, s['stop_dist_pct']):.1f}%"
            )
        if len(undercuts) > 8:
            lines.append(f"  외 {len(undercuts) - 8}종목 더 있음")
    else:
        lines.append("• 해당 종목 없음")

    # 6. 🎯 눌림목 대기 TOP 5
    pullbacks = [s for s in stocks if s["stage"] == "pullback"]
    lines.append("")
    lines.append(f"<b>🎯 눌림목 대기 TOP 5 (총 {len(pullbacks)}종목)</b>")
    if pullbacks:
        for s in pullbacks[:5]:
            lines.append(
                f"• {esc(s['name'])}({esc(s['code'])}) | 고점대비 {fmt_pct(s['dd_20d'])} | {s['score']}/5"
            )
    else:
        lines.append("• 해당 종목 없음")

    lines.append("")
    lines.append(f"🔗 <a href=\"{DASHBOARD_URL}\">웹 대시보드 전체 보기</a>")
    return "\n".join(lines)


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    chat_id = os.environ.get("TELEGRAM_CHAT_ID", "").strip()
    if not token or not chat_id:
        print("TELEGRAM_BOT_TOKEN or TELEGRAM_CHAT_ID not set. Skipping Telegram notification.")
        return

    raw_holdings = os.environ.get("MY_HOLDINGS", "")
    my_holdings = {x.strip().upper() for x in raw_holdings.split(",") if x.strip()}

    with open("data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    manual_market = os.environ.get("MANUAL_MARKET", "").strip().upper()
    schedule = os.environ.get("EVENT_SCHEDULE", "").strip()

    if manual_market in ("US", "KR"):
        targets = [manual_market]
    elif manual_market == "BOTH":
        targets = ["US", "KR"]
    elif schedule == "30 21 * * 1-5":
        targets = ["US"]  # 아침 06:30 KST -> 미국장 브리핑
    elif schedule == "10 7 * * 1-5":
        targets = ["KR"]  # 오후 16:10 KST -> 한국장 브리핑
    else:
        targets = ["US", "KR"]

    for m in targets:
        msg = build_market_report(data, m, my_holdings)
        send_message(token, chat_id, msg)


if __name__ == "__main__":
    main()
