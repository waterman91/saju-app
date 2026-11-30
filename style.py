"""
style.py - 사주 앱 디자인 (한지 + 모던 카드 스타일)
- 배경: 따뜻한 한지색 + 은은한 '四柱' 워터마크
- 포인트 색: 내 일간의 오행(목·화·토·금·수)에 따라 자동으로 바뀜
색을 바꾸고 싶으면 아래 '팔레트'만 고치면 됩니다.
"""
import streamlit as st

# ------------------------------------------------------------
# 팔레트 (여기만 고치면 색이 바뀝니다)
# 순서: 목(0) 화(1) 토(2) 금(3) 수(4)  /  포인트색, 배경 살짝 물든 색
# ------------------------------------------------------------
팔레트 = [
    ("#2f7d5b", "#eaf3ea"),   # 목 - 숲 초록
    ("#c8443a", "#fbebe4"),   # 화 - 단청 붉은색
    ("#b0802a", "#f6eed8"),   # 토 - 황토
    ("#6d7683", "#eef0f2"),   # 금 - 은빛 회색
    ("#2b5b8c", "#e6eef7"),   # 수 - 깊은 남색
]
기본 = ("#9a7632", "#f7f0df")   # 결과가 나오기 전 (금박 느낌)
오행_글자색 = ["#2f8f5b", "#d6453d", "#b8862f", "#7c8591", "#2d5f9a"]
잉크 = "#2b2622"
보조 = "#6b6258"


def apply_style(오행=None):
    accent, tint = 팔레트[오행] if 오행 is not None else 기본
    css = f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+KR:wght@500;700&family=Noto+Sans+KR:wght@400;500;700&display=swap');

html, body, .stApp {{ font-family: 'Noto Sans KR', sans-serif; }}
.stApp {{
  background:
    radial-gradient(1200px 600px at 10% -10%, {tint} 0%, transparent 60%),
    radial-gradient(900px 500px at 110% 10%, rgba(255,255,255,.7) 0%, transparent 60%),
    linear-gradient(160deg, #fbf7ee 0%, {tint} 100%);
  background-attachment: fixed;
}}
.stApp::before {{
  content: "四柱"; position: fixed; right: -2vw; bottom: -7vw;
  font-family: 'Noto Serif KR', serif; font-size: 30vw; line-height: 1;
  color: {accent}; opacity: .05; pointer-events: none; z-index: 0;
}}
.block-container {{ position: relative; z-index: 1; max-width: 860px; padding-top: 2.2rem; }}
[data-testid="stHeader"] {{ background: transparent; }}
[data-testid="stToolbar"], [data-testid="stDecoration"], footer {{ display: none !important; }}

/* 글자색 */
.stApp, .stApp p, .stApp li, .stApp label, .stApp span, .stApp div,
[data-testid="stMarkdownContainer"] {{ color: {잉크}; }}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {{ color: {보조} !important; }}
h1, h2, h3, h4 {{ font-family: 'Noto Serif KR', serif !important; color: {잉크} !important; letter-spacing: -0.01em; }}
h2, h3 {{ border-left: 4px solid {accent}; padding-left: .6rem; }}

/* 히어로 */
.hero {{ text-align: center; padding: 1.2rem 0 1.6rem; }}
.hero .hanja {{ font-family: 'Noto Serif KR', serif; letter-spacing: .5em; color: {accent}; font-size: .95rem; }}
.hero h1 {{ font-size: 2.4rem; margin: .2rem 0 .3rem; border: 0 !important; padding: 0 !important; }}
.hero p {{ color: {보조} !important; margin: 0; }}
.hero .line {{ width: 56px; height: 3px; background: {accent}; border-radius: 3px; margin: .9rem auto 0; }}

/* 카드 */
[data-testid="stForm"], [data-testid="stExpander"], [data-testid="stMetric"] {{
  background: rgba(255,255,255,.74); border: 1px solid rgba(60,40,10,.08) !important;
  border-radius: 18px; box-shadow: 0 8px 28px rgba(60,40,10,.07); backdrop-filter: blur(6px);
}}
[data-testid="stForm"] {{ padding: 1.4rem; }}
[data-testid="stMetric"] {{ padding: .7rem .9rem; }}
[data-testid="stExpander"] summary {{ font-weight: 500; }}

/* 입력창 (어두운 모드에서도 읽히게) */
[data-baseweb="input"], [data-baseweb="base-input"], [data-baseweb="select"] > div {{
  background: #fff !important; border-radius: 12px !important;
}}
input, textarea {{ color: {잉크} !important; -webkit-text-fill-color: {잉크} !important; }}

/* 버튼 */
[data-testid="stFormSubmitButton"] > button, .stButton > button {{
  background: {accent}; border: 0; border-radius: 14px; padding: .75rem 1rem;
  font-weight: 700; box-shadow: 0 6px 18px rgba(0,0,0,.15); transition: transform .12s, filter .12s;
}}
[data-testid="stFormSubmitButton"] > button:hover, .stButton > button:hover {{ filter: brightness(1.08); transform: translateY(-1px); }}
[data-testid="stFormSubmitButton"] p, .stButton p {{ color: #fff !important; }}

/* 탭: 알약 모양 */
[data-baseweb="tab-list"] {{ gap: 6px; flex-wrap: wrap; }}
[data-baseweb="tab-highlight"], [data-baseweb="tab-border"] {{ display: none !important; }}
button[data-baseweb="tab"] {{
  background: rgba(255,255,255,.65); border: 1px solid rgba(60,40,10,.08);
  border-radius: 999px; padding: .35rem .9rem; height: auto;
}}
button[data-baseweb="tab"][aria-selected="true"] {{ background: {accent} !important; border-color: {accent}; }}
button[data-baseweb="tab"][aria-selected="true"] p {{ color: #fff !important; font-weight: 700; }}

/* 표 */
[data-testid="stTable"] table {{ border-radius: 14px; overflow: hidden; background: rgba(255,255,255,.8); }}
[data-testid="stTable"] th {{ background: {tint} !important; color: {잉크} !important; }}

/* 진행 막대 */
[data-testid="stProgress"] [role="progressbar"] > div > div {{ background: {accent} !important; }}

/* 사주 기둥 카드 */
.pillars {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: .4rem 0 1rem; }}
.pillar {{
  background: rgba(255,255,255,.85); border: 1px solid rgba(60,40,10,.08); border-radius: 18px;
  padding: .9rem .4rem; text-align: center; box-shadow: 0 8px 24px rgba(60,40,10,.07);
}}
.pillar.me {{ border: 2px solid {accent}; box-shadow: 0 10px 28px rgba(0,0,0,.12); }}
.pillar .title {{ font-weight: 700; color: {보조} !important; font-size: .85rem; letter-spacing: .1em; }}
.pillar .god {{ font-size: .78rem; color: {보조} !important; min-height: 1.1rem; }}
.pillar .glyph {{ font-family: 'Noto Serif KR', serif; font-weight: 700; font-size: 2.3rem; line-height: 1.25; }}
.pillar .glyph small {{ font-size: .85rem; opacity: .55; margin-left: 2px; font-weight: 500; }}
.pillar .sep {{ height: 1px; background: rgba(60,40,10,.1); margin: .3rem 1.4rem; }}
.pillar .empty {{ color: #bbb !important; font-size: 2rem; }}

@media (max-width: 640px) {{
  .pillars {{ gap: 6px; }}
  .pillar .glyph {{ font-size: 1.6rem; }}
  .hero h1 {{ font-size: 1.8rem; }}
}}
</style>
"""
    st.markdown(css, unsafe_allow_html=True)


def hero():
    st.markdown(
        '<div class="hero"><div class="hanja">四柱八字</div>'
        '<h1>사주 계산기</h1>'
        '<p>생년월일시로 사주팔자와 올해·내년 흐름을 알려 줘요</p>'
        '<div class="line"></div></div>',
        unsafe_allow_html=True,
    )


def 기둥_카드들(칸들):
    """칸들: [(이름, 위라벨, (글자, 한자, 오행), 아래(글자, 한자, 오행), 아래라벨, 내기둥여부) 또는 None 항목]"""
    html = ['<div class="pillars">']
    for 이름, 위, 천, 지_, 아래, 나 in 칸들:
        cls = "pillar me" if 나 else "pillar"
        if 천 is None:
            html.append(f'<div class="{cls}"><div class="title">{이름}주</div><div class="god">&nbsp;</div>'
                        '<div class="glyph empty">--</div><div class="sep"></div>'
                        '<div class="glyph empty">--</div><div class="god">&nbsp;</div></div>')
            continue
        html.append(
            f'<div class="{cls}"><div class="title">{이름}주</div><div class="god">{위}</div>'
            f'<div class="glyph" style="color:{오행_글자색[천[2]]} !important">{천[0]}<small>{천[1]}</small></div>'
            f'<div class="sep"></div>'
            f'<div class="glyph" style="color:{오행_글자색[지_[2]]} !important">{지_[0]}<small>{지_[1]}</small></div>'
            f'<div class="god">{아래}</div></div>'
        )
    html.append("</div>")
    st.markdown("".join(html), unsafe_allow_html=True)
    st.caption("글자 색은 오행이에요: 🟢목 🔴화 🟤토 ⚪금 🔵수")
