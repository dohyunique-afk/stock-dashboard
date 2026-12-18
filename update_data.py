import json
import math
import time
from datetime import datetime, timezone, timedelta
import numpy as np
import pandas as pd
import yfinance as yf

# =========================================================
# 1. 미국 시장 유니버스 (13개 섹터 ETF + 194개 핵심 주도주)
# =========================================================
US_SECTORS = [
    {"ticker": "SMH", "name": "AI·반도체"},
    {"ticker": "SKYY", "name": "네오클라우드"},
    {"ticker": "IGV", "name": "AI소프트웨어"},
    {"ticker": "XLK", "name": "빅테크·IT"},
    {"ticker": "CIBR", "name": "사이버보안"},
    {"ticker": "BOTZ", "name": "로보틱스·우주"},
    {"ticker": "XLI", "name": "전력·산업재"},
    {"ticker": "ITA", "name": "방산"},
    {"ticker": "XLV", "name": "헬스케어"},
    {"ticker": "XLF", "name": "금융·핀테크"},
    {"ticker": "XLE", "name": "에너지"},
    {"ticker": "XLY", "name": "소비재"},
    {"ticker": "XLP", "name": "필수소비재"},
]

US_STOCKS = [
    # AI·반도체 (36)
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
    {"ticker": "KLAC", "name": "KLA", "sector": "AI·반도체"},
    {"ticker": "ARM", "name": "ARM홀딩스", "sector": "AI·반도체"},
    {"ticker": "QCOM", "name": "퀄컴", "sector": "AI·반도체"},
    {"ticker": "TXN", "name": "텍사스인스트루먼트", "sector": "AI·반도체"},
    {"ticker": "SNPS", "name": "시놉시스(EDA)", "sector": "AI·반도체"},
    {"ticker": "CDNS", "name": "케이던스(EDA)", "sector": "AI·반도체"},
    {"ticker": "MPWR", "name": "모놀리식파워(PMIC)", "sector": "AI·반도체"},
    {"ticker": "ADI", "name": "아날로그디바이스", "sector": "AI·반도체"},
    {"ticker": "ALAB", "name": "아스테라랩스", "sector": "AI·반도체"},
    {"ticker": "COHR", "name": "코히런트(광통신)", "sector": "AI·반도체"},
    {"ticker": "LITE", "name": "루멘텀(광통신)", "sector": "AI·반도체"},
    {"ticker": "GLW", "name": "코닝(광통신)", "sector": "AI·반도체"},
    {"ticker": "CIEN", "name": "시에나(광통신)", "sector": "AI·반도체"},
    {"ticker": "CRDO", "name": "크레도테크놀로지(연결)", "sector": "AI·반도체"},
    {"ticker": "WDC", "name": "웨스턴디지털", "sector": "AI·반도체"},
    {"ticker": "STX", "name": "씨게이트", "sector": "AI·반도체"},
    {"ticker": "SNDK", "name": "샌디스크", "sector": "AI·반도체"},
    {"ticker": "FORM", "name": "폼팩터", "sector": "AI·반도체"},
    {"ticker": "CAMT", "name": "캠텍", "sector": "AI·반도체"},
    {"ticker": "ONTO", "name": "온토이노베이션", "sector": "AI·반도체"},
    {"ticker": "AEHR", "name": "에어테스트", "sector": "AI·반도체"},
    {"ticker": "ENTG", "name": "인테그리스", "sector": "AI·반도체"},
    {"ticker": "AMKR", "name": "앰코테크놀로지", "sector": "AI·반도체"},
    {"ticker": "SIMO", "name": "실리콘모션", "sector": "AI·반도체"},
    {"ticker": "HPE", "name": "HPE(AI서버)", "sector": "AI·반도체"},
    {"ticker": "DELL", "name": "델테크놀로지스(AI서버)", "sector": "AI·반도체"},

    # 네오클라우드 (7)
    {"ticker": "NBIS", "name": "네비우스", "sector": "네오클라우드"},
    {"ticker": "IREN", "name": "아이렌", "sector": "네오클라우드"},
    {"ticker": "CRWV", "name": "코어위브", "sector": "네오클라우드"},
    {"ticker": "HUT", "name": "헛8", "sector": "네오클라우드"},
    {"ticker": "CIFR", "name": "사이퍼마이닝", "sector": "네오클라우드"},
    {"ticker": "WULF", "name": "테라울프", "sector": "네오클라우드"},
    {"ticker": "DOCN", "name": "디지털오션", "sector": "네오클라우드"},

    # AI소프트웨어 (20)
    {"ticker": "ANT", "name": "앤스로픽(클로드)", "sector": "AI소프트웨어"},
    {"ticker": "PLTR", "name": "팔란티어", "sector": "AI소프트웨어"},
    {"ticker": "ORCL", "name": "오라클", "sector": "AI소프트웨어"},
    {"ticker": "NOW", "name": "서비스나우", "sector": "AI소프트웨어"},
    {"ticker": "CRM", "name": "세일즈포스", "sector": "AI소프트웨어"},
    {"ticker": "SNOW", "name": "스노우플레이크", "sector": "AI소프트웨어"},
    {"ticker": "APP", "name": "앱러빈", "sector": "AI소프트웨어"},
    {"ticker": "DDOG", "name": "데이터독", "sector": "AI소프트웨어"},
    {"ticker": "NET", "name": "클라우드플레어", "sector": "AI소프트웨어"},
    {"ticker": "MDB", "name": "몽고DB", "sector": "AI소프트웨어"},
    {"ticker": "ADBE", "name": "어도비", "sector": "AI소프트웨어"},
    {"ticker": "IOT", "name": "삼사라(물리AI)", "sector": "AI소프트웨어"},
    {"ticker": "HUBS", "name": "허브스팟", "sector": "AI소프트웨어"},
    {"ticker": "INTU", "name": "인튜이트", "sector": "AI소프트웨어"},
    {"ticker": "TEAM", "name": "아틀라시안", "sector": "AI소프트웨어"},
    {"ticker": "WDAY", "name": "워크데이", "sector": "AI소프트웨어"},
    {"ticker": "DUOL", "name": "듀오링고", "sector": "AI소프트웨어"},
    {"ticker": "BRZE", "name": "브레이즈", "sector": "AI소프트웨어"},
    {"ticker": "GTLB", "name": "깃랩", "sector": "AI소프트웨어"},
    {"ticker": "ESTC", "name": "엘라스틱", "sector": "AI소프트웨어"},

    # 빅테크·IT (13)
    {"ticker": "META", "name": "메타", "sector": "빅테크·IT"},
    {"ticker": "MSFT", "name": "마이크로소프트", "sector": "빅테크·IT"},
    {"ticker": "GOOGL", "name": "알파벳", "sector": "빅테크·IT"},
    {"ticker": "AMZN", "name": "아마존", "sector": "빅테크·IT"},
    {"ticker": "AAPL", "name": "애플", "sector": "빅테크·IT"},
    {"ticker": "SPCX", "name": "스페이스X", "sector": "빅테크·IT"},
    {"ticker": "NFLX", "name": "넷플릭스", "sector": "빅테크·IT"},
    {"ticker": "UBER", "name": "우버", "sector": "빅테크·IT"},
    {"ticker": "SHOP", "name": "쇼피파이", "sector": "빅테크·IT"},
    {"ticker": "RDDT", "name": "레딧", "sector": "빅테크·IT"},
    {"ticker": "MELI", "name": "메르카도리브레", "sector": "빅테크·IT"},
    {"ticker": "BKNG", "name": "부킹홀딩스", "sector": "빅테크·IT"},
    {"ticker": "DASH", "name": "도어대시", "sector": "빅테크·IT"},

    # 사이버보안 (13)
    {"ticker": "PANW", "name": "팔로알토네트웍스", "sector": "사이버보안"},
    {"ticker": "CRWD", "name": "크라우드스트라이크", "sector": "사이버보안"},
    {"ticker": "FTNT", "name": "포티넷", "sector": "사이버보안"},
    {"ticker": "ZS", "name": "지스케일러", "sector": "사이버보안"},
    {"ticker": "OKTA", "name": "옥타", "sector": "사이버보안"},
    {"ticker": "S", "name": "센티넬원", "sector": "사이버보안"},
    {"ticker": "RBRK", "name": "루브릭", "sector": "사이버보안"},
    {"ticker": "VRNS", "name": "바로니스", "sector": "사이버보안"},
    {"ticker": "CSCO", "name": "시스코", "sector": "사이버보안"},
    {"ticker": "GEN", "name": "젠디지털", "sector": "사이버보안"},
    {"ticker": "NTSK", "name": "넷스코프", "sector": "사이버보안"},
    {"ticker": "SAIL", "name": "세일포인트", "sector": "사이버보안"},
    {"ticker": "FROG", "name": "제이프로그", "sector": "사이버보안"},

    # 로보틱스·우주 (16)
    {"ticker": "TSLA", "name": "테슬라", "sector": "로보틱스·우주"},
    {"ticker": "ISRG", "name": "인튜이티브서지컬", "sector": "로보틱스·우주"},
    {"ticker": "TER", "name": "테라다인", "sector": "로보틱스·우주"},
    {"ticker": "SYK", "name": "스트라이커", "sector": "로보틱스·우주"},
    {"ticker": "RKLB", "name": "로켓랩", "sector": "로보틱스·우주"},
    {"ticker": "ASTS", "name": "AST스페이스모바일", "sector": "로보틱스·우주"},
    {"ticker": "JOBY", "name": "조비에비에이션", "sector": "로보틱스·우주"},
    {"ticker": "SYM", "name": "심보틱", "sector": "로보틱스·우주"},
    {"ticker": "LUNR", "name": "인튜이티브머신스", "sector": "로보틱스·우주"},
    {"ticker": "RDW", "name": "레드와이어", "sector": "로보틱스·우주"},
    {"ticker": "PL", "name": "플래닛랩스", "sector": "로보틱스·우주"},
    {"ticker": "SERV", "name": "서브로보틱스", "sector": "로보틱스·우주"},
    {"ticker": "ZBRA", "name": "지브라테크놀로지스", "sector": "로보틱스·우주"},
    {"ticker": "ROK", "name": "로크웰오토메이션", "sector": "로보틱스·우주"},
    {"ticker": "ACHR", "name": "아처에비에이션", "sector": "로보틱스·우주"},
    {"ticker": "HON", "name": "허니웰", "sector": "로보틱스·우주"},

    # 전력·산업재·원전·냉각 (27)
    {"ticker": "GEV", "name": "GE버노바", "sector": "전력·산업재"},
    {"ticker": "ETN", "name": "이튼", "sector": "전력·산업재"},
    {"ticker": "VRT", "name": "버티브홀딩스(냉각)", "sector": "전력·산업재"},
    {"ticker": "CEG", "name": "콘스텔레이션에너지", "sector": "전력·산업재"},
    {"ticker": "VST", "name": "비스트라에너지", "sector": "전력·산업재"},
    {"ticker": "CAT", "name": "캐터필러", "sector": "전력·산업재"},
    {"ticker": "PWR", "name": "콴타서비스", "sector": "전력·산업재"},
    {"ticker": "EMR", "name": "에머슨일렉트릭", "sector": "전력·산업재"},
    {"ticker": "URI", "name": "유나이티드렌탈스", "sector": "전력·산업재"},
    {"ticker": "CCJ", "name": "카메코(원전)", "sector": "전력·산업재"},
    {"ticker": "OKLO", "name": "오클로(SMR)", "sector": "전력·산업재"},
    {"ticker": "TLN", "name": "탈렌에너지", "sector": "전력·산업재"},
    {"ticker": "NEE", "name": "넥스트에라에너지", "sector": "전력·산업재"},
    {"ticker": "LEU", "name": "센트러스에너지", "sector": "전력·산업재"},
    {"ticker": "SMR", "name": "뉴스케일파워", "sector": "전력·산업재"},
    {"ticker": "BWXT", "name": "BWX테크놀로지스", "sector": "전력·산업재"},
    {"ticker": "NVT", "name": "엔벤트일렉트릭(냉각)", "sector": "전력·산업재"},
    {"ticker": "APH", "name": "암페놀", "sector": "전력·산업재"},
    {"ticker": "BE", "name": "블룸에너지", "sector": "전력·산업재"},
    {"ticker": "TT", "name": "트레인테크놀로지스(냉각)", "sector": "전력·산업재"},
    {"ticker": "HUBB", "name": "허벨(전력)", "sector": "전력·산업재"},
    {"ticker": "POWL", "name": "파웰인더스트리즈(전력)", "sector": "전력·산업재"},
    {"ticker": "MOD", "name": "모딘매뉴팩처링(냉각)", "sector": "전력·산업재"},
    {"ticker": "AAON", "name": "에이온(냉각)", "sector": "전력·산업재"},
    {"ticker": "FIX", "name": "컴포트시스템즈(냉각)", "sector": "전력·산업재"},
    {"ticker": "ECL", "name": "이콜랩(냉각)", "sector": "전력·산업재"},
    {"ticker": "SPXC", "name": "SPX테크놀로지스(냉각)", "sector": "전력·산업재"},

    # 방산 (14)
    {"ticker": "GE", "name": "GE에어로스페이스", "sector": "방산"},
    {"ticker": "RTX", "name": "RTX", "sector": "방산"},
    {"ticker": "LMT", "name": "록히드마틴", "sector": "방산"},
    {"ticker": "NOC", "name": "노스롭그루먼", "sector": "방산"},
    {"ticker": "AXON", "name": "액손엔터프라이즈", "sector": "방산"},
    {"ticker": "LHX", "name": "L3해리스", "sector": "방산"},
    {"ticker": "GD", "name": "제너럴다이내믹스", "sector": "방산"},
    {"ticker": "HII", "name": "헌팅턴잉걸스", "sector": "방산"},
    {"ticker": "LDOS", "name": "레이도스", "sector": "방산"},
    {"ticker": "BAH", "name": "부즈앨런해밀턴", "sector": "방산"},
    {"ticker": "KTOS", "name": "크라토스디펜스", "sector": "방산"},
    {"ticker": "AVAV", "name": "에어로바이런먼트", "sector": "방산"},
    {"ticker": "HWM", "name": "하우멧에어로스페이스", "sector": "방산"},
    {"ticker": "BKSY", "name": "블랙스카이", "sector": "방산"},

    # 헬스케어 (22)
    {"ticker": "LLY", "name": "일라이릴리", "sector": "헬스케어"},
    {"ticker": "ABBV", "name": "애브비", "sector": "헬스케어"},
    {"ticker": "UNH", "name": "유나이티드헬스", "sector": "헬스케어"},
    {"ticker": "VRTX", "name": "버텍스파마", "sector": "헬스케어"},
    {"ticker": "TMO", "name": "써모피셔", "sector": "헬스케어"},
    {"ticker": "AMGN", "name": "암젠", "sector": "헬스케어"},
    {"ticker": "NVO", "name": "노보노디스크", "sector": "헬스케어"},
    {"ticker": "REGN", "name": "리제네론", "sector": "헬스케어"},
    {"ticker": "BSX", "name": "보스턴사이언티픽", "sector": "헬스케어"},
    {"ticker": "EW", "name": "에드워즈라이프사이언스", "sector": "헬스케어"},
    {"ticker": "DXCM", "name": "덱스콤", "sector": "헬스케어"},
    {"ticker": "VKTX", "name": "바이킹테라퓨틱스", "sector": "헬스케어"},
    {"ticker": "ALNY", "name": "앨나일람파마", "sector": "헬스케어"},
    {"ticker": "MCK", "name": "맥케슨", "sector": "헬스케어"},
    {"ticker": "HCA", "name": "HCA헬스케어", "sector": "헬스케어"},
    {"ticker": "GILD", "name": "길리어드사이언스", "sector": "헬스케어"},
    {"ticker": "MRNA", "name": "모더나", "sector": "헬스케어"},
    {"ticker": "NTRA", "name": "나테라", "sector": "헬스케어"},
    {"ticker": "WST", "name": "웨스트파마슈티컬", "sector": "헬스케어"},
    {"ticker": "GH", "name": "가던트헬스", "sector": "헬스케어"},
    {"ticker": "IQV", "name": "아이큐비아", "sector": "헬스케어"},
    {"ticker": "NBIX", "name": "뉴로크린바이오", "sector": "헬스케어"},

    # 금융·핀테크 (12)
    {"ticker": "JPM", "name": "JP모건", "sector": "금융·핀테크"},
    {"ticker": "GS", "name": "골드만삭스", "sector": "금융·핀테크"},
    {"ticker": "V", "name": "비자", "sector": "금융·핀테크"},
    {"ticker": "HOOD", "name": "로빈후드", "sector": "금융·핀테크"},
    {"ticker": "MA", "name": "마스터카드", "sector": "금융·핀테크"},
    {"ticker": "AXP", "name": "아메리칸익스프레스", "sector": "금융·핀테크"},
    {"ticker": "BLK", "name": "블랙록", "sector": "금융·핀테크"},
    {"ticker": "KKR", "name": "KKR", "sector": "금융·핀테크"},
    {"ticker": "BX", "name": "블랙스톤", "sector": "금융·핀테크"},
    {"ticker": "SOFI", "name": "소파이", "sector": "금융·핀테크"},
    {"ticker": "COIN", "name": "코인베이스", "sector": "금융·핀테크"},
    {"ticker": "NU", "name": "누홀딩스", "sector": "금융·핀테크"},

    # 에너지 (1)
    {"ticker": "VIST", "name": "비스타에너지", "sector": "에너지"},

    # 소비재·필수소비재 (7)
    {"ticker": "WMT", "name": "월마트", "sector": "필수소비재"},
    {"ticker": "COST", "name": "코스트코", "sector": "필수소비재"},
    {"ticker": "SPOT", "name": "스포티파이", "sector": "소비재"},
    {"ticker": "CMG", "name": "치폴레", "sector": "소비재"},
    {"ticker": "LULU", "name": "룰루레몬", "sector": "소비재"},
    {"ticker": "SBUX", "name": "스타벅스", "sector": "소비재"},
    {"ticker": "CAVA", "name": "카바그룹", "sector": "소비재"},
]

# =========================================================
# 2. 한국 시장 유니버스 (10개 섹터 ETF + 210개 핵심 주도주)
# =========================================================
KR_SECTORS = [
    {"ticker": "091160.KS", "name": "AI반도체"},
    {"ticker": "445290.KS", "name": "로봇·자동차"},
    {"ticker": "487240.KS", "name": "전력·원전"},
    {"ticker": "244580.KS", "name": "바이오·미용"},
    {"ticker": "494670.KS", "name": "조선"},
    {"ticker": "449450.KS", "name": "방산·우주"},
    {"ticker": "091170.KS", "name": "금융·밸류업"},
    {"ticker": "091180.KS", "name": "자동차ETF"},
    {"ticker": "228790.KS", "name": "K뷰티·소비"},
    {"ticker": "305720.KS", "name": "2차전지·ESS"},
]

KR_STOCKS = [
    # AI반도체 (39)
    {"ticker": "005930.KS", "name": "삼성전자", "sector": "AI반도체"},
    {"ticker": "000660.KS", "name": "SK하이닉스", "sector": "AI반도체"},
    {"ticker": "402340.KS", "name": "SK스퀘어", "sector": "AI반도체"},
    {"ticker": "042700.KS", "name": "한미반도체", "sector": "AI반도체"},
    {"ticker": "009150.KS", "name": "삼성전기", "sector": "AI반도체"},
    {"ticker": "011070.KS", "name": "LG이노텍", "sector": "AI반도체"},
    {"ticker": "007660.KS", "name": "이수페타시스", "sector": "AI반도체"},
    {"ticker": "036930.KQ", "name": "주성엔지니어링", "sector": "AI반도체"},
    {"ticker": "058470.KQ", "name": "리노공업", "sector": "AI반도체"},
    {"ticker": "039030.KQ", "name": "이오테크닉스", "sector": "AI반도체"},
    {"ticker": "403870.KQ", "name": "HPSP", "sector": "AI반도체"},
    {"ticker": "489790.KS", "name": "한화비전", "sector": "AI반도체"},
    {"ticker": "089030.KQ", "name": "테크윙", "sector": "AI반도체"},
    {"ticker": "095340.KQ", "name": "ISC", "sector": "AI반도체"},
    {"ticker": "240810.KQ", "name": "원익IPS", "sector": "AI반도체"},
    {"ticker": "031980.KQ", "name": "피에스케이홀딩스", "sector": "AI반도체"},
    {"ticker": "319660.KQ", "name": "피에스케이", "sector": "AI반도체"},
    {"ticker": "353200.KS", "name": "대덕전자", "sector": "AI반도체"},
    {"ticker": "357780.KQ", "name": "솔브레인", "sector": "AI반도체"},
    {"ticker": "005290.KQ", "name": "동진쎄미켐", "sector": "AI반도체"},
    {"ticker": "222800.KQ", "name": "심텍", "sector": "AI반도체"},
    {"ticker": "007810.KS", "name": "코리아써키트", "sector": "AI반도체"},
    {"ticker": "356860.KQ", "name": "티엘비", "sector": "AI반도체"},
    {"ticker": "420770.KQ", "name": "기가비스", "sector": "AI반도체"},
    {"ticker": "084370.KQ", "name": "유진테크", "sector": "AI반도체"},
    {"ticker": "140860.KQ", "name": "파크시스템스", "sector": "AI반도체"},
    {"ticker": "348210.KQ", "name": "넥스틴", "sector": "AI반도체"},
    {"ticker": "394280.KQ", "name": "오픈엣지테크놀로지", "sector": "AI반도체"},
    {"ticker": "399720.KQ", "name": "가온칩스", "sector": "AI반도체"},
    {"ticker": "281820.KS", "name": "케이씨텍", "sector": "AI반도체"},
    {"ticker": "440110.KQ", "name": "파두", "sector": "AI반도체"},
    {"ticker": "080220.KQ", "name": "제주반도체", "sector": "AI반도체"},
    {"ticker": "131970.KQ", "name": "두산테스나", "sector": "AI반도체"},
    {"ticker": "067310.KQ", "name": "하나마이크론", "sector": "AI반도체"},
    {"ticker": "000990.KS", "name": "DB하이텍", "sector": "AI반도체"},
    {"ticker": "095610.KQ", "name": "테스", "sector": "AI반도체"},
    {"ticker": "089970.KQ", "name": "브이엠", "sector": "AI반도체"},
    {"ticker": "059090.KQ", "name": "미코", "sector": "AI반도체"},
    {"ticker": "036540.KQ", "name": "SFA반도체", "sector": "AI반도체"},

    # 로봇·자동차 (18)
    {"ticker": "277810.KQ", "name": "레인보우로보틱스", "sector": "로봇·자동차"},
    {"ticker": "108490.KQ", "name": "로보티즈", "sector": "로봇·자동차"},
    {"ticker": "454910.KS", "name": "두산로보틱스", "sector": "로봇·자동차"},
    {"ticker": "058610.KQ", "name": "에스피지", "sector": "로봇·자동차"},
    {"ticker": "388720.KQ", "name": "유일로보틱스", "sector": "로봇·자동차"},
    {"ticker": "437730.KQ", "name": "삼현", "sector": "로봇·자동차"},
    {"ticker": "012330.KS", "name": "현대모비스", "sector": "로봇·자동차"},
    {"ticker": "005380.KS", "name": "현대차", "sector": "로봇·자동차"},
    {"ticker": "000270.KS", "name": "기아", "sector": "로봇·자동차"},
    {"ticker": "307950.KS", "name": "현대오토에버", "sector": "로봇·자동차"},
    {"ticker": "389500.KQ", "name": "에스비비테크", "sector": "로봇·자동차"},
    {"ticker": "160190.KQ", "name": "하이젠알앤엠", "sector": "로봇·자동차"},
    {"ticker": "348340.KQ", "name": "뉴로메카", "sector": "로봇·자동차"},
    {"ticker": "117730.KQ", "name": "티로보틱스", "sector": "로봇·자동차"},
    {"ticker": "466100.KQ", "name": "클로봇", "sector": "로봇·자동차"},
    {"ticker": "204320.KS", "name": "HL만도", "sector": "로봇·자동차"},
    {"ticker": "005850.KS", "name": "에스엘", "sector": "로봇·자동차"},
    {"ticker": "161390.KS", "name": "한국타이어앤테크놀로지", "sector": "로봇·자동차"},

    # 전력·원전 (20)
    {"ticker": "267260.KS", "name": "HD현대일렉트릭", "sector": "전력·원전"},
    {"ticker": "010120.KS", "name": "LS ELECTRIC", "sector": "전력·원전"},
    {"ticker": "103590.KS", "name": "일진전기", "sector": "전력·원전"},
    {"ticker": "298040.KS", "name": "효성중공업", "sector": "전력·원전"},
    {"ticker": "001440.KS", "name": "대한전선", "sector": "전력·원전"},
    {"ticker": "034020.KS", "name": "두산에너빌리티", "sector": "전력·원전"},
    {"ticker": "000150.KS", "name": "두산(지주)", "sector": "전력·원전"},
    {"ticker": "052690.KS", "name": "한전기술", "sector": "전력·원전"},
    {"ticker": "083650.KQ", "name": "비에이치아이", "sector": "전력·원전"},
    {"ticker": "032820.KQ", "name": "우리기술", "sector": "전력·원전"},
    {"ticker": "062040.KS", "name": "산일전기", "sector": "전력·원전"},
    {"ticker": "033100.KQ", "name": "제룡전기", "sector": "전력·원전"},
    {"ticker": "000500.KS", "name": "가온전선", "sector": "전력·원전"},
    {"ticker": "006260.KS", "name": "LS(지주)", "sector": "전력·원전"},
    {"ticker": "051600.KS", "name": "한전KPS", "sector": "전력·원전"},
    {"ticker": "105840.KS", "name": "우진", "sector": "전력·원전"},
    {"ticker": "094820.KQ", "name": "일진파워", "sector": "전력·원전"},
    {"ticker": "000720.KS", "name": "현대건설", "sector": "전력·원전"},
    {"ticker": "028260.KS", "name": "삼성물산(지주)", "sector": "전력·원전"},
    {"ticker": "375500.KS", "name": "DL이앤씨", "sector": "전력·원전"},

    # 보안·광통신·SW (21)
    {"ticker": "053800.KQ", "name": "안랩", "sector": "보안·광통신"},
    {"ticker": "170790.KQ", "name": "파이오링크", "sector": "보안·광통신"},
    {"ticker": "263860.KQ", "name": "지니언스", "sector": "보안·광통신"},
    {"ticker": "032500.KQ", "name": "케이엠더블유", "sector": "보안·광통신"},
    {"ticker": "218410.KQ", "name": "RFHIC", "sector": "보안·광통신"},
    {"ticker": "138080.KQ", "name": "오이솔루션", "sector": "보안·광통신"},
    {"ticker": "010170.KQ", "name": "대한광통신", "sector": "보안·광통신"},
    {"ticker": "018260.KS", "name": "삼성에스디에스(SW)", "sector": "보안·광통신"},
    {"ticker": "035420.KS", "name": "NAVER(SW)", "sector": "보안·광통신"},
    {"ticker": "064400.KS", "name": "LG씨엔에스(SW)", "sector": "보안·광통신"},
    {"ticker": "032190.KQ", "name": "다우데이타(SW)", "sector": "보안·광통신"},
    {"ticker": "030520.KQ", "name": "한글과컴퓨터", "sector": "보안·광통신"},
    {"ticker": "042000.KQ", "name": "카페24", "sector": "보안·광통신"},
    {"ticker": "035720.KS", "name": "카카오", "sector": "보안·광통신"},
    {"ticker": "047560.KQ", "name": "이스트소프트", "sector": "보안·광통신"},
    {"ticker": "041020.KQ", "name": "폴라리스오피스", "sector": "보안·광통신"},
    {"ticker": "411080.KQ", "name": "샌즈랩", "sector": "보안·광통신"},
    {"ticker": "150900.KQ", "name": "파수AI", "sector": "보안·광통신"},
    {"ticker": "042510.KQ", "name": "라온시큐어", "sector": "보안·광통신"},
    {"ticker": "073490.KQ", "name": "이노와이어리스", "sector": "보안·광통신"},
    {"ticker": "321370.KQ", "name": "센서뷰", "sector": "보안·광통신"},

    # 바이오·미용의료 (23)
    {"ticker": "207940.KS", "name": "삼성바이오로직스", "sector": "바이오·미용"},
    {"ticker": "196170.KQ", "name": "알테오젠", "sector": "바이오·미용"},
    {"ticker": "000250.KQ", "name": "삼천당제약", "sector": "바이오·미용"},
    {"ticker": "310210.KQ", "name": "보로노이", "sector": "바이오·미용"},
    {"ticker": "347850.KQ", "name": "디앤디파마텍", "sector": "바이오·미용"},
    {"ticker": "141080.KQ", "name": "리가켐바이오", "sector": "바이오·미용"},
    {"ticker": "298380.KQ", "name": "에이비엘바이오", "sector": "바이오·미용"},
    {"ticker": "068270.KS", "name": "셀트리온", "sector": "바이오·미용"},
    {"ticker": "000100.KS", "name": "유한양행", "sector": "바이오·미용"},
    {"ticker": "214150.KQ", "name": "클래시스", "sector": "바이오·미용"},
    {"ticker": "214450.KQ", "name": "파마리서치", "sector": "바이오·미용"},
    {"ticker": "145020.KQ", "name": "휴젤", "sector": "바이오·미용"},
    {"ticker": "086900.KQ", "name": "메디톡스", "sector": "바이오·미용"},
    {"ticker": "336570.KQ", "name": "원텍", "sector": "바이오·미용"},
    {"ticker": "087010.KQ", "name": "펩트론", "sector": "바이오·미용"},
    {"ticker": "226950.KQ", "name": "올릭스", "sector": "바이오·미용"},
    {"ticker": "128940.KS", "name": "한미약품", "sector": "바이오·미용"},
    {"ticker": "237690.KQ", "name": "에스티팜", "sector": "바이오·미용"},
    {"ticker": "326030.KS", "name": "SK바이오팜", "sector": "바이오·미용"},
    {"ticker": "476830.KQ", "name": "알지노믹스", "sector": "바이오·미용"},
    {"ticker": "397030.KQ", "name": "에이프릴바이오", "sector": "바이오·미용"},
    {"ticker": "0009K0.KQ", "name": "에임드바이오", "sector": "바이오·미용"},
    {"ticker": "456160.KQ", "name": "지투지바이오", "sector": "바이오·미용"},

    # 조선 (15)
    {"ticker": "329180.KS", "name": "HD현대중공업", "sector": "조선"},
    {"ticker": "010140.KS", "name": "삼성중공업", "sector": "조선"},
    {"ticker": "009540.KS", "name": "HD한국조선해양", "sector": "조선"},
    {"ticker": "042660.KS", "name": "한화오션", "sector": "조선"},
    {"ticker": "443060.KS", "name": "HD현대마린솔루션", "sector": "조선"},
    {"ticker": "082740.KS", "name": "한화엔진", "sector": "조선"},
    {"ticker": "071970.KS", "name": "HD현대마린엔진", "sector": "조선"},
    {"ticker": "077970.KS", "name": "STX엔진", "sector": "조선"},
    {"ticker": "014620.KQ", "name": "성광벤드", "sector": "조선"},
    {"ticker": "023160.KQ", "name": "태광", "sector": "조선"},
    {"ticker": "013030.KQ", "name": "하이록코리아", "sector": "조선"},
    {"ticker": "033500.KQ", "name": "동성화인텍", "sector": "조선"},
    {"ticker": "017960.KS", "name": "한국카본", "sector": "조선"},
    {"ticker": "075580.KS", "name": "세진중공업", "sector": "조선"},
    {"ticker": "460930.KQ", "name": "현대힘스", "sector": "조선"},

    # 방산·우주 (14)
    {"ticker": "012450.KS", "name": "한화에어로스페이스", "sector": "방산·우주"},
    {"ticker": "064350.KS", "name": "현대로템", "sector": "방산·우주"},
    {"ticker": "079550.KS", "name": "LIG넥스원", "sector": "방산·우주"},
    {"ticker": "272210.KS", "name": "한화시스템", "sector": "방산·우주"},
    {"ticker": "047810.KS", "name": "한국항공우주", "sector": "방산·우주"},
    {"ticker": "103140.KS", "name": "풍산", "sector": "방산·우주"},
    {"ticker": "099320.KQ", "name": "쎄트렉아이", "sector": "방산·우주"},
    {"ticker": "451760.KQ", "name": "컨텍", "sector": "방산·우주"},
    {"ticker": "474170.KQ", "name": "루미르", "sector": "방산·우주"},
    {"ticker": "211270.KQ", "name": "AP위성", "sector": "방산·우주"},
    {"ticker": "462350.KQ", "name": "이노스페이스", "sector": "방산·우주"},
    {"ticker": "484870.KS", "name": "엠앤씨솔루션", "sector": "방산·우주"},
    {"ticker": "010820.KS", "name": "퍼스텍", "sector": "방산·우주"},
    {"ticker": "361390.KQ", "name": "제노코", "sector": "방산·우주"},

    # 금융·밸류업·지주 (20)
    {"ticker": "105560.KS", "name": "KB금융", "sector": "금융·밸류업"},
    {"ticker": "055550.KS", "name": "신한지주", "sector": "금융·밸류업"},
    {"ticker": "086790.KS", "name": "하나금융지주", "sector": "금융·밸류업"},
    {"ticker": "138040.KS", "name": "메리츠금융지주", "sector": "금융·밸류업"},
    {"ticker": "316140.KS", "name": "우리금융지주", "sector": "금융·밸류업"},
    {"ticker": "024110.KS", "name": "기업은행", "sector": "금융·밸류업"},
    {"ticker": "071050.KS", "name": "한국금융지주", "sector": "금융·밸류업"},
    {"ticker": "000810.KS", "name": "삼성화재", "sector": "금융·밸류업"},
    {"ticker": "005830.KS", "name": "DB손해보험", "sector": "금융·밸류업"},
    {"ticker": "032830.KS", "name": "삼성생명", "sector": "금융·밸류업"},
    {"ticker": "001450.KS", "name": "현대해상", "sector": "금융·밸류업"},
    {"ticker": "088350.KS", "name": "한화생명", "sector": "금융·밸류업"},
    {"ticker": "039490.KS", "name": "키움증권", "sector": "금융·밸류업"},
    {"ticker": "006800.KS", "name": "미래에셋증권", "sector": "금융·밸류업"},
    {"ticker": "005940.KS", "name": "NH투자증권", "sector": "금융·밸류업"},
    {"ticker": "016360.KS", "name": "삼성증권", "sector": "금융·밸류업"},
    {"ticker": "034730.KS", "name": "SK(지주)", "sector": "금융·밸류업"},
    {"ticker": "267250.KS", "name": "HD현대(지주)", "sector": "금융·밸류업"},
    {"ticker": "003550.KS", "name": "LG(지주)", "sector": "금융·밸류업"},
    {"ticker": "004800.KS", "name": "효성(지주)", "sector": "금융·밸류업"},

    # K뷰티·소비·엔터·유통·항공 (25)
    {"ticker": "278470.KS", "name": "에이피알", "sector": "K뷰티·소비"},
    {"ticker": "257720.KQ", "name": "실리콘투", "sector": "K뷰티·소비"},
    {"ticker": "003230.KS", "name": "삼양식품", "sector": "K뷰티·소비"},
    {"ticker": "352820.KS", "name": "하이브", "sector": "K뷰티·소비"},
    {"ticker": "192820.KS", "name": "코스맥스", "sector": "K뷰티·소비"},
    {"ticker": "161890.KS", "name": "한국콜마", "sector": "K뷰티·소비"},
    {"ticker": "241710.KQ", "name": "코스메카코리아", "sector": "K뷰티·소비"},
    {"ticker": "090430.KS", "name": "아모레퍼시픽", "sector": "K뷰티·소비"},
    {"ticker": "018290.KQ", "name": "브이티", "sector": "K뷰티·소비"},
    {"ticker": "439090.KQ", "name": "마녀공장", "sector": "K뷰티·소비"},
    {"ticker": "271560.KS", "name": "오리온", "sector": "K뷰티·소비"},
    {"ticker": "004370.KS", "name": "농심", "sector": "K뷰티·소비"},
    {"ticker": "003960.KS", "name": "사조대림", "sector": "K뷰티·소비"},
    {"ticker": "017810.KS", "name": "풀무원", "sector": "K뷰티·소비"},
    {"ticker": "035900.KQ", "name": "JYP Ent.", "sector": "K뷰티·소비"},
    {"ticker": "041510.KQ", "name": "에스엠", "sector": "K뷰티·소비"},
    {"ticker": "122870.KQ", "name": "와이지엔터테인먼트", "sector": "K뷰티·소비"},
    {"ticker": "376300.KQ", "name": "디어유", "sector": "K뷰티·소비"},
    {"ticker": "004170.KS", "name": "신세계", "sector": "K뷰티·소비"},
    {"ticker": "069960.KS", "name": "현대백화점", "sector": "K뷰티·소비"},
    {"ticker": "023530.KS", "name": "롯데쇼핑", "sector": "K뷰티·소비"},
    {"ticker": "139480.KS", "name": "이마트", "sector": "K뷰티·소비"},
    {"ticker": "499790.KS", "name": "GS피앤엘", "sector": "K뷰티·소비"},
    {"ticker": "007070.KS", "name": "GS리테일", "sector": "K뷰티·소비"},
    {"ticker": "003490.KS", "name": "대한항공", "sector": "K뷰티·소비"},

    # 2차전지·ESS (15)
    {"ticker": "373220.KS", "name": "LG에너지솔루션", "sector": "2차전지·ESS"},
    {"ticker": "006400.KS", "name": "삼성SDI", "sector": "2차전지·ESS"},
    {"ticker": "247540.KQ", "name": "에코프로비엠", "sector": "2차전지·ESS"},
    {"ticker": "086520.KQ", "name": "에코프로", "sector": "2차전지·ESS"},
    {"ticker": "003670.KS", "name": "포스코퓨처엠", "sector": "2차전지·ESS"},
    {"ticker": "066970.KS", "name": "엘앤에프", "sector": "2차전지·ESS"},
    {"ticker": "361610.KS", "name": "SK아이이테크놀로지", "sector": "2차전지·ESS"},
    {"ticker": "393890.KQ", "name": "더블유씨피", "sector": "2차전지·ESS"},
    {"ticker": "348370.KQ", "name": "엔켐", "sector": "2차전지·ESS"},
    {"ticker": "036830.KQ", "name": "솔브레인홀딩스", "sector": "2차전지·ESS"},
    {"ticker": "278280.KQ", "name": "천보", "sector": "2차전지·ESS"},
    {"ticker": "178320.KQ", "name": "서진시스템", "sector": "2차전지·ESS"},
    {"ticker": "137400.KQ", "name": "피엔티", "sector": "2차전지·ESS"},
    {"ticker": "243840.KQ", "name": "신흥에스이씨", "sector": "2차전지·ESS"},
    {"ticker": "091580.KQ", "name": "상신이디피", "sector": "2차전지·ESS"},
]


def safe_float(val, default=0.0):
    try:
        v = float(val)
        return default if (math.isnan(v) or math.isinf(v)) else v
    except Exception:
        return default


def download_in_chunks(tickers, chunk_size=50):
    unique = list(dict.fromkeys(tickers))
    data_map = {}
    for i in range(0, len(unique), chunk_size):
        chunk = unique[i : i + chunk_size]
        try:
            raw = yf.download(
                chunk,
                period="18mo",
                interval="1d",
                group_by="ticker",
                auto_adjust=True,
                threads=True,
                progress=False,
            )
            is_multi = isinstance(raw.columns, pd.MultiIndex)
            for t in chunk:
                try:
                    if is_multi:
                        if t not in raw.columns.get_level_values(0):
                            continue
                        df = raw[t].copy()
                    else:
                        df = raw.copy()
                    df = df[["Open", "High", "Low", "Close", "Volume"]].dropna(subset=["Close"])
                    df = df[df["Volume"].fillna(0) >= 0]
                    # 신규 상장주(예: ANT 앤스로픽)도 표시되도록 최소 10거래일 허용
                    if len(df) >= 10:
                        data_map[t] = df
                except Exception:
                    continue
        except Exception as e:
            print(f"Chunk download warning: {e}")
        if i + chunk_size < len(unique):
            time.sleep(0.6)
    return data_map


def pct_return(series, days):
    if len(series) < 2:
        return 0.0
    idx = max(0, len(series) - 1 - days)
    prev = safe_float(series.iloc[idx])
    curr = safe_float(series.iloc[-1])
    if prev <= 0:
        return 0.0
    return ((curr / prev) - 1.0) * 100.0


def find_swing_low(lows, lookback=45):
    if len(lows) < 10:
        return safe_float(lows.min())
    start_idx = max(0, len(lows) - lookback)
    window = lows.iloc[start_idx:-2].values if len(lows) > 6 else lows.values
    swing_lows = []
    for i in range(2, len(window) - 2):
        if window[i] <= min(window[i - 2 : i + 3]):
            swing_lows.append(float(window[i]))
    if swing_lows:
        return swing_lows[-1]
    fb_start = max(0, len(lows) - min(lookback, 20))
    end_idx = -2 if len(lows) > 5 else len(lows)
    return safe_float(lows.iloc[fb_start:end_idx].min())


def analyze_sector(item, df, bench_1m, bench_3m, market):
    close = df["Close"]
    ma_len = 50 if market == "US" else 20
    ma_ref = safe_float(close.rolling(ma_len, min_periods=1).mean().iloc[-1])
    curr = safe_float(close.iloc[-1])
    ret_1d = pct_return(close, 1)
    ret_1m = pct_return(close, 21)
    ret_3m = pct_return(close, 63)
    rs_1m = ret_1m - bench_1m
    rs_3m = ret_3m - bench_3m
    rs_score = (rs_1m * 0.4 + rs_3m * 0.6) if market == "US" else (rs_1m * 0.6 + rs_3m * 0.4)
    return {
        "ticker": item["ticker"],
        "name": item["name"],
        "price": round(curr, 2) if market == "US" else int(round(curr)),
        "ret_1d": round(ret_1d, 2),
        "ret_1m": round(ret_1m, 2),
        "ret_3m": round(ret_3m, 2),
        "rs_1m": round(rs_1m, 2),
        "rs_score": round(rs_score, 2),
        "above_trend": bool(curr > ma_ref),
    }


def analyze_stock(item, df, bench_1m, bench_3m, market):
    close = df["Close"]
    open_p = df["Open"]
    high = df["High"]
    low = df["Low"]
    vol = df["Volume"].fillna(0)
    n_bars = len(close)

    curr = safe_float(close.iloc[-1])
    prev_close = safe_float(close.iloc[-2])
    curr_open = safe_float(open_p.iloc[-1])
    curr_vol = safe_float(vol.iloc[-1])
    prev_vol = safe_float(vol.iloc[-2])

    ma20_s = close.rolling(20, min_periods=1).mean()
    ma50_s = close.rolling(50, min_periods=1).mean()
    ma60_s = close.rolling(60, min_periods=1).mean()
    ma120_s = close.rolling(120, min_periods=1).mean()
    ma200_s = close.rolling(200, min_periods=1).mean()

    ma20 = safe_float(ma20_s.iloc[-1])
    ma50 = safe_float(ma50_s.iloc[-1])
    ma60 = safe_float(ma60_s.iloc[-1])
    ma120 = safe_float(ma120_s.iloc[-1])
    ma200 = safe_float(ma200_s.iloc[-1])

    ma200_prev = safe_float(ma200_s.iloc[-21]) if n_bars > 21 else safe_float(ma200_s.iloc[0])
    ma60_prev = safe_float(ma60_s.iloc[-11]) if n_bars > 11 else safe_float(ma60_s.iloc[0])
    ma200_rising = bool(ma200 >= ma200_prev * 0.998)
    ma60_rising = bool(ma60 >= ma60_prev * 0.998)

    ret_1d = pct_return(close, 1)
    ret_1m = pct_return(close, 21)
    ret_3m = pct_return(close, 63)
    rs_1m = ret_1m - bench_1m
    rs_3m = ret_3m - bench_3m

    high_20d = safe_float(high.iloc[-min(20, n_bars):].max())
    dd_20d = ((curr / high_20d) - 1.0) * 100.0 if high_20d > 0 else 0.0

    vol_20d = safe_float(vol.iloc[-min(21, n_bars):-1].mean())
    vol_prev5d = safe_float(vol.iloc[-min(6, n_bars):-1].mean())
    vol_ratio = (curr_vol / vol_prev5d) if vol_prev5d > 0 else 1.0

    if market == "US":
        swing_low = find_swing_low(low, lookback=45)
        stop_dist_pct = ((curr - swing_low) / curr) * 100.0 if curr > 0 else 0.0
        ma_gap_pct = ((curr / ma50) - 1.0) * 100.0 if ma50 > 0 else 0.0

        # 신규 상장주(50일 미만)는 20일선 상회 시 추세 통과
        if n_bars < 50:
            c1_trend = bool(curr > ma20)
            long_trend_ok = bool(curr >= ma20 * 0.98)
        else:
            c1_trend = bool(curr > ma50 and ma50 > ma200 and ma200_rising)
            long_trend_ok = bool(ma50 > ma200 and ma200_rising)

        c2_rs = bool((ret_1m > bench_1m) or (ret_3m > bench_3m))
        c3_vol_dry = bool(vol_20d > 0 and vol_prev5d < vol_20d * 0.90)
        c4_low_hold = bool(curr > swing_low)
        c5_rebound = bool(
            (curr > prev_close)
            and (curr >= curr_open)
            and (curr_vol > max(vol_prev5d * 1.20, prev_vol * 1.05))
        )

        is_undercut = bool(
            (n_bars >= 50)
            and (-2.0 <= ma_gap_pct < 0.0)
            and long_trend_ok
            and c4_low_hold
            and c2_rs
            and (c3_vol_dry or c5_rebound)
        )
        undercut_label = f"50일선 {ma_gap_pct:.1f}% 언더컷" if is_undercut else ""

        near_ma = (abs((curr / ma20) - 1.0) <= 0.04) or (abs((curr / ma50) - 1.0) <= 0.05)
        in_pullback_zone = (-15.0 <= dd_20d <= -2.5) or near_ma

        breakdown_reasons = []
        if n_bars >= 50 and curr < ma50 and not is_undercut:
            breakdown_reasons.append(f"50일선 이탈 ({ma_gap_pct:.1f}%)")
        elif n_bars < 50 and curr < ma20:
            breakdown_reasons.append("신규상장 20일선 이탈")
        if not c4_low_hold:
            breakdown_reasons.append("직전 저점 이탈")
    else:
        swing_low = find_swing_low(low, lookback=25)
        stop_dist_pct = ((curr - swing_low) / curr) * 100.0 if curr > 0 else 0.0
        ma_gap_pct = ((curr / ma20) - 1.0) * 100.0 if ma20 > 0 else 0.0

        if n_bars < 60:
            c1_trend = bool(curr > ma20)
            long_trend_ok = True
        else:
            c1_trend = bool(curr > ma20 and ma20 > ma60 and ma60_rising)
            long_trend_ok = bool(curr > ma60 and ma20 > ma60 and ma60_rising)

        c2_rs = bool((ret_1m > bench_1m) or (ret_3m > bench_3m))
        c3_vol_dry = bool(vol_20d > 0 and vol_prev5d < vol_20d * 0.85)
        c4_low_hold = bool(curr > swing_low)
        c5_rebound = bool(
            (curr > prev_close)
            and (curr >= curr_open)
            and (curr_vol > max(vol_prev5d * 1.25, prev_vol * 1.10))
        )

        is_undercut = bool(
            (-2.0 <= ma_gap_pct < 0.0)
            and long_trend_ok
            and c4_low_hold
            and c2_rs
            and (c3_vol_dry or c5_rebound)
        )
        undercut_label = f"20일선 {ma_gap_pct:.1f}% 언더컷" if is_undercut else ""

        near_ma = (abs((curr / ma20) - 1.0) <= 0.045) or (abs((curr / ma60) - 1.0) <= 0.05)
        in_pullback_zone = (-18.0 <= dd_20d <= -2.5) or near_ma

        breakdown_reasons = []
        if n_bars >= 60 and curr < ma60:
            breakdown_reasons.append("60일선 붕괴")
        elif curr < ma20 and not is_undercut:
            breakdown_reasons.append(f"20일선 이탈 ({ma_gap_pct:.1f}%)")
        if not c4_low_hold:
            breakdown_reasons.append("직전 저점 이탈")

    checks = {
        "c1_trend": c1_trend,
        "c2_rs": c2_rs,
        "c3_vol_dry": c3_vol_dry,
        "c4_low_hold": c4_low_hold,
        "c5_rebound": c5_rebound,
    }
    score = sum(checks.values())

    if breakdown_reasons:
        stage = "breakdown"
    elif is_undercut:
        stage = "undercut"
    elif c1_trend and c2_rs and c4_low_hold and c5_rebound and (dd_20d <= -1.0 or c3_vol_dry):
        stage = "rebound"
    elif c1_trend and c2_rs and c4_low_hold and in_pullback_zone:
        stage = "pullback"
    elif c1_trend and c2_rs:
        stage = "leader"
    else:
        stage = "neutral"

    last_date = df.index[-1].strftime("%Y-%m-%d")
    fmt = (lambda x: round(x, 2)) if market == "US" else (lambda x: int(round(x)))

    return {
        "ticker": item["ticker"],
        "code": item["ticker"].split(".")[0],
        "name": item["name"],
        "sector": item["sector"],
        "market": market,
        "price": fmt(curr),
        "ret_1d": round(ret_1d, 2),
        "ret_1m": round(ret_1m, 2),
        "ret_3m": round(ret_3m, 2),
        "rs_1m": round(rs_1m, 2),
        "rs_3m": round(rs_3m, 2),
        "ma20": fmt(ma20),
        "ma50": fmt(ma50),
        "ma60": fmt(ma60),
        "ma120": fmt(ma120),
        "ma200": fmt(ma200),
        "ma_gap_pct": round(ma_gap_pct, 2),
        "dd_20d": round(dd_20d, 2),
        "swing_low": fmt(swing_low),
        "stop_dist_pct": round(stop_dist_pct, 2),
        "vol_ratio": round(vol_ratio, 2),
        "checks": checks,
        "score": score,
        "stage": stage,
        "is_undercut": is_undercut,
        "undercut_label": undercut_label,
        "breakdown_reasons": breakdown_reasons,
        "last_date": last_date,
    }


def build_market_data(market, bench_tickers, sector_list, stock_list):
    all_tickers = (
        list(bench_tickers.values())
        + [s["ticker"] for s in sector_list]
        + [s["ticker"] for s in stock_list]
    )
    data_map = download_in_chunks(all_tickers, chunk_size=50)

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
            sectors.append(analyze_sector(s, data_map[s["ticker"]], main_bench["ret_1m"], main_bench["ret_3m"], market))
    sectors.sort(key=lambda x: x["rs_score"], reverse=True)

    stocks = []
    seen = set()
    for st in stock_list:
        if st["ticker"] in seen or st["ticker"] not in data_map:
            continue
        seen.add(st["ticker"])
        if market == "KR" and st["ticker"].endswith(".KQ") and "sub" in bench_stats:
            b1m = bench_stats["sub"]["ret_1m"]
            b3m = bench_stats["sub"]["ret_3m"]
        else:
            b1m = main_bench["ret_1m"]
            b3m = main_bench["ret_3m"]
        stocks.append(analyze_stock(st, data_map[st["ticker"]], b1m, b3m, market))

    stage_order = {"rebound": 0, "undercut": 1, "pullback": 2, "leader": 3, "breakdown": 4, "neutral": 5}
    stocks.sort(key=lambda x: (stage_order.get(x["stage"], 9), -x["score"], -(x["rs_1m"] + x["rs_3m"])))

    return {
        "benchmarks": bench_stats,
        "sectors": sectors,
        "stocks": stocks,
    }


def main():
    kst = timezone(timedelta(hours=9))
    now_kst = datetime.now(kst).strftime("%Y-%m-%d %H:%M KST")

    print("Fetching US market data (194 stocks + 13 sector ETFs)...")
    us_data = build_market_data("US", {"main": "SPY"}, US_SECTORS, US_STOCKS)

    print("Fetching KR market data (210 stocks + 10 sector ETFs)...")
    kr_data = build_market_data("KR", {"main": "^KS11", "sub": "^KQ11"}, KR_SECTORS, KR_STOCKS)

    output = {
        "updated_at": now_kst,
        "version": "v3.2",
        "US": us_data,
        "KR": kr_data,
    }

    with open("data.json", "w", encoding="utf-8") as f:
        json.dump(output, f, ensure_ascii=False, indent=2)

    print(f"Done! US={len(us_data['stocks'])}, KR={len(kr_data['stocks'])} saved at {now_kst}")


if __name__ == "__main__":
    main()
