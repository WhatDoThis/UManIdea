// 21팀 배정 자료 (문서용, 제품 코드 아님). 배정표 01_task-board.md 의 표는 이 자료에서 만듦
// card = 원 카드, team = 구현 팀, D = 구현 h, n = [이식과 재사용, 새 시험, 공백 시험] 수, pre = 작업 선행, ext = 문서나 소유자 선행
// 공백 시험을 나눈 작업은 나눈 쪽마다 더 드는 시간을 n 에 넣음 (공백-n, 공백-z 의 13b2 몫 = 2). x = 소유자 확인 화면을 만드는 25팀 h
// ext 에 (완료 조건), (답이 없으면 기본 처리)를 붙인 것은 시작을 막지 않음. 시작과 완료의 구분 = 03_start-gate.md 5장
const T = (id, card, team, D, n, pre, o) => ({ id, card, team, D, n, pre, ext: [], ...o });
const r = (p, a, b) => Array.from({ length: b - a + 1 }, (_, i) => `${p}${a + i}`);
const C01 = ['C-01a', 'C-01b', 'C-01c'], C05 = ['C-05a', 'C-05b'], GATE = ['D-01', '착수 조건 10개'];
const layer = (...x) => x.map((y) => `src/ports/render/layers/${y}.ts`);

export const TASKS = [
  T('C-01a', 'C-01', 24, 4.45, [3, 16, 0], [], { ext: GATE, title: '빌드 도구',
    files: ['package.json', 'tools/build/**'], tfiles: ['tests/build/c01a/**', 'tests/fixtures/pack-dev.json', 'tests/fixtures/entry-dev.ts', 'tests/fixtures/shell-dev.html'],
    tests: ['X2', 'X4', 'X6', 'X7', ...r('B', 1, 9), '스키마-T99', 'H2', 'H3', 'CM9'], req: ['NFR-01', 'NFR-02', 'NFR-08', 'NFR-11', 'NFR-12', 'CON-01'],
    cmd: 'build', done: '시험 실패 0<br>같은 입력의 빌드 2회 sha256 동일<br>B1 값이 빌드 기록에 있음 (경보 80 KB, 중단 100 KB)<br>8팀 원본 157건 재실행 = 157 통과, 0 실패<br>`</script>` 가 든 자료를 넣고 꺼낸 값 = 원래 값' }),
  T('C-01b', 'C-01', 23, 1.5, [0, 2, 1], [], { ext: GATE, title: '셸과 시계',
    files: ['src/shell/index.html', 'src/ports/clock/**'], tfiles: ['tests/build/c01b/**', 'tests/support/**'],
    tests: ['공백-af', 'CL1'], req: ['NFR-11', 'NFR-12'],
    cmd: 'build', done: '시험 실패 0<br>셸 원본의 CSP meta 정확히 1개, 외부 주소 0<br>시계의 날짜 글자 = 기기 현지 YYYY-MM-DD' }),
  T('C-01c', 'C-01', 22, 1.5, [0, 1, 0], [], { ext: [...GATE, '형 질문 T01 ~ T67: 6부서의 답 (2026-12-09 에 67건 모두 받음, 명세 5.1)'], title: '공개 형과 포트 계약',
    files: ['src/core/types.ts', 'src/core/ports.ts'], tfiles: ['tests/build/c01c/**'],
    tests: ['X3', 'X6'], req: ['NFR-11'],
    cmd: 'build', done: '시험 실패 0<br>형 제거 뒤 실행 코드 0줄<br>명세 2장의 공개 이름 빠짐 0' }),
  T('C-02', 'C-02', 22, 13.8, [51, 4, 1], C01, { title: '규칙 엔진',
    files: ['src/core/rules/overpaint/**'], tfiles: ['tests/rules/c02/**', 'tests/vectors/overpaint/v1/fw-13.json', 'tests/vectors/overpaint/v1/make-fw-13.mjs'],
    tests: [...r('R', 1, 11), ...r('S', 1, 4), 'S6', 'X1', 'X3', 'X5', 'ER1', '공백-ah', 'CM1', 'CM2', 'CM3', 'H5', 'H6', 'RT1', 'RT2'],
    req: ['FR-01', 'FR-02', 'FR-03', 'FR-04', 'FR-05', 'FR-13', 'FR-14', 'FR-15', 'NFR-08', 'NFR-09'],
    cmd: 'rules', done: '시험 실패 0, 이식 47건과 재사용 4건 실행<br>8팀 원본 157건 재실행 = 157 통과, 0 실패<br>fw 벡터 5,200줄 불일치 0, 경계 예 4종 통과' }),
  T('C-03', 'C-03', 24, 10.2, [1, 17, 0], ['C-02'], { ext: ['D-03'], title: '생성기 덧칠+',
    files: ['tools/gen/**'], tfiles: ['tests/gen/c03/**'],
    tests: [...r('T', 1, 4), ...r('P', 1, 12), 'P14', 'S9'], req: ['FR-06', 'FR-07', 'NFR-08'],
    cmd: 'gen', done: '시험 실패 0, T1~T4 의 실패와 통과 출력 모두 기록<br>`gen_test.py`, `sim_test.py` 실패 0<br>같은 시드 2회 sha256 동일<br>OI-139 답 전 완료 처리 0' }),
  T('C-04a', 'C-04', 24, 3.95, [6, 21, 2], ['C-03', 'C-04b'], { ext: ['OI-083 입문 3판 (완료 조건)'], title: '팩 도구와 출하 팩',
    files: ['tools/pack/**', 'src/packs/daily-2027.json', 'src/packs/campaign.json', 'src/packs/tutorial.json', 'src/packs/packs.lock', 'src/packs/fw-check.json'], tfiles: ['tests/pack/c04a/**', 'tests/fixtures/chain-6.json'],
    tests: ['P13', ...r('팩 V', 1, 7), '팩 V9', '팩 V10', ...r('SC', 1, 9), 'CH5', '공백-k', '공백-m', 'S5', 'S7'],
    req: ['FR-06', 'FR-07', 'FR-08', 'FR-09', 'FR-10', 'FR-14', 'NFR-08', 'NFR-09'],
    cmd: 'pack', done: '시험 실패 0, V8 은 C-16 까지 미실행 표기<br>일일 365판, 2027-01-01 ~ 2027-12-31, 빠짐과 겹침 0<br>같은 팩 명령 2회 sha256 동일<br>출하 팩 3개에 `T99` 0건<br>입문 3판이 벗기기와 칠하기에 같은 그림, 스키마 통과<br>공백-m 의 거짓 건수가 `fw-check.json` 과 작업 기록에 있음' }),
  T('C-04b', 'C-04', 22, 2.0, [0, 6, 0], ['C-02'], { title: '팩 로더',
    files: ['src/core/pack/**'], tfiles: ['tests/pack/c04b/**'],
    tests: [...r('PL', 1, 5), '로더-T99'], req: ['FR-07', 'FR-08', 'NFR-08'],
    cmd: 'pack', done: '시험 실패 0<br>오류 `P_SCHEMA`, `P_HASH`, `P_REPLAY` 를 각각 1회 이상 확인' }),
  T('C-05a', 'C-05', 22, 10.25, [0, 14, 3], ['C-02'], { title: '화면 계산',
    files: ['src/game/view/**'], tfiles: ['tests/render/c05a/**', 'tests/render/harness.html'],
    tests: ['RD1', 'RD2', 'RD3', 'V-a', 'V-b', '공백-b', '공백-r', '공백-v', 'CM8', 'CM10', 'H11'],
    req: ['FR-01', 'FR-11', 'FR-12', 'FR-13', 'FR-17', 'FR-29', 'NFR-04', 'NFR-05', 'NFR-07'],
    cmd: 'render', done: '시험 실패 0<br>화면 6종에서 내 판 칸 ≥ 44 px, 가로 넘침 0, 다음 판 버튼 화면 안<br>연출 끝 시각 ≤ 2,000 ms (잠정 1,900 ms, DX-29, DX-30)<br>열쇠 칸 0 또는 1칸' }),
  T('C-05b', 'C-05', 23, 9.5, [4, 11, 1], ['C-02'], { title: 'Canvas 실행기와 층 자리',
    files: ['src/ports/render/index.ts', 'src/ports/render/canvas2d.ts', 'src/ports/render/symbols.ts', ...layer('host'), 'src/shell/styles/10-base.css'], tfiles: ['tests/render/c05b/**'],
    tests: ['공백-s', '공백-v', '공백-w', '공백-x', '공백-z', 'CM4', 'CM11', 'H4', 'H8', 'H9', 'H10', 'H12', '시험 D1'],
    req: ['FR-01', 'FR-11', 'FR-12', 'FR-17', 'NFR-04', 'NFR-06', 'NFR-07'],
    cmd: 'render', done: '시험 실패 0<br>6색 모두 기호, 기호색 먹 1색, 대비 ≥ 5.03<br>프레임 시각 기록에서 화면 표시 중 끝 ≤ 2.0초<br>`playChain` = 받은 시간표대로 재생, 끝 신호 1회<br>연쇄 알의 반복 움직임 = 1.8초, 2 px, 1.03배 (명세 4.11)' }),
  T('C-06', 'C-06', 23, 6, [0, 7, 1], C05, { x: 1, title: '입력',
    files: ['src/ports/input/index.ts', 'src/ports/input/pointer.ts', 'src/ports/input/keyboard.ts'], tfiles: ['tests/input/c06/**'],
    tests: [...r('IN', 1, 5), '병합 #7', '병합 #8', '공백-t'], req: ['FR-02', 'FR-03', 'FR-18', 'NFR-07'],
    cmd: 'input', done: '시험 실패 0<br>키마다 명령 정확히 1개 (IN3 = 잠정 DX-38)<br>한 글자 단축키 끔 = 해당 키 명령 0<br>소유자 확인용 빌드 1 에서 1판 조작 가능 (8.5)' }),
  T('C-06b', 'C-06', 25, 1, [0, 0, 0], ['C-04a', 'C-06', 'C-07', 'C-08a', 'C-09'], { title: '확인용 빌드 2',
    files: ['tests/input/c06b/**', 'docs/71_build/test/C-06b.md'], tfiles: [],
    tests: ['빌드 2 확인 5개'], req: ['FR-02', 'FR-03'],
    cmd: 'input', done: '44판을 모두 골라 열 수 있음 (연 판 수 = 44)<br>1판을 놓다가 새로고침 = 같은 상태 (저장)<br>완성 때 소리 남, 음소거 때 소리 0<br>ko 와 en 을 바꾸면 글자가 바뀌고 키 글자 노출 0<br>외부 요청 0<br>5개의 결과와 빌드 해시가 `docs/71_build/test/C-06b.md` 에 있음' }),
  T('C-07', 'C-07', 23, 4.75, [0, 10, 1], C01, { title: '소리',
    files: ['src/ports/audio/**'], tfiles: ['tests/audio/c07/**'],
    tests: [...r('AU', 1, 4), 'CM5', '공백-x', '공백-y'], req: ['FR-11', 'FR-21', 'NFR-01'],
    cmd: 'audio', done: '시험 실패 0<br>`dist` 안 소리 파일 0개<br>첫 입력 전 소리 0<br>별 음 0 (잠정 DX-31)<br>`play` 가 받은 음 모양, 길이, 크기, 시작 시각 그대로 냄' }),
  T('C-08a', 'C-08', 23, 4.25, [1, 13, 1], C01, { ext: ['DX-19, DX-33, DX-34 (답이 없으면 기본 처리)'], title: '저장',
    files: ['src/ports/save/**'], tfiles: ['tests/save/c08a/**'],
    tests: [...r('SV', 1, 5), 'T5', 'M12', '시험 D5', '병합 #3', '공백-c', '공백-n', '공백-ad'], req: ['FR-08', 'FR-13', 'FR-16', 'FR-25', 'FR-27', 'NFR-03'],
    cmd: 'save', done: '시험 실패 0<br>저장 JSON 의 식별자와 개인정보 0<br>최대 상태의 길이 ≤ 64 KiB<br>저장이 막혀도 예외 0' }),
  T('C-08b', 'C-08', 22, 1, [0, 1, 1], C01, { ext: ['DX-33 (답이 없으면 기본 처리)'], title: '스트릭과 별 기록 계산',
    files: ['src/core/progress/**'], tfiles: ['tests/save/c08b/**'],
    tests: ['공백-c'], req: ['FR-08', 'FR-13', 'FR-16'],
    cmd: 'save', done: '시험 실패 0<br>예: 마지막 12-09, 12-10 판을 12-11 00:05 완성 = +1, 마지막 = 12-10<br>별 = 첫 완성만 기록, 정답을 본 뒤 기록 0<br>끊김 표시: 마지막 = 어제면 유지, 그저께 이전이면 0. 저장 값과 최고 기록 변경 0' }),
  T('C-09', 'C-09', 22, 4.25, [0, 14, 1], C05, { ext: ['D-04'], title: '한, 영 문구',
    files: ['index', 'ko', 'en', 'name', 'error-keys'].map((x) => `src/core/i18n/${x}.ts`), tfiles: ['tests/i18n/c09/**'],
    tests: [...r('N', 1, 4), '팩 V9', '공백-f', '공백-m'], req: ['FR-14', 'FR-20', 'NFR-05', 'NFR-10'],
    cmd: 'i18n', done: '시험 실패 0<br>ko, en 키 차이 0, 금지어 0<br>오류 코드 16종마다 문구 키 1개 (N3 = 잠정 DX-40)<br>게임 이름 = `name.ts` 1곳<br>시험용 화면의 360폭에서 영어 문구 넘침 0<br>안전 문구 키 2개가 ko, en 에 있고 k 자리 0' }),
  T('C-10', 'C-10', 24, 5, [0, 9, 1], C01, { ext: ['D-02'], title: '포털 공통부와 mock',
    files: ['types', 'guard', 'mock', 'detect', 'registry'].map((x) => `src/ports/portal/${x}.ts`), tfiles: ['tests/portal/c10/**'],
    tests: ['M3', 'M6', 'M7', 'M8', 'M9', 'M10', 'M16', 'M17', 'M18', '공백-u'], req: ['FR-22', 'FR-23', 'FR-24', 'NFR-02', 'NFR-12', 'NFR-13', 'CON-06'],
    cmd: 'portal', done: '시험 10종 실패 0<br>모든 주소에서 mock 선택 (OI-128)<br>원격 스크립트 주입 0, 원격 요청 0' }),
  T('13a', 'C-13', 22, 5.8, [0, 37, 4], ['C-04a', 'C-05a', 'C-07', 'C-08a', 'C-08b', 'C-09', 'C-10'], { title: '상태 기계',
    files: ['src/game/machine/**'], tfiles: ['tests/game/t13a/**'],
    tests: ['ST1', 'ST3', 'ST4', 'ST5', 'ST7', 'CL1', ...r('M', 1, 16), '공백-a', '공백-i', '공백-j', '공백-m', '공백-n', '공백-p', '공백-v', '공백-z', 'CM6', 'CM7', 'H7', '시험 D2', '시험 D3', '시험 D4'],
    req: ['FR-04', 'FR-05', 'FR-08', 'FR-10', 'FR-11', 'FR-13', 'FR-14', 'FR-23', 'FR-24', 'FR-25', 'FR-29', 'NFR-12'],
    cmd: 'game', done: '시험 실패 0, 전이 1~27 과 추가 전이 2개 각 1회<br>mock 기록의 신호 순서와 광고 요청 수 = 시험 기대값<br>ST1 잠정 값 6곳의 시험 이름에 DX 또는 OI 번호<br>거짓 1건 이상이거나 검사 자료가 없으면 화면에 k 를 넘기지 않음<br>입문 진행표 (명세 4.4)의 행마다 화면, 저장 값, 다음 판이 같음' }),
  T('13b1', 'C-13', 23, 11, [0, 4, 4], ['13a', 'C-06', 'C-09'], { title: '판 안의 띠와 카드',
    files: [...layer('band', 'tutorial', 'confirm', 'rules', 'target', 'hint'), 'src/shell/styles/20-band.css'], tfiles: ['tests/game/t13b1/**'],
    tests: ['병합 #9', '공백-a', '공백-m', '공백-q', '공백-r', '공백-ae'], req: ['FR-04', 'FR-05', 'FR-10', 'FR-14', 'FR-17', 'NFR-05', 'NFR-07'],
    cmd: 'game', done: '시험 실패 0<br>L02, L03, L03b, L04, L07~L11 을 각각 열고 닫음<br>360폭 2종에서 버튼 2개 상태의 스크롤 ≤ 32 px<br>안전 문구 상태의 L11 에 k 표시 0' }),
  T('13b2', 'C-13', 23, 11.5, [0, 4, 8], ['13a', 'C-06', 'C-09'], { title: '시트와 전체 화면',
    files: [...layer('loading', 'menu', 'settings', 'fail', 'result', 'share', 'error'), 'src/shell/styles/21-sheet.css'], tfiles: ['tests/game/t13b2/**'],
    tests: ['ST1', '공백-e', '공백-l', '공백-m', '공백-n', '공백-o', '공백-y', '공백-z', '공백-ad', '공백-ai'], req: ['FR-04', 'FR-09', 'FR-13', 'FR-14', 'FR-15', 'FR-17', 'FR-19', 'FR-21', 'FR-24', 'FR-28', 'NFR-03', 'NFR-13'],
    cmd: 'game', done: '시험 실패 0<br>L01, L05, L06, L12, L13, L15, L18 을 각각 열고 닫음<br>설정 10항목, 처리방침 1탭<br>전 층의 입력란, 구매 버튼, 동의 창 0 (글상자 1개는 읽기 전용)<br>안전 문구 상태의 L12 에 k 표시 0<br>n < K 포기의 L12 = 포기 문구만' }),
  T('13b3', 'C-13', 22, 4.25, [0, 5, 3], ['13a', 'C-06', 'C-09'], { title: '공유, 입문, 설정, 재생 계산',
    files: ['share', 'tutorial', 'settings', 'replay'].map((x) => `src/game/${x}.ts`), tfiles: ['tests/game/t13b3/**'],
    tests: ['병합 #5', '병합 #6', '공백-a', '공백-g', '공백-n', '공백-z'], req: ['FR-04', 'FR-10', 'FR-15', 'FR-19'],
    cmd: 'game', done: '시험 실패 0<br>공유 줄의 ◆ 수 ≤ fw − 1, 줄당 ≤ 28자<br>n < K 포기 뒤 = ◇ K개 (잠정 OI-145)<br>정답 재생 500, 800 ms, 다시 보기 400, 600 ms' }),
  T('13c1', 'C-13', 22, 6.5, [0, 23, 4], ['13a', '13b3', 'C-18a', 'C-18c'], { title: '연쇄 세션, 날짜, 뒤로 가기, 조립',
    files: ['index', 'chain-session', 'daily', 'back', 'online'].map((x) => `src/game/${x}.ts`), tfiles: ['tests/game/t13c1/**'],
    tests: ['ST6', ...r('병합 #', 1, 4), '공백-c', '공백-h', '공백-x', '공백-aa', '공백-ab'], req: ['FR-08', 'FR-16', 'FR-17', 'FR-20', 'FR-23', 'FR-25', 'FR-26', 'FR-27'],
    cmd: 'game', done: '시험 실패 0<br>`?arm=chain` 외 진입 0 (잠정 DX-35)<br>연쇄 세션의 덧칠 저장 키 읽기와 쓰기 0<br>회차 2027-03-10 = #69<br>끊긴 스트릭의 화면 값 0, 저장 값 변경 0' }),
  T('13c2', 'C-13', 23, 4, [0, 1, 1], ['13a', 'C-18b'], { title: '오프라인 띠, 오늘 완료, 브라우저 사건',
    files: [...layer('notice', 'daily-done'), 'src/ports/input/env-events.ts', 'src/shell/styles/22-notice.css'], tfiles: ['tests/game/t13c2/**'],
    tests: ['공백-aa', '공백-ab'], req: ['FR-16', 'FR-17', 'FR-25'],
    cmd: 'game', done: '시험 실패 0<br>L17 = 세션당 1회, L19 의 버튼 2개<br>뒤로 가기 1회 = 사건 1개' }),
  T('13d', 'C-13', 23, 1.5, [0, 2, 3], ['13b1', '13b2', '13b3', '13c1', '13c2', 'C-18b'], { title: '셸 조립과 통합 관찰',
    files: ['src/main.ts'], tfiles: ['tests/game/t13d/**'],
    tests: ['SH1', '공백-w', '공백-ac', '공백-af'], req: ['FR-17', 'FR-24', 'NFR-02', 'NFR-12'],
    cmd: 'game', done: '시험(game) 전체 실패 0<br>완료 관찰 7개 (5.3)를 25팀이 예 또는 아니오로 기록<br>네트워크를 끊고 1판 완성, 요청 0건, CSP 위반 0' }),
  T('C-14', 'C-14', 25, 8.5, [0, 0, 0], ['13d', 'C-20', 'C-05a r2'], { ext: ['O-08 (보안 승인 기록이 있을 때만: C-11 → O-08 → C-14)'], title: '회귀와 화면 시험',
    files: ['tests/visual/**', 'tests/vectors/overpaint/v1/cross.json', 'tests/vectors/overpaint/v1/make-cross.mjs'], tfiles: [],
    tests: ['V-a', 'V-b', 'V-c', '교차 벡터', '공백-r', '공백-ae', '80건 확인', '전체 회귀'], req: ['FR-29', 'NFR-05', 'NFR-06', 'NFR-07', 'NFR-08', 'NFR-09'],
    cmd: '**', done: 'C-20 까지 든 빌드의 B1 ~ B9 값 기록, 중단 0<br>전체 시험 (C-17 이 미리 쓴 시험 제외, 1.4) 실패 0, 벡터 불일치 0<br>화면 6종의 통합 빌드 측정 통과<br>V-c 통과. 건너뜀 = 당일 메인 보고, 동결은 메인 결정 뒤<br>기존 시험 80건의 실행 목록 있음' }),
  T('C-15', 'C-15', 25, 3, [0, 0, 0], ['13d', 'C-20', 'C-05a r2'], { title: '성능 실측',
    files: ['docs/71_build/test/perf-c15.md', 'tests/perf/c15/**'], tfiles: [],
    tests: ['B1', 'B2', 'B3', 'B4', '공백-ag'], req: ['NFR-01', 'NFR-04'],
    cmd: 'perf', done: 'gzip ≤ 100 KB, 비압축 ≤ 1 MB<br>대상 = C-20 까지 든 통합 빌드<br>NFR-04 의 5항목을 3회 중앙값으로 판정<br>첫 상호작용: mock 지연 0초와 3초 각각 3회 중앙값 ≤ 5초<br>못 잰 항목 = 미충족 보고' }),
  T('C-16', 'C-16', 8, 4, [0, 1, 0], ['C-04a', 'C-06b'], { title: '판 손 검수',
    files: ['docs/80_gameplay/results/c16-hand-check.md'], tfiles: ['tests/pack/c16/**'],
    tests: ['팩 V8'], req: ['FR-06', 'FR-07', 'FR-09', 'NFR-09'],
    cmd: 'pack', done: '확인용 빌드 2 (C-06b)에서 44판을 손으로 풂<br>검수표 44행의 8칸 (5.3) 빈칸 0, 미처리 문제 0<br>"지루함 예"나 "막힌 곳"이 있는 판마다 조치 칸에 유지 이유, 교체, 메인 보고 중 하나 (5.3)<br>V8 통과' }),
  T('C-17', 'C-17', 24, 2, [0, 1, 1], ['C-14', 'C-15', 'C-16', 'C-18a', 'C-18b', 'C-18c', 'C-20', 'C-09 r2b', 'O-07'], { ext: ['동결 선행 기록 8행'], title: 'G2 동결 빌드',
    files: ['dist/**', 'release/g2/**'], tfiles: ['tests/release/c17/**'],
    tests: ['재현 해시', ...r('점검 R', 1, 10), '공백-e', '공백-f'], req: ['FR-14', 'FR-20', 'FR-28', 'NFR-01', 'NFR-02', 'NFR-08', 'NFR-09', 'NFR-10', 'NFR-12', 'NFR-13', 'CON-04', 'CON-05', 'GATE-G2'],
    cmd: 'release', done: '빌드 2회 해시 동일, `SHA256SUMS` 와 `SOURCE-SHA256SUMS` 전 행 일치<br>빌드 기록의 시험 = 기본 범위 전부 실행, 건너뜀 0 (명세 3.1)<br>점검 R1~R10 통과 (R10 = 검수팀)<br>동결 선행 기록 8행 있음<br>보안 승인 없음 = "포털 제출용 아님" mock 고정본만' }),
  T('C-18a', 'C-18', 22, 4.8, [0, 17, 1], ['C-02', 'C-04a', 'C-04b', ...C05], { title: '연쇄 규칙, 화면 계산, 문구',
    files: ['src/core/rules/chain/**', 'src/game/view-chain/**', 'src/core/i18n/chain/**'], tfiles: ['tests/chain/c18a/**'],
    tests: [...r('CH', 1, 4), 'CH6', '병합 #4b', '공백-x'], req: ['FR-20', 'FR-26', 'FR-27', 'NFR-06', 'EXP-02'],
    cmd: 'chain', done: '시험 실패 0<br>판 1, 4, 6 의 정답 칸과 파동 = 자극물<br>파동, 성공, 소리의 시간표 = 명세 4.11 의 값<br>칸 51.8 px (360폭), 68.5 px (460폭 이상)<br>문구 12키와 공통 문구 (명세 4.11) 전부 ko = en = 자극물 한글 원문' }),
  T('C-18b', 'C-18', 23, 2.25, [0, 2, 0], ['C-02', 'C-04a', 'C-04b', ...C05], { title: '연쇄 결과 화면',
    files: [...layer('chain'), 'src/shell/styles/40-chain.css'], tfiles: ['tests/chain/c18b/**'],
    tests: ['공백-x'], req: ['FR-26', 'FR-27', 'NFR-06'],
    cmd: 'chain', done: '시험 실패 0<br>색 = 자극물의 색 값, 안B 색 사용 0<br>L20 에 공유와 광고 버튼 0' }),
  T('C-18c', 'C-18', 24, 1.5, [0, 1, 0], ['C-02', 'C-04a', 'C-04b', ...C05, 'C-18a'], { title: '연쇄 출하 팩',
    files: ['src/packs/chain.json', 'src/packs/chain.lock'], tfiles: ['tests/chain/c18c/**'],
    tests: ['CH5', '팩 V5'], req: ['FR-26', 'FR-27'],
    cmd: 'chain', done: '시험 실패 0<br>연쇄 팩 6판 스키마 통과, 시험 자료와 판 내용 같음<br>해시 대조 (팩 V5) 통과' }),
  T('C-20', 'C-20', 23, 4, [0, 4, 0], [...C05, 'C-09', 'C-09 r2a', '13b1', '13b2', '13c2'], { ext: ['4, 5부서 자산 2027-02-15 (02-16 까지 받음 = 흡수, 02-17 이후 = 당일 보고하고 현행 토큰과 문구로 진행, OI-067)'], title: '최종 화면과 자산',
    files: ['src/shell/styles/30-final.css'], tfiles: ['tests/render/c20/**', 'tests/render/thumb.html'],
    tests: ['V-a', 'V-b', '문구 키'], req: ['FR-11', 'FR-14', 'FR-17', 'FR-20', 'FR-28', 'NFR-05', 'NFR-06', 'NFR-10'],
    cmd: 'render', done: '시험 실패 0<br>토큰 값과 토큰 문서 9장의 차이 0<br>미반영 문구 키 0 (이름 값은 제외)<br>실제 층 전부에 최종 모양을 입혀 360폭 ko, en 넘침 0<br>V-a, V-b 차이가 의도한 변경뿐임을 기록<br>썸네일 촬영용 화면 `thumb.html` 이 열리고 촬영 영역 = 정사각 628 × 628 px 이상' }),
];

// 조건부 작업: 기본 일정에 넣지 않음
export const COND = [
  T('C-11', 'C-11', 24, 6, [0, 18, 1], ['C-10'], { ext: ['O-01 (사용자 보안 승인)'], title: 'Poki 어댑터',
    files: ['src/ports/portal/poki.ts'], tfiles: ['tests/portal/c11/**'],
    tests: [...r('M', 1, 18), 'B5', '공백-af'], req: ['FR-22', 'FR-23', 'FR-24', 'NFR-02', 'NFR-12', 'NFR-13', 'CON-06'],
    cmd: 'portal', done: '시험을 mock 과 poki 로 각각 실행해 실패 0<br>외부 주소 수 = 3N + P (N 1, 잠정 P 0 → 3, DX-18)<br>O-08 의 판별 3값 기록' }),
  T('C-12', 'C-12', 24, 8, [0, 19, 0], ['C-10'], { ext: ['Poki 거절', '메인의 G3 결정', '새 출처의 사용자 승인'], title: 'CG, GD 어댑터',
    files: ['src/ports/portal/cg.ts', 'src/ports/portal/gd.ts'], tfiles: ['tests/portal/c12/**'],
    tests: [...r('M', 1, 18), 'B5'], req: ['FR-22', 'FR-23', 'NFR-02', 'CON-06', 'GATE-G3'],
    cmd: 'portal', done: '전 어댑터 시험 실패 0<br>외부 주소 수 = 3N + P' }),
  T('C-19', 'C-19', 24, 2, [0, 1, 0], ['C-12'], { ext: ['3팀의 재신청 답 (U-22)'], title: 'CG, GD 포함 재동결',
    files: ['dist-g3/**', 'release/g3/**'], tfiles: ['tests/release/c19/**'],
    tests: ['전체 회귀', '재현 해시', ...r('점검 R', 1, 10)], req: ['NFR-08', 'NFR-09', 'CON-05', 'GATE-G3'],
    cmd: 'release', done: 'C-17 과 같은 검사 통과<br>G2 동결 빌드의 해시 변화 0' }),
  T('C-21a', 'C-21', 23, 3, [0, 5, 1], ['C-18a', 'C-18b', 'C-18c', '13d', 'C-10'], { ext: ['메인의 분리 기록'], title: '대조군 시작 파일',
    files: ['src/main-chain.ts'], tfiles: ['tests/chain/c21a/**'],
    tests: [...r('CH', 1, 6), 'ST6', ...r('병합 #', 1, 4), '병합 #4b', '공백-x'], req: ['FR-20', 'FR-26', 'FR-27', 'EXP-02'],
    cmd: 'chain', done: '시험 실패 0<br>자극물과 입력, 안내, 연출, 색, 문구 차이 0 (예외 3종과 명세 4.11 의 차이 목록 4가지 제외: 옛 파동과 소리, 늦은 실패 카드, 늦은 성공 카드, 늦은 자동 재시작. 세부 = 6부서 0.2판 2.4)<br>덧칠 저장 키 읽기와 쓰기 0' }),
  T('C-21b', 'C-21', 24, 5, [0, 1, 0], ['C-21a'], { ext: ['메인의 분리 기록'], title: '대조군 별도 빌드',
    files: ['dist-chain/**', 'release/chain/**'], tfiles: ['tests/release/c21b/**'],
    tests: ['재현 해시'], req: ['NFR-08', 'CON-04'],
    cmd: 'release', done: '빌드 2회 해시 동일, 원격 요청 0<br>"포털 제출용 아님" 표기<br>G2 동결 빌드 파일 변화 0' }),
];

// 재개 작업: 끝난 작업의 주인이 자기 파일을 다시 고침. 시간 = 21팀 [추정]. base = 기본 일정에 넣음, 나머지는 일이 생길 때만
// tfiles = 새로 쓰는 시험의 폴더 (중복 검사 대상), fresh = 새 시험의 내용, tests = 다른 폴더의 시험, 재실행만
export const REOPEN = [
  T('C-09 r2a', 'C-09', 22, 1, [0, 2, 0], ['C-09'], { base: true, title: '자산 문구 반영', what: '`ko.ts`, `en.ts`: 4, 5부서 자산과 함께 바뀐 문구', when: '자산 수령 (기한 02-15) 다음 작업일, C-20 구현 전. 02-17 에도 없으면 당일 보고하고 현행 문구로 진행 (9.3)', tfiles: ['tests/i18n/c09-r2a/**'], fresh: '바뀐 문구의 값, 미반영 키 0', tests: ['N2', '공백-f'] }),
  T('C-09 r2b', 'C-09', 22, 0.5, [0, 1, 0], ['C-09 r2a'], { base: true, title: '확정 이름과 처리방침 문안', what: '`name.ts`, 문구 표의 처리방침 칸', when: '이름 확정 (02-18 [제안], 한계 03-02) 다음 작업일', tfiles: ['tests/i18n/c09-r2b/**'], fresh: '확정 이름과 처리방침 문안의 값', tests: ['N1~N4', '공백-f', '공백-e', 'V-a', 'V-b', 'V-c', '360폭 스크롤'] }),
  T('C-05a r2', 'C-05', 25, 1.5, [0, 0, 0], ['C-20'], { base: true, title: 'V-a, V-b 기준 갱신', what: '`tests/render/c05a/` 의 기준 기록', when: 'C-20 뒤', tfiles: [], fresh: '새 시험 0', tests: ['V-a', 'V-b'] }),
  T('C-05b r2', 'C-05', 23, 1, [0, 1, 0], ['C-05b'], { title: '최종 기호', what: '`symbols.ts`', when: '받은 기호가 지금과 다를 때, C-20 구현 전', tfiles: ['tests/render/c05b-r2/**'], fresh: '새 기호의 모양', tests: ['공백-s', 'V-a', 'V-b'] }),
  T('C-03 r2', 'C-03', 24, 1, [0, 1, 0], ['C-16'], { title: '문제 판 교체', what: '`tools/gen/` 의 시드나 제외 목록', when: 'C-16 에서 문제 판이 나올 때', tfiles: ['tests/gen/c03-r2/**'], fresh: '뺀 판이 다시 나오지 않음', tests: ['P1~P12', 'P14'] }),
  T('C-04a r2', 'C-04', 24, 0.5, [0, 1, 0], ['C-03 r2'], { title: '팩 다시 만들기', what: '팩 파일, `packs.lock`, `fw-check.json`', when: 'C-03 r2 뒤', tfiles: ['tests/pack/c04a-r2/**'], fresh: '바뀐 판이 요청 목록과 같음', tests: ['팩 V1~V7', '팩 V9', '팩 V10', '공백-k', '공백-m'] }),
  T('C-16 r2', 'C-16', 8, 0.5, [0, 1, 0], ['C-04a r2'], { title: '바꾼 판의 손 검수', what: '검수표의 바꾼 판 행', when: 'C-04a r2 뒤. 바꾼 판만 다시 풂', tfiles: ['tests/pack/c16-r2/**'], fresh: '바꾼 판의 새 행이 있음', tests: ['팩 V8'] }),
];

// 진행 상태: 작업이 움직일 때 여기만 고치고 plan.mjs, render-board.mjs 를 실행. 없는 작업 = 대기
// 예: 'C-01a': { state: '완료', h: { T: 4.2, D: 5, R: 1.5, F: 0.5 }, end: '02-02' }
// 예: 'C-06': { state: '구현', late: 1 }   뒤에 밀린 13b1, 13b2, 13b3, 13d 에는 late 를 적지 않음 (계산이 밀어 줌)
// state = STATES 중 하나, h = 실측 (시험, 구현, 리뷰, 수정), end = 실제 종료일 (완료면 필수, 계산이 이 날로 고정)
// late = 그 작업 때문에 계획 종료일보다 늦는 작업일의 합 (날마다 더하는 값이 아님. 하루 더 늦으면 1 을 2 로 고침). 선행 때문에 밀린 날 = 0. 완료한 작업의 late 는 쓰지 않음
// ASOF = 상태를 적은 작업일 (저녁), 예 '02-05'. STATUS 가 비어 있지 않으면 필수
export const STATES = ['대기', '시험 작성', '구현', '리뷰', '통합', '완료'];
// START = 실제 착수일 (O-03 을 받은 작업일). 기준 일정, 남은 일정, 배율 계산, K4(a) 검사일에 모두 들어감. 늦어지면 이 값부터 고침
export const START = '02-01';
export const ASOF = null;
export const STATUS = {};

// 병렬 묶음과 직렬 구간
export const BUNDLES = [
  ['묶음 1', C01],
  ['묶음 2', ['C-02', 'C-07', 'C-08a', 'C-08b', 'C-10']],
  ['묶음 3', ['C-03', 'C-04b', 'C-05a', 'C-05b']],
  ['직렬 1', ['C-04a'], '팩은 생성기와 로더가 모두 끝나야 만들 수 있음'],
  ['직렬 2', ['C-06b'], '재료 5작업 (C-04a, C-06, C-07, C-08a, C-09)이 모두 끝나야 묶을 수 있음'],
  ['묶음 4', ['C-06', 'C-09', 'C-18a', 'C-18b']],
  ['묶음 5', ['13a', 'C-18c', 'C-16']], // C-16 은 C-06b 뒤
  ['묶음 6', ['13b1', '13b2', '13b3', '13c2']],
  ['직렬 3', ['13c1'], '공유 계산 (13b3)과 연쇄 규칙 (C-18a)을 한 파일에서 조립'],
  ['직렬 4', ['13d'], '모든 층과 게임 조립이 끝나야 셸에서 연결 가능'],
  ['직렬 5', ['C-20'], '실제 층 (13b1, 13b2, 13c2)이 모두 있어야 최종 화면을 확인할 수 있음'],
  ['직렬 6', ['C-15'], 'C-20 까지 든 빌드로 C-14 보다 먼저 측정. 25팀 시험 담당 1 (C-14 = 시험 담당 2, D23-1)'],
  ['직렬 7', ['C-14'], '전체 회귀는 통합 빌드 1개에서 실행. 25팀 시험 담당 2. C-15 의 측정 기록을 읽기만 함'],
  ['직렬 8', ['C-17'], '소유자 동결 지시 O-07 뒤에만 가능'],
];

// 팀 경로 = .claude/rules/team-22 ~ team-25. REQUESTED = 아직 규칙에 없어 인사팀에 요청할 경로 (BR-1, BR-2 는 D22-4 로 승인, 규칙에 등록됨)
export const PATHS = {
  22: ['src/core/', 'src/game/'],
  23: ['src/ports/render/', 'src/ports/input/', 'src/ports/audio/', 'src/ports/clock/', 'src/ports/save/', 'src/shell/', 'src/main'],
  24: ['tools/', 'scripts/', 'src/ports/portal/', 'src/packs/', 'package.json', 'dist/', 'dist-g3/', 'dist-chain/', 'release/'], 25: ['tests/', 'docs/71_build/test/', 'docs/71_build/review/'], 8: ['docs/80_gameplay/'],
};
export const REQUESTED = {};

// 같은 사람이나 자리를 다툴 때의 우선순위 (앞이 먼저). order-search.mjs 44 2600 all 로 찾은 값 (6부서 답을 넣기 전의 시간). 답을 넣고 18번, 검수 4회차 반영 뒤 7번 다시 찾았으나 더 이른 종료가 없어 유지
export const ORDER = ["C-16 r2","C-15","O-08","13d","13b3","13a","C-07","C-03 r2","13b2","13b1","C-09 r2a","C-17","C-05b","C-18a","C-06b","C-05b r2","C-04b","13c2","C-14","C-18b","13c1","C-20","C-09","C-01c","C-02","C-08a","C-10","C-05a r2","C-06","C-05a","C-04a","C-04a r2","C-11","C-18c","C-01a","C-01b","C-09 r2b","C-03","C-08b","C-16"];
// 3회차 재작업 중에 찾은 순서 (더한 단언을 넣기 전의 시간에서 03-10). 다시 짤 때의 후보
export const ORDER_R4A = ["C-15","C-18a","13b1","C-18b","13a","C-02","C-17","13b3","C-07","C-08b","13b2","C-05b r2","C-08a","C-05a","C-01b","C-05a r2","C-01c","C-20","C-09","C-18c","C-06","C-14","13c2","C-01a","C-10","C-09 r2a","13c1","O-08","C-03 r2","C-05b","C-03","C-11","C-04b","C-16","13d","C-04a","C-04a r2","C-09 r2b","C-16 r2","C-06b"];
// 3회차 재작업에서 더한 단언 수. 건당 0.25 h 가 위 n 에 들어 있음. 연쇄 그림과 성공 움직임의 구현 0.5 h 는 C-18a, C-18b 의 D 에 들어 있음
export const ADDED = { 'C-05a': 2, 'C-05b': 1, 'C-07': 1, 'C-08a': 2, 'C-09': 3, '13a': 3, '13b2': 1, '13b3': 1, '13c1': 1, '13d': 1, 'C-18a': 3, 'C-18b': 1 };
// 6부서 답 (interface-answers.md)의 "바꿈"으로 더한 단언 수와 구현 h [추정]. 위 n 과 D 에 들어 있음
export const ANSWERED = { 'C-05a': [4, 0.25], 'C-05b': [3, 0.5], 'C-07': [1, 0.25], 'C-08a': [2, 0.25], 'C-09': [1, 0], '13a': [5, 0.25], '13b1': [1, 0], '13b3': [2, 0.25], '13c1': [5, 0.5], 'C-18a': [3, 0.25] };
// 검수 4회차 요청으로 더한 단언 수와 구현 h [추정]. 위 n 과 D 에 들어 있음
export const ROUND4 = { 'C-05b': [1, 0], 'C-07': [1, 0], 'C-08a': [1, 0], '13a': [5, 0.25], '13b1': [1, 0], '13c1': [7, 0.5] };
// D23 뒤 6부서 0.2판 (T32, T17, Q5)과 5부서 답 (Q2, Q8, Q11), Q10 닫힘으로 더한 단언 수와 구현 h [추정]. 위 n 과 D 에 들어 있음 (배정표 4.2)
export const D23ADD = { 'C-07': [1, 0], 'C-09': [3, 0.25], '13a': [1, 0], '13b2': [1, 0], '13c1': [3, 0], 'C-18b': [1, 0] };
// 열린 질문 (명세 5.2): files = 답에 따라 바뀔 파일, use = 그 답을 쓰는 작업, br = 요청 번호. gate-check.mjs 가 파일의 주인을 찾아 관문, 명세, 요청의 날짜와 대조
// 2026-12-09 에 모두 닫힘: Q2, Q8, Q11 = 5부서 답 (UX-OQ-01), Q10 = D23-6, Q12 = 6부서 0.2판. 새 질문이 생기면 아래 형식으로 다시 적음
// 예: Q2: { files: ['src/core/i18n/ko.ts', 'src/core/i18n/en.ts'], use: ['13a', '13b2'], br: 'BR-21' }
export const QUESTIONS = {};
export const CLOSED = { Q2: 'UX-OQ-01 2장', Q8: 'UX-OQ-01 3장', Q10: 'D23-6', Q11: 'UX-OQ-01 4장', Q12: 'EN-IF-01 0.2판 2.3 ~ 2.5' };
// 25팀 시험 담당 2명 (D23-1). 작업마다 1명만 맡음: 시험 작성, 통합, 25팀 작업 (C-06b, C-14, C-15, C-05a r2)을 그 담당이 함
// 작업마다 시험 폴더가 따로라 (출력 1 의 파일 중복 0) 두 담당이 같은 파일을 쓰지 않음. 나눈 방법 = tester-search.mjs 의 출력
export const TESTERS = 2;
export const TESTER = {"C-01a": 2, "C-01b": 1, "C-01c": 2, "C-02": 1, "C-03": 1, "C-04a": 1, "C-04b": 1, "C-05a": 2, "C-05b": 2, "C-06": 2, "C-06b": 2, "C-07": 1, "C-08a": 2, "C-08b": 2, "C-09": 1, "C-10": 2, "13a": 2, "13b1": 1, "13b2": 1, "13b3": 2, "13c1": 2, "13c2": 2, "13d": 1, "C-14": 2, "C-15": 1, "C-16": 2, "C-17": 2, "C-18a": 2, "C-18b": 2, "C-18c": 2, "C-20": 1, "C-09 r2a": 1, "C-09 r2b": 1, "C-05a r2": 2, "C-05b r2": 2, "C-03 r2": 1, "C-04a r2": 1, "C-16 r2": 2, "C-11": 1, "C-12": 1, "C-19": 1, "C-21a": 1, "C-21b": 1};
// 검수 3회차 때의 순서. 다시 짤 때의 후보와 순서 찾기의 출발점
export const ORDER_R3 = ["C-02","C-08b","C-01b","C-04a r2","C-07","C-09","13c2","C-04a","13a","13b2","C-10","C-05a","C-15","C-20","C-18c","13b3","13b1","C-16","C-17","C-16 r2","C-01c","13c1","C-09 r2a","13d","C-11","C-04b","C-05b r2","C-01a","C-03 r2","C-05b","C-18b","C-14","C-03","C-06","C-18a","C-08a","C-09 r2b"];
// 검수 2회차 전의 순서. 출력 9 의 비교에만 사용
export const ORDER_R1 = ['13b3', 'C-18b', 'C-15', 'C-04b', 'C-01b', 'C-01a', '13c2', 'C-14', 'C-20', 'C-09', 'C-09 r2b', '13b2', 'C-08b', 'C-18a', 'C-01c', 'C-18c', 'C-02', '13b1', 'C-17', 'C-07', 'C-10', 'C-05a', 'C-16', '13d', 'C-05b', 'C-04a', 'C-08a', '13a', '13c1', 'C-03', 'C-06', 'C-11', 'C-09 r2a'];
// 순서 찾기의 출발점 (늘린 시간 3 h 를 넣기 전에 찾은 순서)
export const ORDER_R2 = ["C-02","C-08b","C-17","C-18b","13a","C-15","C-01b","C-07","C-05b r2","C-10","C-04a","13c2","C-05a","C-18a","C-01c","13b2","C-20","C-18c","13b3","13b1","C-09","C-08a","C-16","C-04a r2","C-05b","13c1","C-09 r2a","13d","C-11","C-14","C-01a","C-03","C-06","C-03 r2","C-09 r2b","C-16 r2","C-04b"];
// 시드 11, 22, 33 을 ORDER_R1 에서 시작해 찾은 순서. 종료일은 같지만 C-07 이 02-16 으로 늦어 채택하지 않고, 일이 늦었을 때 다시 짤 후보로만 씀
export const ORDER_ALT = ["C-04a","C-08a","C-02","C-16 r2","C-08b","C-09","C-01b","C-20","13c2","13b2","C-18c","C-04a r2","C-05a","13a","13b3","C-10","13b1","C-16","C-01c","C-04b","13c1","C-15","C-09 r2a","C-05b","C-03","C-18b","13d","C-17","C-14","C-06","C-03 r2","C-11","C-05b r2","C-09 r2b","C-18a","C-07","C-01a"];
