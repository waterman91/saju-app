#!/usr/bin/env python3
"""
사주 계산 프로그램 (터미널 버전)
- 외부 라이브러리 없이 동작 (음력 입력은 선택적으로 korean-lunar-calendar 사용)
- 절기(입춘, 경칩 등)는 태양 황경을 직접 계산해서 판단합니다.
- 참고/오락용 프로그램입니다.
"""
import math
from datetime import datetime, date, timedelta

# ------------------------------------------------------------
# 0. 기본 데이터
# ------------------------------------------------------------
천간 = "갑을병정무기경신임계"
지지 = "자축인묘진사오미신유술해"
한자_천간 = "甲乙丙丁戊己庚辛壬癸"
한자_지지 = "子丑寅卯辰巳午未申酉戌亥"

오행_이름 = ["목", "화", "토", "금", "수"]
천간_오행 = [0, 0, 1, 1, 2, 2, 3, 3, 4, 4]               # 갑을=목, 병정=화 ...
지지_오행 = [4, 2, 0, 0, 2, 1, 1, 2, 3, 3, 2, 4]         # 자=수, 축=토, 인=목 ...
지지_본기 = [9, 5, 0, 1, 4, 2, 3, 5, 6, 7, 4, 8]         # 지지가 품은 대표 천간 번호

일간_설명 = {
    "갑": "큰 나무처럼 곧고 추진력이 있으며 리더십이 있는 성향",
    "을": "풀꽃·덩굴처럼 유연하고 적응력이 좋으며 섬세한 성향",
    "병": "태양처럼 밝고 열정적이며 표현력이 큰 성향",
    "정": "촛불처럼 따뜻하고 섬세하며 집중력이 좋은 성향",
    "무": "큰 산처럼 믿음직하고 묵직하며 포용력이 있는 성향",
    "기": "논밭의 흙처럼 온화하고 실속 있으며 배려심이 깊은 성향",
    "경": "바위·강철처럼 결단력 있고 의리가 강한 성향",
    "신": "보석처럼 예리하고 깔끔하며 완성도를 따지는 성향",
    "임": "큰 강·바다처럼 지혜롭고 스케일이 크며 자유로운 성향",
    "계": "비·이슬처럼 차분하고 사려 깊으며 직관이 좋은 성향",
}

오행_설명 = {
    "목": "성장, 시작, 인정(仁)",
    "화": "열정, 표현, 예(禮)",
    "토": "안정, 중재, 신뢰(信)",
    "금": "결단, 원칙, 의(義)",
    "수": "지혜, 유연함, 지(智)",
}


# ------------------------------------------------------------
# 1. 천문 계산: 태양 황경으로 절기 판단
# ------------------------------------------------------------
def to_jd(dt_utc):
    """UTC datetime -> 율리우스일"""
    return (dt_utc - datetime(2000, 1, 1, 12)).total_seconds() / 86400 + 2451545.0


def sun_longitude(jd):
    """태양의 겉보기 황경(도). 오차 약 0.01도(=약 15분) 수준."""
    T = (jd - 2451545.0) / 36525
    L0 = 280.46646 + 36000.76983 * T + 0.0003032 * T * T
    M = math.radians(357.52911 + 35999.05029 * T - 0.0001537 * T * T)
    C = ((1.914602 - 0.004817 * T - 0.000014 * T * T) * math.sin(M)
         + (0.019993 - 0.000101 * T) * math.sin(2 * M)
         + 0.000289 * math.sin(3 * M))
    omega = math.radians(125.04 - 1934.136 * T)
    return (L0 + C - 0.00569 - 0.00478 * math.sin(omega)) % 360


def month_k(lon):
    """황경 -> 월 번호(0=인월, 1=묘월 ... 11=축월). 입춘=315도에서 시작."""
    return int(((lon - 315) % 360) // 30)


def find_boundary(jd, forward=True):
    """jd 기준 다음(또는 이전) 절기 시각의 JD를 찾는다."""
    k0 = month_k(sun_longitude(jd))
    step = 0.5 if forward else -0.5
    a, b = jd, jd
    for _ in range(80):
        b = a + step
        if month_k(sun_longitude(b)) != k0:
            break
        a = b
    lo, hi = (a, b) if forward else (b, a)
    # 이분법으로 정밀화 (lo는 k0 쪽 / hi는 반대쪽이 되도록 맞춤)
    in_side, out_side = a, b
    for _ in range(40):
        mid = (in_side + out_side) / 2
        if month_k(sun_longitude(mid)) == k0:
            in_side = mid
        else:
            out_side = mid
    return (in_side + out_side) / 2


# ------------------------------------------------------------
# 2. 네 기둥 계산
# ------------------------------------------------------------
def 육십갑자_번호(stem, branch):
    for n in range(60):
        if n % 10 == stem and n % 12 == branch:
            return n
    raise ValueError("잘못된 간지 조합")


def 기둥(n):
    return (n % 10, n % 12)


def 계산(year, month, day, hour, minute, 보정분, 야자시):
    """
    hour가 None이면 시주 없이 계산.
    보정분: 지역 시차 보정(분). 보통 30.
    야자시: True면 23:00~24:00에도 일주를 바꾸지 않음(당일 유지).
    """
    # (1) 절기 판단은 '법정 시각(KST)'으로
    h0 = hour if hour is not None else 12
    m0 = minute if hour is not None else 0
    legal = datetime(year, month, day, h0, m0)
    jd = to_jd(legal - timedelta(hours=9))  # KST -> UTC
    lon = sun_longitude(jd)
    k = month_k(lon)

    # 연주: 입춘(황경 315도) 이전이면 전년도
    saju_year = year
    if month in (1, 2) and lon < 315:
        saju_year = year - 1
    y_stem, y_branch = (saju_year - 4) % 10, (saju_year - 4) % 12

    # 월주: 월지는 인월부터, 월간은 연간에서 결정 (갑기년 병인두)
    m_branch = (2 + k) % 12
    m_stem = ((y_stem % 5) * 2 + 2 + k) % 10

    # (2) 일주/시주는 '보정된 시각'으로
    corrected = legal - timedelta(minutes=보정분) if hour is not None else legal
    day_date = corrected.date()
    d_corr = corrected.hour + corrected.minute / 60
    if hour is not None and d_corr >= 23 and not 야자시:
        day_date += timedelta(days=1)  # 23시 이후는 다음 날 일주
    일차 = (day_date - date(2000, 1, 1)).days
    d_n = (54 + 일차) % 60          # 2000-01-01 = 무오일(54번)
    d_stem, d_branch = 기둥(d_n)

    # 시주
    if hour is not None:
        h_branch = int(((d_corr + 1) % 24) // 2)
        h_stem = ((d_stem % 5) * 2 + h_branch) % 10
        시 = (h_stem, h_branch)
    else:
        시 = None

    return {
        "년": (y_stem, y_branch),
        "월": (m_stem, m_branch),
        "일": (d_stem, d_branch),
        "시": 시,
        "jd": jd,
        "saju_year": saju_year,
    }


# ------------------------------------------------------------
# 3. 십성 / 오행 / 대운
# ------------------------------------------------------------
def 십성(일간, 대상):
    """일간 기준으로 대상 천간의 십성."""
    e, o = 천간_오행[일간], 천간_오행[대상]
    same = (일간 % 2) == (대상 % 2)
    if e == o:
        return "비견" if same else "겁재"
    if (e + 1) % 5 == o:
        return "식신" if same else "상관"
    if (e + 2) % 5 == o:
        return "편재" if same else "정재"
    if (o + 2) % 5 == e:
        return "편관" if same else "정관"
    return "편인" if same else "정인"   # (o + 1) % 5 == e


def 오행_개수(기둥들):
    cnt = [0] * 5
    for s, b in 기둥들:
        cnt[천간_오행[s]] += 1
        cnt[지지_오행[b]] += 1
    return cnt


def 대운(result, 성별, 월주번호):
    y_stem = result["년"][0]
    양년 = (y_stem % 2 == 0)
    순행 = (양년 and 성별 == "남") or ((not 양년) and 성별 == "여")
    jd = result["jd"]
    경계 = find_boundary(jd, forward=순행)
    일수 = abs(경계 - jd)
    나이 = 일수 / 3           # 3일 = 1년
    년 = int(나이)
    개월 = int((나이 - 년) * 12)
    목록 = []
    for i in range(1, 9):
        n = (월주번호 + (i if 순행 else -i)) % 60
        목록.append((년 + (i - 1) * 10, 기둥(n)))
    return 순행, 년, 개월, 목록


# ------------------------------------------------------------
# 4. 출력 도우미
# ------------------------------------------------------------
def 글자(p):
    s, b = p
    return 천간[s] + 지지[b]


def 한자(p):
    s, b = p
    return 한자_천간[s] + 한자_지지[b]


def 출력(result, 성별):
    일간 = result["일"][0]
    이름들 = ["시", "일", "월", "년"]  # 전통 표기: 오른쪽이 년주 → 왼쪽부터 시·일·월·년
    print("\n" + "=" * 46)
    print(f"  사주 팔자 (입춘 기준 {result['saju_year']}년생 취급)")
    print("=" * 46)
    print("        " + "   ".join(f"{n}주" for n in 이름들))
    print("천간십성 " + "   ".join(
        f"{(십성(일간, result[n][0]) if result[n] and n != '일' else ('일간' if n == '일' else '--')):>3}"
        if result[n] else " --" for n in 이름들))
    print("천간     " + "   ".join(
        f" {천간[result[n][0]]}{한자_천간[result[n][0]]}" if result[n] else " --" for n in 이름들))
    print("지지     " + "   ".join(
        f" {지지[result[n][1]]}{한자_지지[result[n][1]]}" if result[n] else " --" for n in 이름들))
    print("지지십성 " + "   ".join(
        f"{십성(일간, 지지_본기[result[n][1]]):>3}" if result[n] else " --" for n in 이름들))

    # 오행
    기둥들 = [result[n] for n in 이름들 if result[n]]
    cnt = 오행_개수(기둥들)
    print("\n[오행 분포]")
    for name, c in zip(오행_이름, cnt):
        print(f"  {name} {'■' * c}{'□' * (4 - c if c < 4 else 0)} {c}개  ({오행_설명[name]})")
    없음 = [n for n, c in zip(오행_이름, cnt) if c == 0]
    많음 = [n for n, c in zip(오행_이름, cnt) if c == max(cnt) and c >= 3]
    if 없음:
        print(f"  → 없는 오행: {', '.join(없음)}")
    if 많음:
        print(f"  → 강한 오행: {', '.join(많음)}")

    # 일간 해석
    g = 천간[일간]
    print(f"\n[일간: {g}({한자_천간[일간]}) · {오행_이름[천간_오행[일간]]}]")
    print(f"  {일간_설명[g]}")

    # 대운
    월번호 = 육십갑자_번호(*result["월"])
    순행, 년, 개월, 목록 = 대운(result, 성별, 월번호)
    print(f"\n[대운] {'순행' if 순행 else '역행'} · 대운 시작 약 {년}세 {개월}개월")
    print("  나이  " + "  ".join(f"{a:>3}" for a, _ in 목록))
    print("  간지  " + "  ".join(f"{글자(p):>3}" for _, p in 목록))
    print("\n※ 참고·오락용입니다. 만세력 사이트와 비교해 보세요.")


# ------------------------------------------------------------
# 5. 입력 받기
# ------------------------------------------------------------
def 입력_숫자(문구, 최소, 최대, 빈값허용=False):
    while True:
        s = input(문구).strip()
        if 빈값허용 and s == "":
            return None
        try:
            v = int(s)
            if 최소 <= v <= 최대:
                return v
        except ValueError:
            pass
        print(f"  {최소}~{최대} 사이 숫자를 입력해 주세요.")


def 음력을_양력으로(y, m, d, 윤달):
    try:
        from korean_lunar_calendar import KoreanLunarCalendar
    except ImportError:
        print("  음력 변환에는 라이브러리가 필요해요: pip install korean-lunar-calendar")
        return None
    cal = KoreanLunarCalendar()
    if not cal.setLunarDate(y, m, d, 윤달):
        print("  올바르지 않은 음력 날짜입니다.")
        return None
    iso = cal.SolarIsoFormat()
    yy, mm, dd = map(int, iso.split("-"))
    print(f"  → 양력 {yy}년 {mm}월 {dd}일로 변환했어요.")
    return yy, mm, dd


def main():
    print("=== 사주 계산기 ===")
    while True:
        while True:
            cal = input("달력 종류 (1=양력, 2=음력): ").strip()
            if cal in ("1", "2"):
                break
        y = 입력_숫자("태어난 해(예: 1995): ", 1900, 2100)
        m = 입력_숫자("월: ", 1, 12)
        d = 입력_숫자("일: ", 1, 31)

        if cal == "2":
            윤 = input("윤달인가요? (y/n): ").strip().lower() == "y"
            r = 음력을_양력으로(y, m, d, 윤)
            if r is None:
                continue
            y, m, d = r
        else:
            try:
                date(y, m, d)
            except ValueError:
                print("  존재하지 않는 날짜예요. 다시 입력해 주세요.\n")
                continue

        h = 입력_숫자("태어난 시(0~23, 모르면 엔터): ", 0, 23, 빈값허용=True)
        mi = 0
        if h is not None:
            mi = 입력_숫자("분(0~59): ", 0, 59)
        while True:
            성별 = input("성별 (남/여): ").strip()
            if 성별 in ("남", "여"):
                break

        보정 = 0
        야자시 = False
        if h is not None:
            보정 = 30 if input("한국 지역 시차 30분 보정을 적용할까요? (y/n, 기본 y): ").strip().lower() != "n" else 0
            야자시 = input("23시~24시를 당일 일주로 볼까요(야자시)? (y/n, 기본 n): ").strip().lower() == "y"

        try:
            result = 계산(y, m, d, h, mi, 보정, 야자시)
            출력(result, 성별)
        except Exception as e:
            print(f"계산 중 오류가 발생했어요: {e}")

        if input("\n다시 보시겠어요? (y/n): ").strip().lower() != "y":
            break
    print("종료합니다.")


if __name__ == "__main__":
    main()
