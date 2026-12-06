"""서울 어린이 보행 교통사고 분석 | 산업데이터시각화 개인 프로젝트.

- KRDS 정부 디자인 시스템 참고 UI · Pretendard GOV 웹폰트
- 연도별 영역그래프, 사고 다발지역 추이, 전년 대비 증감
- 자치구 순위, 자치구×연도 히트맵, 연도별 자치구 분포 박스플롯
- 5개 상단 탭: 사고 다발지역 지도와 과거 다발지역 변화 분석, 공통 필터, 표 및 CSV 다운로드

필요한 파일: 이 app.py와 동일한 폴더의 CSV 3개.
상단 사진: 안전한_등굣길_횡단보도.png (없으면 텍스트형 헤더로 대체).
외부 데이터 API 키는 필요하지 않습니다.
"""

from pathlib import Path
import html
import base64

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ───────────────────── 0. 앱 설정과 디자인 ─────────────────────
st.set_page_config(
    page_title="서울 어린이 보행 교통사고 분석",
    page_icon="🚸",
    layout="wide",
    initial_sidebar_state="expanded",
)

HERE = Path(__file__).resolve().parent


def load_hero_image():
    """앱 폴더의 횡단보도 사진을 데이터 URL로 변환합니다."""
    photo = HERE / "안전한_등굣길_횡단보도.png"
    if not photo.is_file():
        return ""
    return "data:image/png;base64," + base64.b64encode(photo.read_bytes()).decode("ascii")

NAVY = "#152F4B"
NAVY_DARK = "#102B46"
BLUE = "#D9535B"
TEAL = "#CA8400"
TEAL_LIGHT = "#FFE6AE"
INK = "#172B41"
MUTED = "#69788A"
GRID = "#EFE7DD"
BG = "#F7F8FA"
WHITE = "#FFFFFF"
FONT = "Pretendard GOV, Malgun Gothic, Apple SD Gothic Neo, sans-serif"

st.markdown(
    """
    <style>
    /* KRDS(krds.go.kr)의 색상·서체·계층 원칙을 참고한 개인 프로젝트 UI. */
    /* 국내 공공서비스 기본 서체: Pretendard GOV (공식 KRDS 개발자 가이드 CDN). */
    @import url('https://cdn.jsdelivr.net/gh/orioncactus/pretendard@v1.3.9/dist/web/static/pretendard-gov-dynamic-subset.min.css');
    :root { color-scheme: light; }
    html, body, .stApp,
    .stApp button, .stApp input, .stApp textarea, .stApp label,
    .stApp [data-testid="stMarkdownContainer"],
    .stApp [data-testid="stMetric"], .stApp [data-testid="stWidgetLabel"] {
        font-family: 'Pretendard GOV', 'Malgun Gothic', 'Apple SD Gothic Neo', sans-serif !important;
    }
    .stApp { background: #F7F8FA; color: #172B41; }
    .block-container { max-width: 1460px; padding-top: 1.15rem; padding-bottom: 3rem; }
    [data-testid="stHeader"] { background: rgba(247,248,250,.97); }
    [data-testid="stDecoration"] { display: none; }

    /* 검색 조건 — 흰 바탕·명확한 계층·넉넉한 조작 영역 */
    [data-testid="stSidebar"] {
        background: #152F4B; border-right: 1px solid #41586F;
    }
    [data-testid="stSidebar"] [data-testid="stSidebarContent"] { padding-top: 1rem; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] [data-testid="stWidgetLabel"] { color: #F1F4F8 !important; }
    [data-testid="stSidebar"] [data-testid="stCaptionContainer"] { color: #C5D0DB !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: #F1F4F8 !important; }
    [data-testid="stSidebar"] hr { border-color: #43586D !important; margin: 1.15rem 0; }
    [data-testid="stSidebar"] button[kind="secondary"] {
        background: #FFC64A !important; color: #152F4B !important;
        border: 1px solid #D8A032 !important; border-radius: 5px !important;
        font-weight: 700 !important;
    }
    [data-testid="stSidebar"] button[kind="secondary"]:hover {
        background: #FFDF83 !important; border-color: #D5A33E !important;
    }
    [data-testid="stSidebar"] input[type="radio"] { accent-color: #FFC64A; }
    .sidebar-eyebrow { color: #FFCE5D; font-weight: 700; font-size: .81rem; letter-spacing: 0; }
    .sidebar-heading { font-size: 1.40rem; font-weight: 700; color: #FFFFFF;
                       margin: 4px 0 9px; letter-spacing: -.35px; }
    .sidebar-help { color: #D9E3EC; font-size: .88rem; line-height: 1.65; margin-bottom: 20px; }
    .sidebar-foot { color: #CBD6E1; font-size: .81rem; line-height: 1.7; }

    /* 타이포그래피: 제목/본문 두 단계 굵기(700/400), 장식적 영어/배너 최소화 */
    .page-eyebrow { color: #9E6B16; font-size: .85rem; font-weight: 700; letter-spacing: 0; }
    .page-title { color: #152F4B; font-size: clamp(1.8rem, 2.7vw, 2.25rem);
                  font-weight: 700; letter-spacing: -.8px; line-height: 1.34;
                  margin: 8px 0 7px; }
    .page-subtitle { color: #405267; font-size: .94rem; line-height: 1.65;
                     margin: 0 0 13px; }
    .page-rule { border-bottom: 1px solid #E5DDD0; margin: 15px 0 20px; }
    .pill { display: inline-block; background: transparent; border-right: 1px solid #E1D7C7;
            color: #536275; border-radius: 0; font-size: .79rem;
            padding: 2px 13px 2px 0; margin: 0 13px 3px 0; }
    .pill:last-of-type { border: none; }

    /* KPI: 숫자의 정보 위계가 드러나도록 그림자·상단 컬러바 제거 */
    [data-testid="stMetric"] {
        background: #FFFFFF; border: 1px solid #E6DFD3;
        border-radius: 6px; box-shadow: none; padding: 16px 17px 15px;
        min-height: 112px;
    }
    [data-testid="stMetricLabel"] { color: #536276 !important; font-size: .89rem;
                                      font-weight: 400 !important; }
    [data-testid="stMetricValue"] { color: #152F4B !important; font-size: 1.85rem !important;
                                      letter-spacing: -.5px; font-weight: 700 !important; }
    .kpi-caption { color: #617083; font-size: .81rem; line-height: 1.6;
                   margin: 12px 0 11px; }

    /* 동등한 5개 내비게이션 탭 — 버튼에는 넉넉한 클릭 영역 */
    [data-testid="stTabs"] [data-baseweb="tab-list"] {
        display: flex !important; width: 100% !important; align-items: stretch !important;
        gap: 0 !important; padding: 0 !important;
        border: 1px solid #DCC79E !important; border-radius: 6px !important;
        overflow: hidden !important; background: #FFFFFF !important;
        margin: 13px 0 20px !important;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"] {
        flex: 1 1 0 !important; min-width: 0 !important; min-height: 53px !important;
        justify-content: center !important; text-align: center !important;
        padding: 12px 9px !important; background: #FFFFFF !important;
        color: #536276 !important; border: 0 !important;
        border-right: 1px solid #E8DFD0 !important;
        border-bottom: 3px solid transparent !important;
        font-weight: 400 !important; border-radius: 0 !important;
        transition: background .12s ease;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"]:last-child { border-right: none !important; }
    [data-testid="stTabs"] button[data-baseweb="tab"] p {
        color: inherit !important; font-size: .92rem !important; font-weight: inherit !important;
        line-height: 1.4 !important; white-space: normal !important;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"]:hover { background: #FFF7E5 !important; }
    [data-testid="stTabs"] button[data-baseweb="tab"][aria-selected="true"] {
        color: #152F4B !important; font-weight: 700 !important;
        background: #FFF0C6 !important; border-bottom-color: #CA8400 !important;
    }
    [data-testid="stTabs"] button[data-baseweb="tab"]:focus-visible {
        outline: 3px solid #A66A00 !important; outline-offset: -3px !important;
    }
    [data-testid="stTabs"] [data-baseweb="tab-highlight"],
    [data-testid="stTabs"] [data-baseweb="tab-border"] { display: none !important; }

    /* 04번 탭 설명은 경고가 아닌 차분한 안내형 카드로 표시 */
    .feature-intro {
        background: #F0F5FA; border: 1px solid #D9E5EE;
        border-left: 4px solid #51718D; border-radius: 5px;
        padding: 13px 17px; color: #334B63;
        font-size: .9rem; line-height: 1.8; margin: 0 0 19px;
    }
    .feature-intro strong { color: #152F4B; }

    /* 섹션과 차트: 좁은 테두리, 명료한 레이블, 불필요한 장식 제거 */
    .section-label { color: #B47B17; font-size: .80rem; font-weight: 700;
                     letter-spacing: 0; margin-bottom: 3px; }
    .section-title { color: #152F4B; font-weight: 700; font-size: 1.35rem;
                     margin: 2px 0 5px; letter-spacing: -.3px; }
    .section-desc { color: #58697C; font-size: .88rem; margin-bottom: 18px;
                    line-height: 1.6; }
    .chart-label { color: #243B54; font-weight: 700; font-size: .99rem;
                   margin: 10px 0 12px; }
    [data-testid="stPlotlyChart"] {
        background: #FFFFFF; border: 1px solid #E7DED2;
        border-radius: 6px; padding: 6px 6px 1px; box-shadow: none;
    }
    .data-note { background: #F1F5F9; border-left: 3px solid #9DB3C6;
                 border-radius: 3px; padding: 11px 15px; color: #3F5164;
                 font-size: .86rem; line-height: 1.7; margin: 12px 0; }
    .data-note b { color: #1B3B58; }
    .limit-card { background: #FFFFFF; border: 1px solid #DBE4EC;
                  border-top: 3px solid #9CB2C5; border-radius: 6px;
                  padding: 17px 18px; min-height: 212px; color: #44566B;
                  font-size: .89rem; line-height: 1.7; }
    .limit-card h4 { font-size: 1rem; color: #152F4B; margin: 0 0 10px; }
    .limit-card p { margin: 0 0 11px; }
    .limit-card .limit-step { color: #315B7D; font-size: .85rem; }
    .research-roadmap { background: #EDF3F8; border: 1px solid #DCE5ED;
                        border-radius: 5px; color: #314860; padding: 14px 17px;
                        line-height: 1.75; font-size: .88rem; margin-top: 15px; }
    .insight-card { border: 1px solid #E7DED2; border-top: 2px solid #E2AC43;
                    border-radius: 5px; background: white; padding: 18px;
                    color: #536276; line-height: 1.7; min-height: 150px; font-size: .9rem; }
    .insight-card h4 { color: #152F4B; font-size: 1rem; margin: 0 0 10px; font-weight: 700; }
    .foot-source { color: #526476; font-size: .84rem; line-height: 1.7; }
    .stApp a { color: #A66D08; }
    .stApp a:hover { color: #7B5109; }
    [data-testid="stExpander"] { border-color: #E7DED2; }
    hr { border-color: #E7DED2 !important; }

    @media (max-width: 920px) {
        .block-container { padding-top: .9rem; }
        .page-title { font-size: 1.7rem; }
        [data-testid="stTabs"] button[data-baseweb="tab"] { padding: 9px 4px !important; min-height: 62px !important; }
        [data-testid="stTabs"] button[data-baseweb="tab"] p { font-size: .81rem !important; }
    }
    @media (max-width: 560px) {
        [data-testid="stTabs"] [data-baseweb="tab-list"] { overflow-x: auto !important; }
        [data-testid="stTabs"] button[data-baseweb="tab"] { flex: 0 0 145px !important; min-width: 145px !important; }
    }

    /* 사진형 헤더: 공공데이터 UI 위계는 유지하되 주제와 연결되는 실사 사진 사용 */
    .photo-hero {
        position: relative;
        min-height: 286px;
        overflow: hidden;
        border: 1px solid #E6B143;
        border-radius: 8px;
        margin: 0 0 23px;
        background-color: #152F4B;
        background-repeat: no-repeat;
        background-position: center, right center;
        background-size: cover, auto 100%;
        box-shadow: 0 2px 9px rgba(22, 45, 70, .09);
    }
    .photo-hero-content {
        position: relative;
        z-index: 1;
        max-width: 67%;
        padding: 33px 39px 30px;
    }
    .photo-hero-kicker {
        color: #FFCE5D;
        font-size: .82rem;
        font-weight: 500;
        letter-spacing: 0;
        margin-bottom: 11px;
    }
    .photo-hero-title {
        color: #FFCF61;
        font-size: clamp(1.8rem, 2.6vw, 2.35rem);
        font-weight: 700;
        letter-spacing: -.65px;
        line-height: 1.33;
        margin: 0 0 13px;
    }
    .photo-hero-desc {
        color: #F3F4F6;
        font-size: .95rem;
        font-weight: 400;
        line-height: 1.65;
        margin: 0 0 18px;
        max-width: 680px;
    }
    .photo-hero-meta { display: flex; flex-wrap: wrap; gap: 7px; }
    .photo-hero-meta span {
        display: inline-block;
        font-size: .78rem;
        font-weight: 400;
        color: #FFF1D5;
        border: 1px solid rgba(255, 226, 149, .42);
        border-radius: 4px;
        padding: 5px 9px;
        background: rgba(21, 47, 75, .37);
    }
    @media (max-width: 900px) {
        .photo-hero { min-height: 255px; background-size: cover, auto 100%; }
        .photo-hero-content { max-width: 81%; padding: 26px 24px; }
        .photo-hero-title { font-size: 1.75rem; }
    }
    @media (max-width: 600px) {
        .photo-hero-content { max-width: 100%; padding: 25px 18px; }
        .photo-hero-title { font-size: 1.48rem; }
        .photo-hero-desc { font-size: .85rem; }
        .photo-hero-meta span { font-size: .72rem; }
    }
    </style>
    """,
    unsafe_allow_html=True,
)


# ───────────────────── 1. 데이터 읽기 ─────────────────────
@st.cache_data(show_spinner=False)
def load_data():
    files = {
        "city": "seoul_child_traffic_city_2010_2025.csv",
        "districts": "seoul_child_traffic_district_2010_2025.csv",
        "hotspots": "seoul_child_hotspots_2012_2025.csv",
    }
    missing = [name for name in files.values() if not (HERE / name).is_file()]
    if missing:
        raise FileNotFoundError("CSV 파일 누락: " + ", ".join(missing))

    city = pd.read_csv(HERE / files["city"], encoding="utf-8-sig")
    districts = pd.read_csv(HERE / files["districts"], encoding="utf-8-sig")
    hotspots = pd.read_csv(HERE / files["hotspots"], encoding="utf-8-sig")
    return city, districts, hotspots


try:
    city, districts, hotspots = load_data()
except (FileNotFoundError, pd.errors.ParserError) as exc:
    st.error(f"데이터 파일을 확인해 주세요. {exc}")
    st.stop()

ALL_DISTRICTS = sorted(districts["자치구"].dropna().unique().tolist())
METRICS = ("사고건수", "부상자수", "사망자수")


# ───────────────────── 2. 공통 분석 조건 ─────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-eyebrow">서울 어린이 보행 교통사고</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-heading">조회 조건</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-help">연도와 지역을 변경하면 주요 지표와 모든 시각화가 함께 변경됩니다.</div>', unsafe_allow_html=True)

    st.markdown("**분석 지역**")
    region_mode = st.radio("분석 지역 선택 방식", ["서울 전체", "자치구 직접 선택"],
                           label_visibility="collapsed", key="region_mode")
    if region_mode == "서울 전체":
        selected_districts = ALL_DISTRICTS
        st.caption("서울 25개 자치구를 포함합니다.")
    else:
        selected_districts = st.multiselect(
            "비교할 자치구", ALL_DISTRICTS,
            default=["강남구"] if "강남구" in ALL_DISTRICTS else ALL_DISTRICTS[:1],
            help="선택한 자치구의 자료만 집계합니다.",
        )

    st.divider()
    st.markdown("**분석 기간**")
    years = st.slider("연도 범위", 2012, 2025, (2012, 2025),
                      label_visibility="collapsed")
    st.caption(f"선택 기간: {years[0]}–{years[1]}년")

    st.divider()
    st.markdown("**비교 지표**")
    metric_label = st.selectbox("사고 비교 지표", list(METRICS),
                                label_visibility="collapsed")
    st.caption("차트의 지표는 사고건수·부상자수·사망자수 중 선택할 수 있습니다.")

    st.divider()
    if st.button("원본 CSV 다시 읽기", use_container_width=True):
        load_data.clear()
        st.rerun()

    st.markdown(
        '<div class="sidebar-foot">자료 기간<br>'
        '전체 사고 통계: 2010–2025<br>'
        '사고 다발지역: 2012–2025<br><br>'
        '분석은 두 자료의 공통 기간인 2012–2025년을 사용합니다.</div>',
        unsafe_allow_html=True,
    )


# ───────────────────── 3. 데이터 필터 및 집계 ─────────────────────
if not selected_districts:
    st.warning("자치구를 한 개 이상 선택해 주세요.")
    st.stop()

view = districts.loc[
    districts["연도"].between(years[0], years[1])
    & districts["자치구"].isin(selected_districts)
].copy()

hotspot_view = hotspots.loc[
    hotspots["연도"].between(years[0], years[1])
    & hotspots["자치구"].isin(selected_districts)
].copy()

if view.empty:
    st.warning("선택한 조건에 해당하는 사고 통계가 없습니다.")
    st.stop()

unit = "건" if metric_label == "사고건수" else "명"
trend = (view.groupby("연도", as_index=False)[metric_label]
         .sum().sort_values("연도"))
trend["연도"] = trend["연도"].astype(int)
trend["증감"] = trend[metric_label].diff()

hotspot_trend = (hotspot_view.groupby("연도").size()
                 .reindex(range(years[0], years[1] + 1), fill_value=0)
                 .rename("기록 수").reset_index())

ranking = (view.groupby("자치구", as_index=False)[metric_label]
           .sum().sort_values([metric_label, "자치구"], ascending=[False, True]))
ranking_top = ranking.head(12).sort_values(metric_label, ascending=True)

matrix = (view.pivot_table(index="자치구", columns="연도", values=metric_label,
                           aggfunc="sum", fill_value=0)
          .reindex(index=sorted(selected_districts),
                   columns=list(range(years[0], years[1] + 1)), fill_value=0))

# 같은 자치구에서 다른 연도에 선정된 대표 좌표가 100m 이내인 기록 쌍을 탐색합니다.
# 이는 공식적인 '동일 사고 다발지역' 판정이 아니라 공간적 근접성을 이용한 후보 탐색입니다.
def nearby_reselection_pairs(selected_hotspots, threshold_m=100):
    from math import asin, cos, radians, sin, sqrt

    rows = selected_hotspots.to_dict("records")
    output = []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a["자치구"] != b["자치구"] or int(a["연도"]) == int(b["연도"]):
                continue
            lat1, lon1 = radians(float(a["위도"])), radians(float(a["경도"]))
            lat2, lon2 = radians(float(b["위도"])), radians(float(b["경도"]))
            h = sin((lat2 - lat1) / 2) ** 2 + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2
            distance_m = 2 * 6371000 * asin(min(1.0, sqrt(h)))
            if distance_m <= threshold_m:
                left, right = (a, b) if int(a["연도"]) < int(b["연도"]) else (b, a)
                output.append({
                    "자치구": left["자치구"], "첫해": int(left["연도"]),
                    "나중해": int(right["연도"]), "첫 기록": left["장소"],
                    "나중 기록": right["장소"], "거리(m)": round(distance_m, 1),
                    "첫해 사고건수": int(left["사고건수"]),
                    "나중해 사고건수": int(right["사고건수"]),
                    "left": left, "right": right,
                })
    return sorted(output, key=lambda p: (p["자치구"], p["첫해"], p["나중해"], p["거리(m)"]))


nearby_pairs = nearby_reselection_pairs(hotspot_view)
median_by_year = view.groupby("연도")[metric_label].median()


# ───────────────────── 3-1. 과거 선정 후 최근 미선정 후보 탐색 ─────────────────────
# 데이터는 선정된 장소의 '대표 좌표'만 담으므로, 100m 기준은 공식적으로
# 동일한 사고 구역을 판정하는 기준이 아니라 탐색용 근접성 규칙입니다.
from math import asin, cos, radians, sin, sqrt


def hotspot_distance_m(a, b):
    """(위도, 경도) 한 쌍 사이 구면거리(m)."""
    lat1, lon1 = radians(float(a[0])), radians(float(a[1]))
    lat2, lon2 = radians(float(b[0])), radians(float(b[1]))
    h = (sin((lat2 - lat1) / 2) ** 2
         + cos(lat1) * cos(lat2) * sin((lon2 - lon1) / 2) ** 2)
    return 2 * 6371000 * asin(min(1.0, sqrt(h)))


def group_nearby_hotspot_records(data, threshold_m=100):
    """같은 자치구에서 서로 모든 좌표가 threshold 이내인 선정 기록을 묶습니다.

    연결사슬(A-B, B-C 근접이지만 A-C 원거리)이 한 장소로 잘못 묶이지 않도록
    하나의 묶음에 들어가는 모든 기존 기록과 거리를 확인합니다.
    여전히 공식적인 동일 장소 판정은 아닙니다.
    """
    if data.empty:
        return []

    ordered = data.sort_values(
        ["자치구", "연도", "위도", "경도"], kind="stable"
    ).to_dict("records")
    groups = []
    for item in ordered:
        loc = (item["위도"], item["경도"])
        matches = []
        for idx, group in enumerate(groups):
            if item["자치구"] != group["자치구"]:
                continue
            distances = [hotspot_distance_m(loc, (rec["위도"], rec["경도"]))
                         for rec in group["기록"]]
            if all(dist <= threshold_m for dist in distances):
                matches.append((sum(distances) / len(distances), idx))
        if matches:
            _, best_idx = min(matches)
            groups[best_idx]["기록"].append(item)
        else:
            groups.append({"자치구": item["자치구"], "기록": [item]})

    for idx, group in enumerate(groups, start=1):
        recs = sorted(group["기록"], key=lambda r: (int(r["연도"]), str(r["장소"])))
        years_found = sorted({int(rec["연도"]) for rec in recs})
        recent_rec = recs[-1]
        group.update({
            "번호": idx,
            "최초선정": years_found[0],
            "마지막선정": years_found[-1],
            "선정연도": years_found,
            "선정연도수": len(years_found),
            "선정기록수": len(recs),
            "대표장소": str(recent_rec["장소"]),
            "위도": float(recent_rec["위도"]),
            "경도": float(recent_rec["경도"]),
        })
    return groups


def recent_unselected_candidates(grouped, recent_start, threshold_m=100):
    """과거에는 선정되었으나 최근 기간에 근접한 대표 좌표가 없는 후보.

    그룹을 가르는 100m 근접성의 경계 때문에 거짓 미선정으로 판정하지 않도록,
    마지막으로 각 후보의 *모든 과거 기록*에서 최근 *모든 선정 기록*까지
    100m 이내인 사례가 하나라도 있는지 추가로 확인합니다.
    """
    recent_records = {}
    for group in grouped:
        for rec in group["기록"]:
            if int(rec["연도"]) >= recent_start:
                recent_records.setdefault(rec["자치구"], []).append(rec)

    candidates, active = [], []
    for group in grouped:
        if group["마지막선정"] >= recent_start:
            active.append(group)
            continue
        nearby_recent = recent_records.get(group["자치구"], [])
        any_recent_nearby = any(
            hotspot_distance_m((old["위도"], old["경도"]),
                               (new["위도"], new["경도"])) <= threshold_m
            for old in group["기록"] for new in nearby_recent
        )
        if not any_recent_nearby:
            candidates.append(group)
    candidates.sort(key=lambda g: (-g["선정연도수"], -g["마지막선정"],
                                   g["자치구"], g["대표장소"]))
    return candidates, active


def unselected_candidate_table(groups, recent_start, recent_end):
    rows = []
    for item in groups:
        rows.append({
            "자치구": item["자치구"],
            "대표 장소(마지막 선정 기록)": item["대표장소"],
            "최초 선정연도": item["최초선정"],
            "마지막 선정연도": item["마지막선정"],
            "과거 선정 연도 수": item["선정연도수"],
            "과거 선정 기록 수": item["선정기록수"],
            "과거 선정연도": ", ".join(map(str, item["선정연도"])),
            "최근 미선정 기간": f"{recent_start}–{recent_end}",
            "대표 위도": item["위도"],
            "대표 경도": item["경도"],
        })
    return pd.DataFrame(rows)


def create_unselected_map(candidates, active_groups, highlighted=None):
    rows = []
    for group, status in [(x, "과거 선정 후 최근 미선정 후보") for x in candidates] + [
        (x, "최근 선정 기록 있음") for x in active_groups
    ]:
        rows.append({
            "위도": group["위도"], "경도": group["경도"],
            "대표 장소": group["대표장소"], "자치구": group["자치구"],
            "구분": status,
            "마지막 선정연도": group["마지막선정"],
            "선정 연도 수": group["선정연도수"],
            "선정 연도": ", ".join(map(str, group["선정연도"])),
            "크기": max(1, group["선정연도수"]),
        })
    if not rows:
        return None
    plot_data = pd.DataFrame(rows)
    center = {"lat": float(plot_data["위도"].mean()),
              "lon": float(plot_data["경도"].mean())}
    zoom = 10 if len(selected_districts) > 3 else 11
    if highlighted is not None:
        center = {"lat": highlighted["위도"], "lon": highlighted["경도"]}
        zoom = 15

    fig = px.scatter_map(
        plot_data, lat="위도", lon="경도", color="구분", size="크기",
        size_max=17, hover_name="대표 장소",
        hover_data={"자치구": True, "마지막 선정연도": True,
                    "선정 연도 수": True, "선정 연도": True,
                    "크기": False, "위도": False, "경도": False},
        color_discrete_map={"과거 선정 후 최근 미선정 후보": "#E7A42D",
                            "최근 선정 기록 있음": "#D9535B"},
        category_orders={"구분": ["과거 선정 후 최근 미선정 후보", "최근 선정 기록 있음"]},
        center=center, zoom=zoom, height=610,
    )
    fig.update_layout(
        map_style="open-street-map",
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor=WHITE,
        font=dict(family=FONT, color=INK),
        legend=dict(title="선정 기록 분류", x=0.01, y=0.99,
                    bgcolor="rgba(255,255,255,0.92)"),
    )
    if highlighted is not None:
        fig.add_trace(go.Scattermap(
            lat=[highlighted["위도"]], lon=[highlighted["경도"]],
            mode="markers", marker=dict(size=29, color=NAVY),
            hovertext=["선택한 미선정 후보: " + highlighted["대표장소"]],
            hoverinfo="text", name="선택한 장소",
        ))
    return fig


def create_hotspot_selection_timeline(group, start_year, end_year, recent_start):
    selected_years = set(group["선정연도"])
    years_axis = list(range(start_year, end_year + 1))
    labels = [
        f"{y}년: {'다발지역 선정' if y in selected_years else '선정 기록 없음'}"
        for y in years_axis
    ]
    colors = ["#CA8400" if y in selected_years else "#D8E1EA" for y in years_axis]
    fig = go.Figure(go.Bar(
        x=years_axis, y=[1] * len(years_axis), marker_color=colors,
        hovertext=labels, hovertemplate="%{hovertext}<extra></extra>",
    ))
    style_figure(fig, 215)
    fig.update_xaxes(title="연도", dtick=1)
    fig.update_yaxes(visible=False, range=[0, 1.12], showgrid=False)
    fig.add_vline(x=recent_start - 0.5, line_dash="dash",
                  line_color="#7C8794", line_width=1.5)
    fig.update_layout(bargap=0.22, margin=dict(l=12, r=8, t=15, b=30))
    return fig


# ───────────────────── 4. 공통 차트 스타일 및 함수 ─────────────────────
def style_figure(fig, height=365):
    fig.update_layout(
        height=height,
        paper_bgcolor=WHITE, plot_bgcolor=WHITE,
        font=dict(family=FONT, color=INK, size=12),
        margin=dict(l=14, r=20, t=18, b=22),
        hoverlabel=dict(bgcolor="white", font_size=12, font_color=NAVY_DARK),
        showlegend=False,
    )
    fig.update_xaxes(showgrid=False, linecolor=GRID, zeroline=False,
                     tickfont=dict(color=MUTED))
    fig.update_yaxes(showgrid=True, gridcolor=GRID, zeroline=False,
                     tickfont=dict(color=MUTED))
    return fig


def section(number, title, desc):
    st.markdown(f'<div class="section-label">분석 {number}</div>'
                f'<div class="section-title">{title}</div>'
                f'<div class="section-desc">{desc}</div>',
                unsafe_allow_html=True)


def chart_title(text):
    st.markdown(f'<div class="chart-label">{html.escape(text)}</div>',
                unsafe_allow_html=True)


def note(text):
    st.markdown(f'<div class="data-note">{text}</div>', unsafe_allow_html=True)


def create_area_chart():
    # 면적은 사고건수 총량의 시각적 강조용이며, 인구 대비 위험도를 의미하지 않음.
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=trend["연도"], y=trend[metric_label], mode="lines+markers",
        name=metric_label,
        line=dict(color=BLUE, width=3),
        marker=dict(size=7, color=BLUE, line=dict(color=WHITE, width=1.3)),
        fill="tozeroy", fillcolor="rgba(217,83,91,0.12)",
        hovertemplate=f"%{{x}}년<br>{metric_label}: %{{y:,.0f}}{unit}<extra></extra>",
    ))
    style_figure(fig, 362)
    fig.update_xaxes(title="연도", dtick=1)
    fig.update_yaxes(title=f"{metric_label} ({unit})", rangemode="tozero")
    return fig


def create_hotspot_trend_chart():
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=hotspot_trend["연도"], y=hotspot_trend["기록 수"],
        mode="lines+markers", name="다발지역 선정 기록",
        line=dict(color=TEAL, width=2.5),
        marker=dict(size=6, color=TEAL),
        hovertemplate="%{x}년<br>다발지역 선정 기록: %{y:,}개<extra></extra>",
    ))
    style_figure(fig, 325)
    fig.update_xaxes(title="연도", dtick=1)
    fig.update_yaxes(title="선정 기록 수 (개)", rangemode="tozero")
    return fig


def create_yoy_chart():
    # 필터된 기간 내 첫해는 전년도 기준치가 없어 표시하지 않음.
    data = trend.dropna(subset=["증감"]).copy()
    colors = ["#D9535B" if value > 0 else "#315B7D" for value in data["증감"]]
    fig = go.Figure()
    fig.add_trace(go.Bar(
        x=data["연도"], y=data["증감"],
        marker=dict(color=colors),
        customdata=data[metric_label],
        hovertemplate=("%{x}년<br>전년 대비: %{y:+,.0f}" + unit +
                       "<br>해당 연도: %{customdata:,.0f}" + unit + "<extra></extra>"),
    ))
    style_figure(fig, 325)
    fig.add_hline(y=0, line_color="#A6A8AD", line_width=1)
    fig.update_xaxes(title="연도", dtick=1)
    fig.update_yaxes(title=f"전년 대비 증감 ({unit})", zeroline=False)
    return fig


def create_ranking_chart():
    fig = px.bar(
        ranking_top, x=metric_label, y="자치구", orientation="h",
        text=metric_label, color_discrete_sequence=[BLUE],
    )
    fig.update_traces(
        texttemplate="%{x:,.0f}", textposition="outside", cliponaxis=False,
        hovertemplate=f"%{{y}}<br>{metric_label}: %{{x:,.0f}}{unit}<extra></extra>",
        marker_line_width=0,
    )
    style_figure(fig, 485)
    fig.update_layout(margin=dict(l=8, r=57, t=15, b=24))
    fig.update_xaxes(title=f"{metric_label} ({unit})", showgrid=True,
                     gridcolor=GRID, rangemode="tozero")
    fig.update_yaxes(title="", showgrid=False, categoryorder="array",
                     categoryarray=ranking_top["자치구"].tolist())
    return fig


def create_region_change_chart():
    """선택 기간의 시작·마지막 연도 간 자치구별 지표 증감률을 비교합니다."""
    start_year, end_year = years
    first_values = view.loc[view["연도"].eq(start_year), ["자치구", metric_label]]
    last_values = view.loc[view["연도"].eq(end_year), ["자치구", metric_label]]
    first_values = first_values.rename(columns={metric_label: "시작"})
    last_values = last_values.rename(columns={metric_label: "마지막"})
    compared = first_values.merge(last_values, on="자치구", how="inner")
    compared = compared.loc[compared["시작"].gt(0)].copy()
    if compared.empty:
        return None, 0

    compared["변화율"] = ((compared["마지막"] - compared["시작"]) / compared["시작"] * 100)
    compared = compared.sort_values(["변화율", "자치구"], ascending=[True, True])
    colors = ["#D9535B" if v > 0 else ("#315B7D" if v < 0 else "#9CA8B2")
              for v in compared["변화율"]]
    import numpy as np
    fig = go.Figure(go.Bar(
        x=compared["변화율"], y=compared["자치구"], orientation="h",
        marker_color=colors,
        text=[f"{v:+.1f}%" for v in compared["변화율"]],
        textposition="outside", cliponaxis=False,
        customdata=np.stack([compared["시작"], compared["마지막"]], axis=-1),
        hovertemplate=("%{y}<br>" + str(start_year) + "년: %{customdata[0]:,.0f}" + unit +
                       "<br>" + str(end_year) + "년: %{customdata[1]:,.0f}" + unit +
                       "<br>변화율: %{x:+.1f}%<extra></extra>"),
    ))
    style_figure(fig, max(360, 26 * len(compared) + 100))
    fig.update_layout(margin=dict(l=10, r=68, t=17, b=40))
    fig.add_vline(x=0, line_width=1.3, line_color="#778596")
    fig.update_yaxes(title="", showgrid=False, categoryorder="array",
                     categoryarray=compared["자치구"].tolist())
    fig.update_xaxes(title=f"{start_year}년 대비 {end_year}년 변화율 (%)",
                     ticksuffix="%", zeroline=False, showgrid=True, gridcolor=GRID)
    return fig, len(compared)


def create_heatmap(show_numbers=False):
    colors = [[0.0, "#FFF9E9"], [0.32, "#FFE4B2"],
              [0.68, "#F2A46B"], [1.0, "#C44D52"]]
    fig = px.imshow(
        matrix, aspect="auto", color_continuous_scale=colors,
        labels={"x": "연도", "y": "자치구", "color": f"{metric_label} ({unit})"},
        text_auto=",.0f" if show_numbers else False,
    )
    fig.update_traces(
        hovertemplate=f"%{{y}} · %{{x}}년<br>{metric_label}: %{{z:,.0f}}{unit}<extra></extra>"
    )
    fig.update_layout(
        height=max(355, min(865, len(selected_districts) * 28 + 135)),
        paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family=FONT, color=INK, size=11),
        margin=dict(l=26, r=17, t=12, b=26),
        coloraxis_colorbar=dict(title=unit, thickness=13),
    )
    fig.update_xaxes(type="category", side="bottom", title="연도",
                     tickangle=0, showgrid=False)
    fig.update_yaxes(type="category", title="자치구", autorange="reversed",
                     showgrid=False)
    return fig


def create_boxplot():
    # 한 해에 25개 구의 사고건수 25개 값 → 중앙값·IQR·이상치.
    # 개별 사고 기록 1건씩을 분포로 표현한 것이 절대 아님.
    chart_df = view[["연도", "자치구", metric_label]].copy()
    chart_df["연도표기"] = chart_df["연도"].astype(str)
    fig = px.box(
        chart_df, x="연도표기", y=metric_label, points="all",
        hover_name="자치구",
        color_discrete_sequence=[BLUE],
        labels={"연도표기": "연도", metric_label: f"자치구별 {metric_label} ({unit})"},
    )
    fig.update_traces(
        marker=dict(color=TEAL, size=5, opacity=0.75),
        jitter=0.35, pointpos=0,
        line=dict(color=BLUE, width=1.7),
        fillcolor="rgba(217,83,91,0.16)",
    )
    style_figure(fig, 390)
    fig.update_xaxes(
        title="연도",
        type="category",
        categoryorder="array",
        categoryarray=[str(y) for y in range(years[0], years[1] + 1)],
        tickmode="array",
        tickvals=[str(y) for y in range(years[0], years[1] + 1)],
        tickangle=-45,
        tickfont=dict(size=10),
    )
    fig.update_yaxes(title=f"자치구별 {metric_label} ({unit})", rangemode="tozero")
    return fig


def create_hotspot_map(highlight_pair=None):
    center = {
        "lat": float(hotspot_view["위도"].mean()),
        "lon": float(hotspot_view["경도"].mean()),
    }
    zoom = 11 if len(selected_districts) <= 3 else 10
    if highlight_pair is not None:
        left, right = highlight_pair["left"], highlight_pair["right"]
        center = {"lat": (float(left["위도"]) + float(right["위도"])) / 2,
                  "lon": (float(left["경도"]) + float(right["경도"])) / 2}
        zoom = 15
    fig = px.scatter_map(
        hotspot_view, lat="위도", lon="경도", size="사고건수",
        color="사고건수", size_max=18,
        color_continuous_scale=[[0, "#FFE8B4"], [.5, "#EFAD4E"], [1, "#CC5158"]],
        hover_name="장소",
        hover_data={"연도": True, "자치구": True, "사고건수": True,
                    "사상자수": True, "위도": False, "경도": False,
                    "사고다발지fid": False},
        zoom=zoom, center=center, height=605,
    )
    fig.update_layout(
        map_style="open-street-map",
        margin=dict(l=0, r=0, t=0, b=0),
        paper_bgcolor="white",
        coloraxis_colorbar=dict(title="사고건수", thickness=14),
        font=dict(family=FONT, color=INK),
    )
    if highlight_pair is not None:
        a, b = highlight_pair["left"], highlight_pair["right"]
        fig.add_trace(go.Scattermap(
            lat=[a["위도"], b["위도"]],
            lon=[a["경도"], b["경도"]],
            mode="markers+text",
            text=[f'{int(a["연도"])}년', f'{int(b["연도"])}년'],
            textposition="top center",
            marker=dict(size=23, color="#152F4B", opacity=0.92),
            hovertext=[f'{a["장소"]}<br>사고건수 {int(a["사고건수"])}건',
                       f'{b["장소"]}<br>사고건수 {int(b["사고건수"])}건'],
            hoverinfo="text", name="선택한 근접 선정 기록",
        ))
        fig.update_layout(showlegend=False)
    return fig


# ───────────────────── 5. 페이지 헤더와 핵심 지표 ─────────────────────
hero_data_url = load_hero_image()
if hero_data_url:
    # 짙은 청색 그라데이션으로 글자 가독성을 확보하고,
    # 사진을 오른쪽에 원본 비율로 배치하여 인물 머리가 잘리지 않게 합니다.
    hero_style = (
        "background-image: linear-gradient(90deg, "
        "#152F4B 0%, rgba(21,47,75,.99) 27%, "
        "rgba(21,47,75,.91) 44%, rgba(21,47,75,.54) 65%, "
        "rgba(21,47,75,.12) 88%, rgba(21,47,75,.03) 100%), "
        f"url('{hero_data_url}');"
    )
    st.markdown(
        f"""<div class="photo-hero" style="{hero_style}">
            <div class="photo-hero-content">
                <div class="photo-hero-kicker">서울시 교통안전 데이터 분석 · 개인 프로젝트</div>
                <div class="photo-hero-title">서울 어린이 보행 교통사고<br>시공간 분석 대시보드</div>
                <div class="photo-hero-desc">연도별 사고 추이와 자치구별 차이, 사고 다발지역의<br>
                공간 분포를 공개데이터로 분석합니다.</div>
                <div class="photo-hero-meta">
                    <span>2012–2025년</span>
                    <span>서울 25개 자치구</span>
                    <span>한국도로교통공단 공개데이터</span>
                </div>
            </div>
        </div>""",
        unsafe_allow_html=True,
    )
else:
    # 사진을 아직 GitHub에 올리지 않은 경우에도 앱이 정상 실행되도록 유지
    st.markdown(
        '<div class="page-eyebrow">공공데이터 기반 시공간 분석 · 개인 프로젝트</div>'
        '<div class="page-title">서울 어린이 보행 교통사고 분석</div>'
        '<div class="page-subtitle">연도별 추이와 자치구 간 차이, 사고 다발지역의 공간 분포를 살펴봅니다.</div>'
        '<div class="pill">공통 분석 기간 2012–2025년</div>'
        '<div class="pill">서울 25개 자치구</div>'
        '<div class="pill">한국도로교통공단 공개데이터</div>'
        '<div class="page-rule"></div>',
        unsafe_allow_html=True,
    )

c1, c2, c3, c4 = st.columns(4, gap="medium")
c1.metric(f"선택 기간 {metric_label}", f"{view[metric_label].sum():,}{unit}")

if len(trend) > 1 and trend[metric_label].iloc[0] > 0:
    first = float(trend[metric_label].iloc[0])
    last = float(trend[metric_label].iloc[-1])
    change = (last - first) / first * 100
    c2.metric("첫해 대비 마지막해", f"{change:+.1f}%",
              help=f"{years[0]}년 {first:,.0f}{unit} → {years[1]}년 {last:,.0f}{unit}")
else:
    c2.metric("첫해 대비 마지막해", "—",
              help="한 해만 선택하거나 첫해 값이 0이면 변화율을 산출하지 않습니다.")

c3.metric("사고 다발지역 선정 기록", f"{len(hotspot_view):,}개")
c4.metric("선택한 자치구", f"{len(selected_districts):,}개")
st.markdown(
    '<div class="kpi-caption">※ 사고 다발지역은 연도별 선정 기록의 합계입니다. '
    '중복되지 않는 장소의 수나 모든 사고 발생 지점을 뜻하지 않습니다.</div>',
    unsafe_allow_html=True,
)


# ───────────────────── 6. 분석 탭: 기존 7개 + 자치구 변화율 비교 ─────────────────────
tab_trend, tab_region, tab_map, tab_change, tab_insight = st.tabs([
    "01  연도별 변화",
    "02  지역 비교·분포",
    "03  사고 다발지역 지도",
    "04  과거 다발지역 변화",
    "05  분석 결과·원자료",
])

with tab_trend:
    section("01", "연도별 변화", "장기적인 사고 추세뿐 아니라 해마다 증가했는지, 감소했는지도 확인합니다.")

    chart_title(f"연도별 {metric_label} · 영역그래프")
    st.plotly_chart(create_area_chart(), use_container_width=True,
                    config={"displayModeBar": False})

    left, right = st.columns(2, gap="medium")
    with left:
        chart_title("연도별 사고 다발지역 선정 기록")
        st.plotly_chart(create_hotspot_trend_chart(), use_container_width=True,
                        config={"displayModeBar": False})
    with right:
        chart_title(f"전년 대비 {metric_label} 증감")
        if len(trend) > 1:
            st.plotly_chart(create_yoy_chart(), use_container_width=True,
                            config={"displayModeBar": False})
        else:
            st.info("한 해만 선택하면 전년 대비 변화량을 계산할 수 없습니다. 분석 기간을 넓혀 보세요.")

    if len(trend) > 1 and trend[metric_label].iloc[0] > 0:
        note(f"<b>기간 변화:</b> {years[0]}년 {trend[metric_label].iloc[0]:,.0f}{unit} → "
             f"{years[1]}년 {trend[metric_label].iloc[-1]:,.0f}{unit} "
             f"({change:+.1f}%). 연도별 변동과 장기 추세를 함께 비교할 수 있습니다.")
    else:
        note("전년 대비 그래프의 첫 막대는 선택한 기간에서 두 번째 연도부터 표시됩니다.")

with tab_region:
    section("02", "자치구별 차이와 분포", "지역별 총량, 연도별 집중도, 자치구 간 분포를 서로 다른 그래프로 확인합니다.")

    chart_title(f"자치구별 {metric_label} 합계 · 상위 12개")
    st.plotly_chart(create_ranking_chart(), use_container_width=True,
                    config={"displayModeBar": False})
    st.caption("상위 12개만 그래프에 표시하며, 모든 자치구의 값은 '분석 결과·원자료' 탭에서 확인할 수 있습니다.")

    st.divider()
    chart_title(f"자치구별 {metric_label} 변화율 · 첫해와 마지막해 비교")
    if years[0] == years[1]:
        st.info("변화율 비교는 두 개 이상의 연도가 필요합니다. 사이드바에서 기간을 넓혀 보세요.")
    else:
        change_fig, valid_count = create_region_change_chart()
        if change_fig is None:
            st.info("시작 연도에 값이 0인 지역만 있어 변화율을 계산할 수 없습니다.")
        else:
            st.plotly_chart(change_fig, use_container_width=True,
                            config={"displayModeBar": False})
            note(f"<b>비교 기준:</b> {years[0]}년과 {years[1]}년의 동일 자치구 집계값을 비교합니다. "
                 f"변화율을 계산할 수 있는 자치구는 {valid_count}곳입니다. "
                 "<b>음수는 감소, 양수는 증가</b>를 뜻하며, "
                 "시작 연도 값이 0인 자치구는 계산에서 제외합니다.")

    st.divider()
    chart_title("자치구 × 연도 히트맵")
    show_numbers = st.checkbox("히트맵에 실제 수치 표시", value=False)
    st.plotly_chart(create_heatmap(show_numbers), use_container_width=True,
                    config={"displayModeBar": False})
    st.caption("각 칸은 해당 자치구의 해당 연도에 집계된 선택 지표입니다. 진한 색일수록 값이 큽니다.")

    st.divider()
    chart_title(f"연도별 자치구 {metric_label} 분포 · 박스플롯")
    med_left, med_right, med_delta = st.columns(3, gap="medium")
    median_start = float(median_by_year.loc[years[0]])
    median_end = float(median_by_year.loc[years[1]])
    med_left.metric(f"{years[0]}년 중앙값", f"{median_start:g}{unit}")
    med_right.metric(f"{years[1]}년 중앙값", f"{median_end:g}{unit}")
    med_delta.metric("중앙값 변화", f"{median_end - median_start:+g}{unit}" if years[0] != years[1] else "—")
    st.plotly_chart(create_boxplot(), use_container_width=True,
                    config={"displayModeBar": False})
    if len(selected_districts) < 5:
        st.info("현재 선택한 자치구 수가 적어 상자 분포의 해석이 제한적입니다. '서울 전체'를 선택하면 25개 자치구의 분포를 비교할 수 있습니다.")
    note("<b>박스플롯 읽는 법:</b> 각 점은 한 자치구의 연도별 집계값이며, "
         "상자는 자치구 간 중앙값과 중간 50% 범위를 나타냅니다.")

with tab_map:
    section("03", "사고 다발지역 위치와 근접 재선정", "공식 선정 기록의 대표 좌표와 서로 다른 연도의 근접 재선정 후보를 지도에서 확인합니다.")

    st.markdown("#### 공식 선정 기록 및 근접 재선정 후보")
    if hotspot_view.empty:
        st.info("선택한 조건에는 사고 다발지역 선정 기록이 없습니다. 연도·지역 조건을 바꿔 보세요.")
    else:
        chosen_pair = None
        if nearby_pairs:
            st.markdown("**다른 연도에도 가까운 위치에서 선정된 사례 탐색**")
            candidates = ["전체 지도 보기"] + [
                f'{p["자치구"]} · {p["첫해"]}년 ↔ {p["나중해"]}년 · '
                f'대표 좌표 {p["거리(m)"]:.0f}m 차이 · {p["나중 기록"]}'
                for p in nearby_pairs
            ]
            selected_case = st.selectbox("근접 선정 기록 선택", candidates, index=0)
            if selected_case != candidates[0]:
                chosen_pair = nearby_pairs[candidates.index(selected_case) - 1]
            st.caption(f"현재 조건에서 서로 다른 연도·같은 자치구·대표 좌표가 100m 이내인 기록 쌍: "
                       f"{len(nearby_pairs)}쌍. 이는 분석용 근접 후보이며 공식적인 동일 장소 판정이 아닙니다.")
        else:
            st.info("현재 선택한 기간·지역에서는 대표 좌표 100m 이내의 다른 연도 선정 기록 쌍이 없습니다.")

        st.plotly_chart(
            create_hotspot_map(chosen_pair), use_container_width=True,
            config={"displayModeBar": True, "scrollZoom": True},
        )
        st.caption("지도 안에서 마우스 휠로 확대·축소할 수 있습니다. 터치패드 두 손가락 벌리기는 브라우저 전체 확대가 될 수 있습니다.")
        if chosen_pair is not None:
            st.markdown("**선택한 근접 선정 기록 2건 비교**")
            st.dataframe(pd.DataFrame([
                {"연도": p["연도"], "자치구": p["자치구"], "장소": p["장소"],
                 "사고건수": p["사고건수"], "사상자수": p["사상자수"]}
                for p in (chosen_pair["left"], chosen_pair["right"])
            ]), hide_index=True, use_container_width=True)
            note(f'<b>대표 좌표 간 거리:</b> 약 {chosen_pair["거리(m)"]:.0f}m · '
                 "선정 연도가 다른 두 위치를 근접 기준으로 비교한 결과입니다.")

        chart_title("선택한 조건의 사고 다발지역 기록 · 사고건수 상위 10개")
        shown = ["연도", "자치구", "장소", "사고건수", "사상자수"]
        st.dataframe(
            hotspot_view.sort_values(["사고건수", "사상자수"], ascending=[False, False])[shown].head(10),
            hide_index=True, use_container_width=True,
        )
    st.caption("지도 표시 기준: 각 마커는 공식 사고 다발지역 선정 기록의 대표 좌표이며, "
               "크기와 색상은 해당 기록의 사고건수를 나타냅니다.")

with tab_change:
    section("04", "과거 사고 다발지역의 변화", "과거에는 사고 다발지역으로 선정됐지만 최근에는 다시 선정되지 않은 후보지를 찾아봅니다.")
    st.markdown(
        '<div class="feature-intro"><strong>분석 주제 · 과거 선정지역의 최근 현황</strong> — '
        '과거 사고 다발지역 선정 자료와 최근의 선정 자료를 비교해 '
        '지역별 변화가 관찰되는 위치를 지도에서 탐색합니다. '
        '장소별 선정 이력과 자치구 사고 추이를 함께 확인할 수 있습니다.</div>',
        unsafe_allow_html=True,
    )

    st.markdown("#### 과거 선정 후 최근 미선정 후보 탐색")
    st.markdown(
        "과거 공식 다발지역 선정 기록에서 시작해, 최근 몇 년 동안 같은 자치구의 "
        "**대표 좌표 100m 이내에서 재선정 기록이 확인되지 않는 위치**를 분류합니다. "
        "과거 반복 선정 이력이 있는 지역을 먼저 살펴보고, 전체 후보도 선택해 볼 수 있습니다."
    )
    span = years[1] - years[0] + 1
    if span < 2:
        st.info("과거와 최근을 비교하려면 사이드바에서 최소 2개 연도를 선택해 주세요.")
    else:
        n_recent = st.slider(
            "최근 몇 년간 선정되지 않은 장소를 찾을까요?",
            min_value=1, max_value=min(5, span - 1),
            value=min(3, span - 1),
            help="선택한 분석 기간의 마지막 연도부터 계산합니다. 최근 기간에 다시 선정된 기록이 없어야 후보로 분류합니다.",
            key="no_recent_selection_years",
        )
        recent_start = years[1] - n_recent + 1
        st.caption(
            f"과거: {years[0]}–{recent_start - 1}년 · "
            f"최근 미선정 확인 기간: {recent_start}–{years[1]}년 · "
            "서로 가까운 대표 좌표의 매칭 거리: 100m"
        )
        location_groups = group_nearby_hotspot_records(hotspot_view, threshold_m=100)
        no_recent_groups, recent_groups = recent_unselected_candidates(
            location_groups, recent_start, threshold_m=100
        )
        n_repeat = sum(g["선정연도수"] >= 2 for g in no_recent_groups)
        k1, k2, k3 = st.columns(3, gap="medium")
        k1.metric(f"최근 {n_recent}년 미선정 후보", f"{len(no_recent_groups):,}곳")
        k2.metric("최근에도 선정 이력 있는 위치 묶음", f"{len(recent_groups):,}곳")
        k3.metric("미선정 후보 중 과거 2개 연도 이상 선정", f"{n_repeat:,}곳")
        st.caption("집계 단위: 공식 선정 기록의 대표 좌표를 100m 이내 기준으로 묶은 분석용 위치 후보")

        repeat_only = st.checkbox(
            "과거 2개 연도 이상 선정된 후보만 우선 보기",
            value=True, key="unselected_repeat_only",
            help="1개 연도에만 선정된 곳도 보려면 체크를 해제하세요. 반복 선정된 후보를 먼저 살펴보도록 기본값을 설정했습니다.",
        )
        displayed_candidates = (
            [g for g in no_recent_groups if g["선정연도수"] >= 2]
            if repeat_only else no_recent_groups
        )
        st.caption(
            f"현재 지도와 목록에 표시되는 후보: {len(displayed_candidates):,}곳 / "
            f"전체 후보 {len(no_recent_groups):,}곳"
        )
        if not displayed_candidates:
            st.info("표시 조건에 맞는 후보가 없습니다. 반복 선정 필터를 해제하거나 조회 기간을 넓혀 보세요.")

        selected_group = None
        if displayed_candidates:
            choices = ["전체 후보 지도 보기"] + [
                f'{g["자치구"]} · 마지막 {g["마지막선정"]}년 · '
                f'{g["대표장소"]} [후보 {g["번호"]}]'
                for g in displayed_candidates
            ]
            site_choice = st.selectbox("자세히 살펴볼 미선정 후보 선택", choices,
                                       key="no_recent_site_choice")
            if site_choice != choices[0]:
                selected_group = displayed_candidates[choices.index(site_choice) - 1]

        fig_no_recent = create_unselected_map(
            displayed_candidates, recent_groups, highlighted=selected_group
        )
        if fig_no_recent is not None:
            st.plotly_chart(
                fig_no_recent, use_container_width=True,
                config={"displayModeBar": True, "scrollZoom": True},
            )
        st.caption("노란색: 과거 선정 후 최근 미선정 후보 · 붉은색: 최근 선정 기록이 있는 위치 묶음 · "
                   "남색: 선택한 후보 · 지도 배경: © OpenStreetMap contributors")
        st.caption("해석 기준: 최근 미선정은 공식 선정 목록에서 근접 기록이 확인되지 않았다는 의미이며, "
                   "개별 사고가 0건인지 여부는 이 자료로 확인하지 않습니다.")

        if selected_group is not None:
            st.divider()
            st.markdown("#### 선택한 장소의 연도별 선정 이력")
            st.markdown(f'**{html.escape(selected_group["대표장소"])}** · '
                        f'최초 {selected_group["최초선정"]}년 · '
                        f'마지막 {selected_group["마지막선정"]}년 · '
                        f'과거 선정 {selected_group["선정연도수"]}개 연도')
            st.plotly_chart(
                create_hotspot_selection_timeline(
                    selected_group, years[0], years[1], recent_start
                ),
                use_container_width=True, config={"displayModeBar": False},
            )
            st.caption("노란색: 다발지역 선정 연도 · 회색: 선정 기록이 없는 연도 · 점선: 최근 비교 기간 시작")
            history = pd.DataFrame([
                {"선정연도": r["연도"], "자치구": r["자치구"],
                 "선정된 장소명": r["장소"],
                 "해당 선정 기록의 사고건수": r["사고건수"],
                 "대표 위도": r["위도"], "대표 경도": r["경도"]}
                for r in selected_group["기록"]
            ]).sort_values("선정연도")
            st.dataframe(history, hide_index=True, use_container_width=True)
            st.caption("표에 표시된 사고건수는 각 선정 연도의 공식 기록에 포함된 값입니다.")

            regional_data = districts.loc[
                districts["연도"].between(years[0], years[1])
                & districts["자치구"].eq(selected_group["자치구"])
            ].sort_values("연도")
            if not regional_data.empty:
                st.markdown("**참고: 해당 자치구 전체의 어린이 보행사고 추이**")
                regional_fig = px.line(
                    regional_data, x="연도", y="사고건수", markers=True,
                    color_discrete_sequence=[NAVY],
                )
                style_figure(regional_fig, 270)
                regional_fig.update_xaxes(title="연도", dtick=1)
                regional_fig.update_yaxes(title="자치구 전체 사고건수 (건)", rangemode="tozero")
                st.plotly_chart(regional_fig, use_container_width=True,
                                config={"displayModeBar": False})
                st.caption("참고 지표: 선택 장소가 속한 자치구 전체의 연간 사고건수")

        if displayed_candidates:
            st.divider()
            st.markdown("#### 현재 표시 조건의 미선정 후보 목록 및 다운로드")
            candidate_df = unselected_candidate_table(
                displayed_candidates, recent_start, years[1]
            )
            st.dataframe(candidate_df, hide_index=True, use_container_width=True)
            st.download_button(
                "과거 선정 후 최근 미선정 후보 CSV 다운로드",
                data=candidate_df.to_csv(index=False).encode("utf-8-sig"),
                file_name=f"unselected_hotspot_candidates_{recent_start}_{years[1]}.csv",
                mime="text/csv", key="download_unselected_candidates",
            )
            st.caption("과거 여러 연도에 선정된 후보를 우선 정렬했습니다. 목록을 CSV로 저장해 현장 조사 계획에 활용할 수 있습니다.")

        st.divider()
        st.markdown("#### 지역 변화의 원인을 살펴보는 다음 단계")
        st.markdown(
            "이 목록을 토대로 **어린이보호구역 개선 시점, 횡단보도·신호등 설치 현황, "
            "차량 속도 관리 및 통학 동선 변화**를 추가로 조사할 수 있습니다. "
            "시설 설치 전후의 사고 자료와 보행량을 확보하고, 비슷한 조건의 지역과 "
            "함께 비교하면 변화에 영향을 준 요인에 대한 가설을 검토할 수 있습니다."
        )
        st.markdown(
            "참고 자료: [한국도로교통공단 보행어린이 사고 다발지역]"
            "(https://opendata.koroad.or.kr/api/selectChildDataSet.do)"
            " · [서울시 교통시설 통계](https://news.seoul.go.kr/traffic/archives/317)"
        )
        st.caption("분석 방법: 공식 다발지역 선정과 별도로, 대표 좌표 간 100m 이내를 "
                   "같은 위치의 후보로 연결했습니다. 상세한 해석 범위는 05번 탭에서 확인할 수 있습니다.")

with tab_insight:
    section("05", "주요 발견과 원자료", "선택 조건의 요약 결과를 확인하고, 분석에 활용한 자료를 내려받을 수 있습니다.")

    latest = trend.iloc[-1]
    earliest = trend.iloc[0]
    top_region = ranking.iloc[0]
    top_name = html.escape(str(top_region["자치구"]))
    summary_change = "한 해만 선택" if len(trend) < 2 else (
        f"{change:+.1f}%" if earliest[metric_label] > 0 else "계산 불가"
    )

    one, two, three = st.columns(3, gap="medium")
    with one:
        st.markdown(
            '<div class="insight-card"><h4>01 · 기간별 변화</h4>'
            f'{int(earliest["연도"])}년 {earliest[metric_label]:,.0f}{unit} → '
            f'{int(latest["연도"])}년 {latest[metric_label]:,.0f}{unit}<br>'
            f'<b>첫해 대비 {summary_change}</b><br>'
            '선택한 기간의 연도별 변화를 비교했습니다.</div>',
            unsafe_allow_html=True,
        )
    with two:
        st.markdown(
            '<div class="insight-card"><h4>02 · 자치구별 비교</h4>'
            f'선택 조건에서 합계가 가장 큰 자치구는 <b>{top_name}</b>입니다.<br>'
            f'{metric_label} <b>{top_region[metric_label]:,.0f}{unit}</b><br>'
            '자치구별 누적 규모를 비교한 결과입니다.</div>',
            unsafe_allow_html=True,
        )
    with three:
        st.markdown(
            '<div class="insight-card"><h4>03 · 사고 다발지역</h4>'
            f'현재 조건의 선정 기록은 <b>{len(hotspot_view):,}개</b>입니다.<br>'
            '연도별 선정 현황과 위치 분포를 살펴봤습니다.</div>',
            unsafe_allow_html=True,
        )

    st.markdown("#### 분석 결과와 해석의 범위")
    st.markdown(
        "**서울 전체의 장기 감소 흐름과 자치구별 차이, 다발지역 선정 위치의 변화**를 "
        "한 화면에서 비교할 수 있습니다. 결과를 활용할 때 고려할 자료의 범위와 "
        "다음 단계의 보완 방향은 아래와 같습니다."
    )
    limit_1, limit_2, limit_3 = st.columns(3, gap="medium")
    with limit_1:
        st.markdown(
            '<div class="limit-card"><h4>01 · 사고 규모와 실제 위험도</h4>'
            '<p>자치구별 사고건수는 어린이 인구, 보행량, 통학환경 등의 차이를 함께 반영합니다. '
            '따라서 건수만으로 지역별 상대 위험도를 비교하기에는 제약이 있습니다.</p>'
            '<div class="limit-step"><b>보완:</b> 어린이 인구 1만 명당 사고건수와 '
            '실제 보행량을 함께 비교</div></div>',
            unsafe_allow_html=True,
        )
    with limit_2:
        st.markdown(
            '<div class="limit-card"><h4>02 · 장소 정보의 공간적 범위</h4>'
            '<p>다발지역 지도는 개별 사고 위치가 아닌 공식 선정 기록의 대표 좌표를 사용합니다. '
            '100m 위치 매칭도 탐색을 위한 규칙이므로 실제 동일 구역 여부는 추가 확인이 필요합니다.</p>'
            '<div class="limit-step"><b>보완:</b> 정확한 도로 구간·시설 위치와 현장 자료 결합</div></div>',
            unsafe_allow_html=True,
        )
    with limit_3:
        st.markdown(
            '<div class="limit-card"><h4>03 · 변화 원인과 정책 효과</h4>'
            '<p>과거 선정 후 최근 미선정은 공식 목록의 변화이며 사고 0건을 뜻하지 않습니다. '
            '인구·교통량·시설 개선 시점이 결합되지 않아 감소 원인의 인과적 효과를 검증할 수 없습니다.</p>'
            '<div class="limit-step"><b>보완:</b> 시설 개선 전후와 유사 지역의 동기간 변화 비교</div></div>',
            unsafe_allow_html=True,
        )
    st.markdown(
        '<div class="research-roadmap"><b>활용 방향</b> · '
        '교통안전 담당자와 학교 관계자가 사고 추세를 확인하고, '
        '추가적인 현장 점검과 시설 개선 효과 검토가 필요한 지역을 탐색하는 '
        '기초자료로 활용할 수 있습니다.</div>',
        unsafe_allow_html=True,
    )

    st.divider()
    st.markdown("#### 추가 발견: 변화율·중앙값·근접 재선정 후보")
    if years[0] < years[1]:
        change_fig_for_summary, regions_with_rate = create_region_change_chart()
        if regions_with_rate:
            st.markdown(f"- **자치구 변화율:** {years[0]}년과 {years[1]}년을 비교할 수 있는 "
                        f"자치구는 **{regions_with_rate}곳**입니다. "
                        "감소율 순위는 '지역 비교·분포' 탭에서 확인할 수 있습니다.")
    median_start = float(median_by_year.loc[years[0]])
    median_end = float(median_by_year.loc[years[1]])
    if years[0] < years[1]:
        st.markdown(f"- **자치구 중앙값:** {years[0]}년 **{median_start:g}{unit}** → "
                    f"{years[1]}년 **{median_end:g}{unit}**. "
                    "선택된 자치구의 연도별 집계값 분포를 비교한 결과입니다.")
    st.markdown(f"- **근접 재선정 후보:** 현재 필터에서 대표 좌표 간 100m 이내의 "
                f"서로 다른 연도 선정 기록 **{len(nearby_pairs)}쌍**을 찾았습니다. "
                "실제 동일한 사고 구역인지는 별도 확인이 필요합니다.")

    st.markdown("- **과거 다발지역 변화:** 04번 탭에서 선정 이력과 최근 미선정 후보를 "
                "지도 및 연도별 타임라인으로 탐색할 수 있습니다.")

    st.divider()
    st.markdown("#### 데이터 검산 및 다운로드")
    with st.expander("연도별 선택 지표 집계표", expanded=False):
        st.dataframe(trend, hide_index=True, use_container_width=True)
    with st.expander("자치구별 전체 집계표", expanded=False):
        st.dataframe(view.sort_values(["연도", "자치구"]),
                     hide_index=True, use_container_width=True)
        st.download_button(
            "선택 조건의 자치구 사고 통계 CSV 다운로드",
            data=view.to_csv(index=False).encode("utf-8-sig"),
            file_name="selected_district_accidents.csv", mime="text/csv",
        )
    with st.expander("사고 다발지역 원자료", expanded=False):
        st.dataframe(hotspot_view.sort_values(["연도", "자치구"]),
                     hide_index=True, use_container_width=True)
        st.download_button(
            "선택 조건의 사고 다발지역 CSV 다운로드",
            data=hotspot_view.to_csv(index=False).encode("utf-8-sig"),
            file_name="selected_hotspots.csv", mime="text/csv",
        )
    with st.expander("서울시 연도별 합계와 자치구 합계 검산", expanded=False):
        aggregated_city = (districts.groupby("연도", as_index=False)[list(METRICS)]
                           .sum().sort_values("연도"))
        city_compare = city.merge(aggregated_city, on="연도", suffixes=("_서울", "_자치구합"))
        city_compare["사고건수차이"] = city_compare["사고건수_서울"] - city_compare["사고건수_자치구합"]
        st.dataframe(city_compare, hide_index=True, use_container_width=True)
        if city_compare["사고건수차이"].eq(0).all():
            st.success("전체 기간의 연도별 사고건수에서 서울시 합계와 자치구 합계가 일치합니다.")
        else:
            st.warning("일부 연도의 서울시 합계와 자치구 합계가 다릅니다. 원자료를 확인해 주세요.")

    with st.expander("자료 해석 및 분석 방법 상세", expanded=False):
        st.markdown(
            "**집계 단위:** 연도별 자치구 통계는 자치구·연도별 집계값이고, "
            "다발지역 213개는 연도별 공식 선정 기록의 합계입니다. "
            "같은 지역이 여러 번 포함될 수 있습니다.\n\n"
            "**공간 매칭:** 대표 좌표 100m 이내를 분석용으로 연결했습니다. "
            "공식 선정 기준과는 구별되며 정확한 사고 지점이나 경계를 뜻하지 않습니다.\n\n"
            "**시점 비교:** 최근 미선정은 최근 연도의 공식 선정 기록에서 "
            "근접 좌표를 찾지 못했다는 의미입니다. 선정 기준에 미달한 사고 가능성은 남아 있습니다.\n\n"
            "**인과 분석:** 정책 시행 시점, 어린이 인구, 보행량, 도로환경을 통제한 "
            "비교가 아니므로 인과관계를 검증한 결과는 아닙니다."
        )

    st.markdown("#### 데이터 출처 및 디자인 참고")
    st.markdown(
        "[한국도로교통공단 지자체별 대상사고 통계](https://opendata.koroad.or.kr/api/selectSttDataSet.do)"
        " · [한국도로교통공단 보행어린이 사고 다발지역](https://opendata.koroad.or.kr/api/selectChildDataSet.do)"
    )
    st.markdown("[대한민국 정부 디자인 시스템(KRDS)](https://www.krds.go.kr/)의 글꼴·색상·레이아웃 원칙을 참고했습니다. "
                "본 대시보드는 수업용 개인 프로젝트이며 공공기관 공식 서비스가 아닙니다.")
    st.markdown(
        '<div class="foot-source">전체 통계는 어린이보행사고만 추출했습니다. '
        '지역별 분석 및 다발지역 자료의 공통 기간은 2012–2025년입니다. '
        '박스플롯의 관측 단위는 개별 사고가 아니라 자치구별 연도 집계값입니다.</div>',
        unsafe_allow_html=True,
    )
