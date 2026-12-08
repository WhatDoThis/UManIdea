# key | screen | type | ko | en | note
# type: T 제목(20px 굵게, 328px) / B 본문(16px, 328px) / L 라벨(14px, 160px) / BTN 반폭 버튼(16px, 136px) / BTNF 전폭 버튼(16px, 296px) / A 화면 비표시(aria)
ROWS = r"""
load_title|S01|T|덧칠 순서+|Tint Order+|게임명 가칭, 3팀 결정 4 판정 전
load_status|S01|B|오늘 판을 준비하고 있어요|Getting today's board ready|-
load_progress_aria|S01|A|불러오는 중 {p}%|Loading {p}%|진행 막대 aria-valuetext
load_start|S01|BTNF|시작하기|Start|첫 입력 = 소리 잠금 해제
intro_peel_title|S02|T|겹 벗기기|Peel the layers|입문 1~3판
intro_peel_step|S02|B|맨 위 방울을 눌러 벗기세요|Tap the top drop to peel it|-
intro_peel_tip_top|S02|B|십자가 온전히 보이는 색이 맨 위예요|A color with a full cross is on top|-
intro_peel_tip_edge|S02|B|가장자리 십자는 잘려 보여요|Crosses at the edge look cut off|-
intro_peel_locked|S02|B|이 방울 위에 다른 방울이 있어요. 맨 위부터 벗기세요|Another drop is on top. Peel from the top|오류: 원인+해결
intro_peel_done|S02|B|다 벗겼어요. 벗긴 순서를 거꾸로 칠하세요|All peeled. Paint in reverse peel order|-
intro_paint_cta|S02|BTNF|이 무늬 칠하기|Paint this pattern|-
intro_paint_title|S02|T|다시 칠하기|Paint it back|-
intro_paint_step|S02|B|칩을 고르고 칸을 누르면 방울이 떨어져요|Pick a chip, then tap a cell to drop it|-
rule_cross|S02·S04|B|방울은 십자 모양으로 번져요|Drops spread in a cross|G4 첫 판 3줄 안내 1
rule_cover|S02·S04|B|나중 방울이 먼저 방울을 덮어요|Later drops cover earlier ones|G4 첫 판 3줄 안내 2
rule_goal|S02·S04|B|목표판과 같은 무늬를 만드세요|Make your board match the target|G4 첫 판 3줄 안내 3
intro_matchbar|S02|L|같은 칸 {m}/{t}|Matching: {m}/{t}|입문 한정, 최종 일치만 갱신 (G12)
intro_progress_aria|S02|A|입문 3판 중 {i}번째|Tutorial board {i} of 3|-
intro_skip|S02|BTN|입문 건너뛰기|Skip tutorial|-
intro_done|S02|B|입문을 마쳤어요. 오늘 판이 열렸어요|Tutorial done. Today's board is open|-
map_title|S03|T|진행 지도|Progress map|-
map_today|S03|L|오늘|Today|-
map_node_locked|S03|L|잠김|Locked|노드 상태 1/5
map_node_open|S03|L|열림|Open|노드 상태 2/5
map_node_playing|S03|L|진행 중|In progress|노드 상태 3/5
map_node_done|S03|L|완성|Done|노드 상태 4/5
map_node_missed|S03|L|놓침|Missed|노드 상태 5/5
map_node_intro|S03|L|입문|Tutorial|-
map_streak|S03|L|연속 {d}일|{d}-day streak|복수형 불필요 형식
map_streak_start|S03|B|오늘 판을 끝내면 연속 기록이 시작돼요|Finish today's board to start a streak|스트릭 0
map_streak_broken|S03|B|연속 기록이 끊겼어요. 오늘 판을 끝내면 1일부터 다시 쌓여요|Your streak ended. Finish today's board to start again at 1|끊김 안내 (원인+해결)
map_play_today|S03|BTNF|오늘 판 하기|Play today's board|-
map_continue|S03|BTNF|이어서 하기|Continue|진행 중 노드
map_missed_play|S03|B|놓친 날 판은 연습으로 할 수 있어요|Play a missed day as practice|놓친 날 규칙 = 01 담당 [미확인]
map_next_open|S03|B|다음 판은 자정에 열려요|The next board opens at midnight|기기 시간 기준 [미확인]
map_node_aria|S03|A|{date} 판, {state}|{date} board, {state}|별 저장 안 함(명세 3.5) → 별 생략
map_settings_aria|S03|A|설정 열기|Open settings|톱니 아이콘 버튼
play_target_label|S04|L|목표판|Target|B2 4중 분리 라벨
play_mine_label|S04|L|내 판|Your board|B2 4중 분리 라벨
play_target_zoom|S04|BTN|목표판 크게|Enlarge target|G5
play_target_shrink|S04|BTN|목표판 작게|Shrink target|G5
play_spare|S04|L|여분 잉크 {s}개|Spare ink: {s}|-
play_spare_inf|S04|L|여분 잉크 무제한|Spare ink: unlimited|연습 판
play_day_rule|S04|B|오늘 판: 여분 잉크 {s}개, 되감기 1번에 1개|Today: spare ink {s}, 1 per rewind|G8 ("금 사양" 대체)
play_drops_left|S04|L|남은 방울 {r}개|Drops left: {r}|-
play_attempt|S04|L|{i}번째 시도|Try {i}|-
play_resume|S04|B|지난번 하던 곳부터 이어서 해요|Picking up where you left off|-
play_practice_note|S04|B|연습 판이라 여분 잉크가 줄지 않아요|Practice board: spare ink never runs out|-
play_chip_picked|S04|B|{sym} 칩을 골랐어요. 칸을 눌렀다 떼세요|{sym} chip picked. Press and release a cell|-
play_drop_cancel_tip|S04|B|칸 밖에서 떼면 취소돼요|Release outside the board to cancel|오탭 대책 안내
play_rewind_preview|S04|B|{k}번째 방울부터 {m}개를 칩으로 돌려요|Rewind from drop {k}. Chips back: {m}|G3 1탭 미리 보기, 판 바로 위 표시
play_rewind_hint|S04|B|한 번 더 누르면 되감겨요 · 여분 잉크 {a} → {b}|Tap again to rewind · Spare ink {a} → {b}|G3, 화면 안 고정
play_rewind_btn|S04|BTN|되감기|Rewind|G3 판 위 확정 버튼
play_cancel_btn|S04|BTN|취소|Cancel|-
play_rewind_done|S04|B|되감았어요. 칩 {m}개가 돌아왔어요|Rewound. Chips back: {m}|-
play_used_chip_tap|S04|B|이 칩의 방울부터 되감으려면 한 번 더 누르세요|Tap again to rewind from this chip's drop|G7 쓴 칩 탭 = 되감기 예고
play_hint_btn|S04|BTN|힌트 보기|Show hint|명세 "근거 보기" → 용어 통일 제안
play_hint_btn_used|S04|BTN|힌트 씀|Hint used|-
play_hint_line|S04|B|표시된 칸을 보세요. {rule}|Look at the marked cell. {rule}|움직임 줄이기 때 깜박임 없음 → '깜박이는' 미사용
hint_rule_shape|S04|B|모양: 십자가 그 색 칸을 모두 덮어요|Shape: the cross covers every cell of that color|{rule} 값 1
hint_rule_blank|S04|B|빈칸: 십자가 빈칸에 닿으면 안 돼요|Blank: the cross can't touch a blank cell|{rule} 값 2
hint_rule_taken|S04|B|점유: 다른 방울 자리에는 못 놓아요|Taken: another drop already owns this spot|{rule} 값 3
hint_rule_order|S04|B|순서: 십자 안의 다른 색은 나중 방울이에요|Order: other colors in the cross came later|{rule} 값 4
play_mismatch_head|S04|B|다른 칸 {n}개 · 갈린 곳: {k}번째 방울|Different cells: {n} · Split at: drop {k}|여분 ≥ 1, n = K 판정 뒤
play_mismatch_action|S04|B|방울 표식을 눌러 되감으세요. 앞 방울도 살펴보세요|Tap a drop mark to rewind. Check earlier drops too|23.5% 대응
play_legend_title|S04|L|불일치 표시|Mismatch marks|범례
play_legend_x|S04|L|× 비어야 할 칸|× should be blank|-
play_legend_o|S04|L|○ 칠해야 할 칸|○ should be colored|-
play_legend_d|S04|L|△ 색이 다른 칸|△ wrong color|-
play_giveup|S04|BTN|포기하기|Give up|-
play_giveup_confirm|S04|B|이 판을 끝낼까요? 실패로 기록돼요|End this board? It's recorded as not cleared|-
play_giveup_yes|S04|BTN|끝내기|End board|-
fail_title|S05|T|여분 잉크를 다 썼어요|You're out of spare ink|"실패" 단어 제목 미사용
fail_summary|S05|B|다른 칸 {n}개 · 갈린 곳: {k}번째 방울|Different cells: {n} · Split at: drop {k}|05 #6 형식
fail_earlier|S05|B|갈린 곳보다 앞 방울도 살펴보세요|Check drops before the split too|23.5% 대응
fail_retry|S05|BTN|재도전|Try again|-
fail_retry_note|S05|L|여분 잉크 {S}개로 처음부터|Restart with {S} spare ink|-
fail_last|S05|BTN|직전 시도 보기|See last try|-
fail_answer|S05|BTN|정답 보기|Show answer|-
fail_answer_warn|S05|B|정답을 보면 이 판은 '정답 열람'으로 남아요|Viewing the answer marks this board "Answer viewed"|-
replay_answer_title|S12|T|정답 순서|Answer order|S12 신설
replay_mine_title|S12|T|내 덧칠|My drops|S12 신설
replay_step|S12|L|{k}번째 방울|Drop {k}|-
replay_again|S12|BTN|다시 재생|Replay|-
replay_back|S12|BTN|내 판으로|Back to board|-
clear_title|S06|T|판 완성|Board complete|-
clear_rewinds|S06|B|되감기 {u}번 → 별 {stars}개|Rewinds: {u} → Stars: {stars}|명세 3.5 순서 4
clear_star_rule|S06|L|되감기 0번 별 3 · 1번 별 2 · 2번+ 별 1|0 rewinds 3★ · 1 = 2★ · 2+ = 1★|G10, 작은 글씨 1줄
clear_key|S06|B|열쇠 방울: {k}번째 방울 ({sym})|Key drop: drop {k} ({sym})|색 이름 대신 기호 이름
clear_key_last|S06|B|열쇠 방울: 마지막으로 자리가 정해진 방울|Key drop: the last one to find its place|need 0 판
clear_tag_practice|S06·S03|L|연습|Practice|라벨 우선순위 1
clear_tag_answer|S06·S03|L|정답 열람|Answer viewed|라벨 우선순위 2
clear_tag_retry|S06·S03|L|재도전 완료|Cleared on retry|라벨 우선순위 3
clear_tag_hint|S06·S03|L|힌트 사용|Hint used|등급과 병기
clear_grade|S06·S03|L|{g}등급|Grade {g}|별과 중복 → 표시 여부 01·02 결정 [미확인]
clear_streak|S06|B|연속 {d}일째예요|{d}-day streak|-
clear_replay|S06|BTN|덧칠 다시 보기|Replay my drops|-
clear_share|S06|BTN|결과 공유|Share result|-
clear_next|S06|BTNF|다음 판|Next board|하단 12px 고정
clear_map|S06|BTN|지도 보기|View map|-
share_title|S07|T|결과 공유|Share result|-
share_preview|S07|L|미리 보기|Preview|-
share_safe_note|S07|B|정답 순서와 색 위치는 들어가지 않아요|Answer order and color spots stay hidden|비노출 안내
share_copy|S07|BTN|복사하기|Copy|-
share_copied|S07|B|복사했어요. 원하는 곳에 붙여 넣으세요|Copied. Paste it wherever you like|-
share_native|S07|BTN|공유하기|Share|Web Share 지원 기기만
share_close|S07|BTN|닫기|Close|-
set_title|S08|T|설정|Settings|-
set_sound|S08|L|소리|Sound|-
set_on|S08|L|켬|On|-
set_off|S08|L|끔|Off|-
set_motion|S08|L|움직임 줄이기|Reduce motion|-
set_motion_desc|S08|B|완성 때 다시 번지는 연출을 건너뛰어요|Skips the replay animation on clear|소리 유지 (명세 3.5)
set_lang|S08|L|언어|Language|-
set_lang_ko|S08|L|한국어|한국어|자기 언어 표기
set_lang_en|S08|L|English|English|자기 언어 표기
set_storage_note|S08|B|기록은 이 기기에만 저장돼요|Records are saved on this device only|3팀 결정 6
set_reset|S08|BTNF|기록 지우기|Erase records|-
set_reset_q|S08|T|기록을 모두 지울까요?|Erase all records?|-
set_reset_body|S08|B|별·연속 기록·판 기록이 지워지고 되돌릴 수 없어요|Stars, streak and board records are erased for good|-
set_reset_yes|S08|BTN|지우기|Erase|-
set_reset_no|S08|BTN|취소|Cancel|-
set_reset_done|S08|B|기록을 지웠어요. 입문부터 다시 시작해요|Records erased. You'll start from the tutorial|-
set_close|S08|BTN|닫기|Close|-
ad_before|S09|B|광고가 끝나면 다음 판이 열려요|The next board opens after the ad|사전 고지 허용 여부 [미확인]
ad_loading|S09|L|광고 불러오는 중|Loading ad|-
ad_sound_back|S09|B|소리를 다시 켰어요|Sound is back on|광고 중 음소거 해제
ad_fail|S09|B|광고를 불러오지 못해 바로 다음 판으로 가요|The ad didn't load, so the next board opens now|자동 해결
err_save|S10|B|브라우저가 저장을 막아 기록이 남지 않아요. 일반 창에서 여세요|Your browser is blocking saves. Open the game in a normal window|비공개 창·저장 차단
err_save_full|S10|B|저장 공간이 가득 찼어요. 브라우저 저장 공간을 비우세요|Storage is full. Free up browser storage|용량 초과
err_offline|S10|B|인터넷 연결이 끊겼어요. 판은 계속할 수 있어요|You're offline. You can keep playing|-
err_offline_ad|S10|B|연결되면 광고와 다음 판이 이어져요|Ads and the next board resume once you're back online|-
err_load|S10|B|게임 파일을 다 받지 못했어요. 새로고침하세요|Some game files didn't load. Refresh the page|-
err_reload_btn|S10|BTN|새로고침|Refresh|-
err_audio|S10|B|브라우저가 소리를 막았어요. 화면을 한 번 누르세요|Your browser blocked sound. Tap the screen once|자동 재생 정책
err_records_reset|S10|B|판 목록이 바뀌어 이전 기록을 읽지 못했어요. 처음 판부터 시작해요|The board list changed, so old records can't be read. Starting from board 1|자동 처리
err_date_changed|S10|B|날짜가 바뀌었어요. 이 판을 끝내면 새 판이 열려요|The date changed. Finish this board to open the new one|-
err_copy|S10|B|복사하지 못했어요. 아래 글을 길게 눌러 복사하세요|Couldn't copy. Press and hold the text below to copy it|클립보드 차단
err_no_chip|S04|B|칩을 먼저 고르세요. 아래 줄에서 누르면 돼요|Pick a chip first from the row below|-
err_chip_placed|S04|B|이미 놓은 색이에요. 옮기려면 그 방울 표식을 두 번 누르세요|That color is already placed. Tap its drop mark twice to move it|-
err_no_spare|S04|B|여분 잉크가 0개라 되감을 수 없어요. 재도전으로 처음부터 하세요|No spare ink left to rewind. Use Try again to restart|-
err_hint_spent|S04|B|오늘 힌트를 이미 썼어요. 내일 판에서 다시 받아요|You've used today's hint. A new one comes with tomorrow's board|앱 정책 "그날 1회"
err_hint_none|S04|B|지금 상태에선 힌트를 못 찾았어요. 방울을 바꾼 뒤 다시 누르세요|No hint for this board state. Change a drop and tap again|hint() = null, 힌트 차감 없음
err_answer_locked|S04|B|정답은 여분 잉크를 다 쓰거나 포기하면 볼 수 있어요|The answer unlocks when you run out of spare ink or give up|-
err_board_done|S04|B|이미 끝난 판이에요. 다음 판을 누르세요|This board is finished. Tap Next board|-
cb_title|S11|T|연쇄 번짐|Chain Bloom|가칭, Bubble·Blast·Splash 미사용
cb_mode|S11|L|연쇄 번짐 방식|Chain Bloom mode|"대조군" 화면 노출 금지
cb_step|S11|B|빈 칸을 한 번 눌러 먹물을 떨어뜨리세요|Tap an empty cell once to drop ink|-
cb_rule|S11|B|먹물이 닿은 알은 터지며 다음 알로 이어져요|Beads the ink touches burst and set off the next|-
cb_tries|S11|L|남은 시도 {r}번|Tries left: {r}|G15 ●●○ 대체
cb_tap_preview|S11|B|한 번 더 누르면 떨어뜨려요|Tap again to drop|G18 확인 단계
cb_chain|S11|L|연쇄 {c}|Chain: {c}|G19 최종값 굵게
cb_success_first|S11|T|한 번에 성공|Solved on the first try|-
cb_success|S11|T|{i}번째 시도에 성공|Solved on try {i}|G15 성공 시 소모 표시 안 함
cb_wrong|S11|B|알 {r}개에 닿지 못했어요. 점선 테두리 알을 보세요|Beads not reached: {r}. See the dashed ones|G17 흔적 유지
cb_wrong_tip|S11|B|남은 알 둘에 함께 닿는 칸을 찾으세요|Find a cell that reaches both remaining beads|G17 남은 알 기준 예시
cb_not_empty|S11|B|알이 있는 칸이에요. 빈 칸을 누르세요|That cell has a bead. Tap an empty cell|-
cb_out|S11|B|시도를 다 썼어요. 재도전을 누르면 처음부터 해요|You're out of tries. Tap Try again to restart|-
cb_retry|S11|BTN|재도전|Try again|덧칠+ 와 용어 통일 (원 샘플 '다시 하기')
cb_next|S11|BTNF|다음 판|Next board|-
cb_switch|S11|BTN|방식 바꾸기|Switch mode|실험 중 숨김 여부 [미확인]
"""
SAMPLE_KO = {'p':'40','m':'3','t':'9','i':'2','d':'5','date':'12월 8일','state':'완성','s':'2','r':'3','sym':'마름모','k':'2','a':'2','b':'1','rule':'모양: 십자가 그 색 칸을 모두 덮어요','n':'3','S':'2','u':'1','stars':'2','g':'1','c':'6'}
SAMPLE_EN = {'p':'40','m':'3','t':'9','i':'2','d':'5','date':'Dec 8','state':'Done','s':'2','r':'3','sym':'Diamond','k':'2','a':'2','b':'1','rule':'Shape: the cross covers every cell of that color','n':'3','S':'2','u':'1','stars':'2','g':'1','c':'6'}
def rows():
    out=[]
    for line in ROWS.strip().splitlines():
        p=line.split('|')
        assert len(p)==6, line
        out.append(p)
    return out
def fill(s,d):
    import re
    return re.sub(r'\{(\w+)\}', lambda m: d[m.group(1)], s)
