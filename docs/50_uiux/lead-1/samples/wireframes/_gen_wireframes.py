# 와이어프레임 SVG 생성 (최종본 + 검수 1회차 반영): 판 화면 S0 5장 + 겹침 층 L01~L20 20장
# 검수 2회차 반영 (2026-12-08): L03b 건너뛰기 확인 띠 추가(M6) · L09 표시된 칸 · L12 갈렸어요 · L13 기호 표기
# 검수 1회차 반영 (2026-12-08, 부서장): L05 연쇄 번짐 메뉴 삭제 [폐기→M1] · L20 공유 삭제·광고 0 [M1] · L10 안전 버튼 먼저 (R2)
#   · L17 상단 바 제목 자리 (R4) · s0e 360×640 T2 v2 배치 추가 (M8, 실측 = ../measure/results-2026-12-08-r2.txt B표, 1회차 파일 폐기)
# 치수 = single-screen-flow.html 내장 브라우저 실측 (360x760 / 1280x800, 2026-12-08)
# 층 번호·이름 = members/02_screen-spec.md 1장 표 (M2). 문구 = members/03_ux-copy.md 키 (M3)
# 표준 라이브러리만 사용. 실행: python _gen_wireframes.py
import os, glob
OUT = os.path.dirname(os.path.abspath(__file__))
F = 'font-family="Malgun Gothic, Apple SD Gothic Neo, sans-serif"'
INK, SUB, ACC, RED, PAPER, CELL, SHEET = "#1C2830", "#3F4D54", "#1D5866", "#9E2A1F", "#E4EAE8", "#D3DCD9", "#F6F8F7"


def svg(w, h, title, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h+40}" width="{w}" height="{h+40}" {F}>'
            f'<title>{title}</title><rect width="{w}" height="{h+40}" fill="#ffffff"/>'
            f'<text x="8" y="22" font-size="13" font-weight="700" fill="{INK}">{title}</text>'
            f'<g transform="translate(0,32)"><rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" fill="{PAPER}" stroke="{INK}"/>{body}</g></svg>')


def box(x, y, w, h, label="", fill=SHEET, dash=False, sw=1.5, fs=11, color=INK, rx=6):
    d = ' stroke-dasharray="5 4"' if dash else ''
    t = ''
    if label:
        lines = label.split('\n')
        for i, l in enumerate(lines):
            t += f'<text x="{x+w/2}" y="{y+h/2+fs*0.35+(i-(len(lines)-1)/2)*(fs+3)}" font-size="{fs}" text-anchor="middle" fill="{color}">{l}</text>'
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{INK}" stroke-width="{sw}"{d}/>' + t


def txt(x, y, s, fs=10, color=SUB, bold=False, anchor="start"):
    b = ' font-weight="700"' if bold else ''
    return f'<text x="{x}" y="{y}" font-size="{fs}" fill="{color}"{b} text-anchor="{anchor}">{s}</text>'


def grid(x, y, size, n, fill=CELL, gap=3):
    c = (size - gap * (n - 1)) / n
    s = ''
    for r in range(n):
        for k in range(n):
            s += f'<rect x="{x+k*(c+gap):.1f}" y="{y+r*(c+gap):.1f}" width="{c:.1f}" height="{c:.1f}" rx="3" fill="{fill}"/>'
    return s


def note(x, y, s, fs=10):
    return txt(x, y, s, fs, RED)


# ---------- 360x760 판 화면 골격 (실측 좌표) ----------
def bar(title="캠페인 5/10", sub="보통 판 · 6×6 · 방울 6개"):
    return (box(12, 8, 64, 44, "≡ 메뉴") + txt(84, 26, title, 13, INK, True) + txt(84, 43, sub, 10)
            + box(240, 8, 52, 44, "소리") + box(298, 8, 50, 44, "? 규칙"))


def s0(kind="paint", n=6, band="칩을 골라 첫 방울을 떨어뜨리세요", act=None, chips=True):
    b = bar()
    b += box(12, 58, 184, 184, "", fill="none", dash=True) + grid(16, 62, 176, n)
    b += txt(204, 74, "목표판 · 이 무늬를 만드세요", 10, INK, True)
    b += txt(204, 92, "여분 잉크 s/S ●●○") + box(204, 138, 144, 44, "근거 보기") + box(204, 190, 144, 44, "포기")
    b += txt(20, 262, "내 판 · 칸을 눌러 떨어뜨려요 (실선 3px)", 10)
    b += box(32, 274, 296, 296, "", sw=3) + grid(37, 279, 286, n)
    if kind == "paint" and chips:
        for i in range(6):
            b += box(12 + i * 57, 578, 48, 48, f"{i+1}")
    elif kind == "peel":
        b += box(120, 578, 48, 48, "1", dash=True) + box(176, 578, 48, 48, "2", dash=True)
    elif kind == "chain":
        b += txt(130, 606, "○○○  연쇄 0", 13, INK, True)
    b += box(12, 634, 336, 52, band, fill="none", fs=10)
    if act:
        b += act
    return b


ACT_NEXT = box(12, 696, 336, 52, "다음 판", fill=ACC, color="#fff", fs=13)
pages = []


def save(name, w, h, title, body, layer=""):
    open(os.path.join(OUT, name), 'w', encoding='utf-8').write(svg(w, h, title, body))
    pages.append((name, title, layer))


def dim(w=360, h=760):
    return f'<rect x="0" y="0" width="{w}" height="{h}" fill="{INK}" opacity=".45"/>'


def sheet_modal(title, inner, y=300, h=460):
    return dim() + f'<rect x="0" y="{y}" width="360" height="{h}" fill="{SHEET}" stroke="{INK}" stroke-width="3" rx="16"/>' + txt(16, y + 32, title, 16, INK, True) + box(304, y + 10, 44, 44, "×") + inner


def card_modal(title, inner, y=230, h=300):
    return dim() + f'<rect x="20" y="{y}" width="320" height="{h}" fill="{SHEET}" stroke="{INK}" stroke-width="3" rx="16"/>' + txt(36, y + 32, title, 16, INK, True) + inner


def bottom_sheet(y, inner):
    return f'<rect x="12" y="{y}" width="336" height="{686-y}" fill="{SHEET}" stroke="{INK}" stroke-width="3" rx="12"/>' + inner


# ---------- S0 판 화면 ----------
save("s0a_board-paint_360.svg", 360, 760, "S0-a 판 화면 · 칠하기 (360×760, 스크롤 0)",
     s0() + note(20, 742, "6×6 칸: 목표 27.1[실측]/27.0[계산] · 내 판 45.2 · 칩 48 · 막대 8~52"), "S0")
save("s0b_board-peel-intro_360.svg", 360, 760, "S0-b 판 화면 · 입문 벗기기 (안 B: 벗김 → 같은 그림 칠하기)",
     s0("peel", 4, "맨 위 방울 벗기기 · 십자가 온전한 색이 맨 위예요") + note(20, 742, "입문 3판 = 벗김 2탭 + 칠하기 1탭 = 첫 방울 3탭 [실측]"), "S0")
save("s0c_board-chain_360.svg", 360, 760, "S0-c 판 화면 · 연쇄 번짐 방식 (?arm=chain 전용, M1)",
     s0("chain", 6, "빈 칸을 한 번 눌러 먹물을 떨어뜨려요") + note(20, 742, "1탭 = 미리보기(번질 칸 테두리), 같은 칸 2탭 = 확정"), "S0")
# 데스크톱 1280x800
d = (box(78, 12, 64, 44, "≡ 메뉴") + txt(150, 30, "캠페인 5/10", 13, INK, True) + txt(150, 47, "보통 판 · 6×6 · 방울 6개", 10)
     + box(1093, 12, 44, 44, "소리") + box(1143, 12, 60, 44, "? 규칙"))
d += box(78, 68, 298, 298, "", fill="none", dash=True) + grid(83, 73, 288, 6)
d += txt(78, 390, "목표판 · 이 무늬를 만드세요", 11, INK, True) + txt(78, 410, "여분 잉크 3/3 ●●●") + box(78, 440, 298, 44, "근거 보기") + box(78, 492, 298, 44, "포기")
d += txt(409, 84, "내 판 · 칸을 눌러 떨어뜨려요", 10) + box(409, 92, 481, 481, "", sw=3) + grid(414, 97, 471, 6)
for i in range(6):
    d += box(922 + (i % 2) * 60, 68 + (i // 2) * 60, 48, 48, f"{i+1}")
d += box(922, 248, 280, 72, "결과 띠 (안내·불일치·근거)", fill="none", fs=10)
d += box(922, 332, 280, 52, "행동 띠: 다음 판 332~384 [실측]", fill=ACC, color="#fff", fs=11)
d += note(409, 600, "3열: 목표 298 · 내 판 481 (칸 76.1) · 오른쪽 280. 목표 칸 46.2 [실측] · 문서 높이 800")
d += note(409, 618, "결과 시트(L12·L13·L19·L20) = 오른쪽 열 68~320, 칩 격자는 숨김")
save("s0d_board_1280.svg", 1280, 800, "S0-d 판 화면 · 데스크톱 1280×800 (오른쪽 열 = 칩·결과 띠·행동 띠)", d, "S0")
# 360x640 T2 v2 (M8 확정, 검수 1회차 Q5): 행동 띠 = 칩 줄 아래 문서 흐름, 목표판 164, 내 판 라벨 = 테두리 탭
e = bar() + box(12, 58, 164, 164, "", fill="none", dash=True) + grid(16, 62, 156, 6)
e += txt(184, 74, "목표판 · 이 무늬를 만드세요", 10, INK, True) + txt(184, 92, "여분 잉크 s/S ●●○")
e += box(184, 128, 164, 44, "근거 보기") + box(184, 178, 164, 44, "포기")
e += box(35.5, 228, 289, 289, "", sw=3) + grid(40.5, 233, 279, 6) + box(110, 219, 140, 18, "내 판 ▼ 여기에 떨어뜨리기", fill=PAPER, sw=1, fs=9, rx=9)
for i in range(6):
    e += box(16 + i * 56, 525, 48, 48, f"{i+1}")
e += box(12, 581, 336, 52, "다른 칸 3 · 2번째나 그 앞        [되감기]", fill="none", fs=11)
save("s0e_board-paint_360x640_T2.svg", 360, 640, "S0-e 360×640 T2 v2: 칩 525~573 · 행동 띠 581~633 (문서 흐름) · 문서 640", e, "S0")

# ---------- 겹침 층 L01~L20 (360) ----------
b = f'<rect x="0" y="0" width="360" height="760" fill="{PAPER}"/>' + '<circle cx="180" cy="330" r="26" fill="#1C2830"/>' + txt(180, 390, "잉크를 준비하고 있어요", 13, INK, True, "middle")
b += txt(180, 420, "실패 시: 불러오기 오류 + 원인 1줄 + [다시 시도] (W4) · 10초 지연 = [새로 고침] (W3)", 10, RED, False, "middle")
save("L01_loading-cover_360.svg", 360, 760, "L01 로딩 덮개 (?sim=loaderror = 오류 상태)", b, "L01")
save("L02_resume-band_360.svg", 360, 760, "L02 이어하기 띠 (결과 띠 자리)", s0(band="하던 판을 이어서 해요 · 첫 입력 때 닫힘"), "L02")
save("L03_intro-band_360.svg", 360, 760, "L03 입문 안내 띠 (입문 1~3판)", s0("peel", 4, "입문 1/3 · 맨 위 방울 벗기기\n벗긴 순서를 거꾸로 하면 칠할 순서예요"), "L03")
save("L03b_intro-skip-confirm_360.svg", 360, 760, "L03b 입문 건너뛰기 확인 띠 (M6, 결과 띠 자리 + 행동 띠 2버튼)", s0("peel", 4, "입문을 건너뛰면 바로 오늘의 판으로 가요") + box(12, 640, 164, 52, "입문 계속") + box(184, 640, 164, 52, "건너뛰기", fill=ACC, color="#fff"), "L03b")
inner = ''.join(txt(36, 300 + i * 18, s, 10, INK) for i, s in enumerate([
    "• 방울은 그 칸과 위·아래·왼쪽·오른쪽으로 번져요", "• 나중에 떨어진 색이 먼저 색을 덮어요", "• 색마다 방울은 1개예요",
    "• 방울 표식을 누르면 그 방울부터 되감아요", "• 1개만 되감아도 여분 잉크 1개를 써요", "별 기준 ★★★ 0번 · ★★☆ 1번 · ★☆☆ 2번+",
    "× ○ △ 범례 · 키보드 표"]))
save("L04_rules-card_360.svg", 360, 760, "L04 규칙 카드 (? 버튼·? 키 / 입문 직후 1회 자동)", s0() + card_modal("규칙", inner + box(36, 440, 288, 44, "닫기"), 240, 270), "L04")
inner = box(16, 360, 328, 64, "오늘의 판 · 가벼운 판 #8   [열기]")
for i in range(6):
    inner += box(16 + (i % 2) * 168, 444 + (i // 2) * 60, 160, 52, f"{i+1}. 가벼운/보통/깊은 판\n크기 · 방울 · ★")
inner += box(16, 632, 120, 44, "설정") + box(144, 632, 200, 44, "입문 다시 하기")   # [폐기→M1] "다른 놀이: 연쇄 번짐" 삭제
save("L05_menu-sheet_360.svg", 360, 760, "L05 메뉴 시트 (≡·판 제목·Esc, 높이 ≤ 70%)", s0() + sheet_modal("메뉴", inner, 300, 460), "L05")
rows = ["소리 [켜짐]", "움직임 줄이기 [꺼짐]", "목표판 늘 크게 [꺼짐]", "기호 크게 [꺼짐]", "한 글자 단축키 [켜짐]", "언어 [한국어|English]", "실패 안내 시험: 변형 B [꺼짐]", "다음 광고 요청 결과 [모의 SDK 판단]"]
inner = ''.join(box(16, 150 + i * 52, 328, 46, r, fill="none", sw=1) for i, r in enumerate(rows))
inner += box(16, 576, 104, 40, "오프라인", fs=10) + box(128, 576, 104, 40, "저장 불가", fs=10) + box(240, 576, 104, 40, "불러오기 오류", fs=10)
inner += box(16, 624, 160, 40, "기록 지우기", fs=10) + box(184, 624, 160, 40, "개인정보 처리방침", fs=10) + box(16, 680, 328, 52, "판으로 돌아가기", fill=ACC, color="#fff")
save("L06_settings-sheet_360.svg", 360, 760, "L06 설정 시트 (Esc → L05 복귀, 시험용 상태 모의 포함)", s0() + sheet_modal("설정", inner, 96, 664), "L06")
b = s0() + box(32, 274, 296, 296, "목표판 크게\n(내 판 자리, 같은 좌표)\n탭·T·Esc·칩 선택 = 닫기", fill=SHEET, sw=2, dash=True, fs=12)
save("L07_big-target_360.svg", 360, 760, "L07 목표판 크게 (내 판 자리 위)", b, "L07")
act = box(12, 696, 164, 52, "되감기", fill=ACC, color="#fff") + box(184, 696, 164, 52, "취소")
b = s0(band="6번째부터 1개가 칩으로 돌아와요\n여분 잉크 3 → 2", act=act) + '<rect x="37" y="420" width="94" height="94" fill="none" stroke="#9E2A1F" stroke-dasharray="4 3" stroke-width="2"/>'
save("L08_rewind-confirm_360.svg", 360, 760, "L08 되감기 확인 띠 (표식 탭·쓴 칩 탭·Z → 같은 칸 Enter = 확정)", b + note(140, 470, "돌아올 칸 = 빗금"), "L08")
b = s0(band="표시된 칸을 보세요 · 모양: 십자는 그 색이 보이는 칸을 모두 덮어요") + '<rect x="45" y="91" width="27" height="27" fill="none" stroke="#1D5866" stroke-width="4"/>'
save("L09_hint_360.svg", 360, 760, "L09 근거 보기 (목표판 칸 표시(테두리) + 결과 띠 1줄)", b, "L09")
act = box(12, 696, 164, 52, "계속 풀기", fill=ACC, color="#fff") + box(184, 696, 164, 52, "포기하기", color=RED)   # R2: 안전 버튼 먼저·기본 초점
save("L10_giveup-confirm_360.svg", 360, 760, "L10 포기 확인 띠 (정답 보기 확인에도 재사용)", s0(band="이 판을 포기할까요? 실패로 남아요", act=act), "L10")
b = s0(band="다른 칸 6개 × 1칸 · ○ 3칸 · △ 2칸\n2번째 방울이나 그 앞에서 갈렸어요", act=txt(12, 720, "△ 칸은 두 방울의 위아래가 바뀐 칸이에요", 11, INK))
b += note(20, 742, "기본 = 변형 A (mismatch.split.A) · 설정 시험 켜면 변형 B (split.B)")
save("L11_mismatch-band_360.svg", 360, 760, "L11 불일치 결과 띠 + 내 판 × ○ △", b, "L11")
inner = txt(28, 560, "여분 잉크를 다 썼어요", 15, RED, True) + txt(28, 580, "다른 칸 n개 · k번째 방울이나 그 앞에서 갈렸어요", 10, INK, True) + txt(28, 598, "△ 칸은 두 방울의 위아래가 바뀐 칸이에요", 10) + box(28, 616, 304, 44, "정답 보기")
act = box(12, 696, 164, 52, "재도전", fill=ACC, color="#fff") + box(184, 696, 164, 52, "다음 판")
save("L12_fail-sheet_360.svg", 360, 760, "L12 실패 시트 (재도전 = 광고 요청 지점)", s0(act=act) + bottom_sheet(532, inner), "L12")
inner = txt(28, 600, "완성! ★★★ · 되감기 0번", 15, INK, True) + txt(28, 620, "열쇠 방울: 2번째 빨강 ◆", 10) + box(28, 632, 146, 44, "결과 공유") + box(186, 632, 146, 44, "덧칠 다시 보기")
save("L13_clear-sheet_360.svg", 360, 760, "L13 클리어 시트 (다음 판 696~748 = 광고 요청 지점)", s0(act=ACT_NEXT) + bottom_sheet(576, inner), "L13")
act = txt(24, 728, "정답 재생 4/6", 12, INK) + box(260, 702, 88, 40, "건너뛰기")
save("L14_replay-band_360.svg", 360, 760, "L14 재생 띠 (정답 보기·덧칠 다시 보기)", s0(band="", act=act), "L14")
inner = box(32, 470, 296, 140, "", fill=SHEET, sw=2) + txt(44, 492, "공유될 내용", 10, INK, True)
inner += box(44, 500, 272, 54, "덧칠 순서 캠페인 5 ★★★\n◆◆◆◆◆◆\n되감기 0 · 연속 1일", fill=PAPER, sw=0, fs=10) + txt(44, 572, "정답 칸과 색은 들어가지 않아요", 9)
inner += box(44, 578, 130, 28, "복사하기", fill=ACC, color="#fff", fs=10) + box(186, 578, 130, 28, "닫기", fs=10)
save("L15_share-preview_360.svg", 360, 760, "L15 [폐기→M11 #23] 미리보기 상자 형태 (현행 = L13 안 1줄 + 복사 알림 2초) · 격자 규칙 R1~R7 참고용", s0(act=ACT_NEXT) + bottom_sheet(620, "") + inner, "L15")
b = s0() + f'<rect x="0" y="0" width="360" height="760" fill="{INK}" opacity=".92"/>' + txt(180, 230, "잠깐 쉬어 가요. 광고 뒤에 다음 판이 열려요", 12, "#fff", True, "middle")
b += f'<rect x="30" y="260" width="300" height="250" fill="none" stroke="#fff" stroke-dasharray="6 4" stroke-width="2"/>' + txt(180, 390, "가짜 광고 상자 · 모의 SDK · 300×250", 11, "#fff", False, "middle")
b += txt(180, 540, "판은 두고 간 그대로예요", 11, "#fff", False, "middle")
save("L16_ad-cover_360.svg", 360, 760, "L16 광고 휴식 덮개 (입력 차단, Esc·뒤로 무시)", b + note(12, 742, "gameplayStop → commercialBreak → 첫 입력 때 gameplayStart"), "L16")
b = s0() + box(84, 8, 150, 44, "오프라인 · 판은 계속 [닫기]", fill=INK, color="#fff", fs=10)   # R4: 상단 바 제목 자리 8~52
save("L17_offline-band_360.svg", 360, 760, "L17 오프라인·저장 불가 띠 (상단 바 제목 자리 8~52, 판 가림 0)", b, "L17")
inner = txt(36, 300, "저장 기록이 손상돼 새로 시작했어요.", 11, INK) + txt(36, 318, "반복되면 설정에서 기록을 지우세요", 11, INK) + box(36, 340, 288, 44, "닫기", fill=ACC, color="#fff")
save("L18_error-card_360.svg", 360, 760, "L18 오류 카드 (저장 손상·날짜 바뀜·복사 실패)", s0() + card_modal("안내", inner, 250, 160), "L18")
inner = txt(28, 600, "오늘의 판 완성 · ★★☆", 15, INK, True) + txt(28, 620, "새 판까지 n시간 m분 · 연속 1일", 10) + box(28, 632, 304, 44, "캠페인 이어 하기")
save("L19_today-done_360.svg", 360, 760, "L19 오늘 판 완료 시트", s0(act=ACT_NEXT) + bottom_sheet(576, inner), "L19")
inner = txt(28, 600, "연쇄 완성! ★★★", 15, INK, True) + txt(28, 620, "1번째 시도에 완성 · 연쇄 2", 10) + txt(28, 640, "★★★ 1번 · ★★☆ 2번 · ★☆☆ 3번째 시도", 10)   # [M1] 공유 0
save("L20_chain-result_360.svg", 360, 760, "L20 연쇄 번짐 결과 시트 (top 578 · 공유 0 · 광고 0, M1)", s0("chain", act=ACT_NEXT) + bottom_sheet(578, inner), "L20")

# 이전 회차 wf01~wf16 정리
for old in glob.glob(os.path.join(OUT, "wf[0-9][0-9]_*.svg")):
    os.remove(old)

items = ''.join(f'<figure><figcaption>{t}</figcaption><img src="{n}" alt="{t}" loading="lazy"></figure>' for n, t, _ in pages)
html = ('<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>와이어프레임 S0 + L01~L20 + L03b</title>'
        '<style>body{margin:16px;font-family:system-ui,sans-serif;background:#f2f4f3;color:#1C2830}figure{display:inline-block;vertical-align:top;margin:8px}'
        'figcaption{font-size:12px;max-width:360px}img{max-width:360px;border:1px solid #ccc;background:#fff}figure:nth-child(4) img{max-width:760px}</style></head>'
        f'<body><h1>와이어프레임 {len(pages)}장 (판 화면 5 + 겹침 층 21, L03b 포함)</h1><p>치수 = single-screen-flow.html 실측 (360×640 = 배치 골격 실측). 층 번호 = screen-spec 1.2. 병합 지시 adopted/01_grafts.md 우선.</p>{items}</body></html>')
open(os.path.join(OUT, "index.html"), 'w', encoding='utf-8').write(html)
print(len(pages), "장 생성")
