# ADR-L2-06 오디오 방식: WebAudio 합성음, 음원 파일 0

> 결론: **합성음 (WebAudio 발진기) + 음소거 토글**, 오디오 자산 0 B
> 상태: 제안 (팀장 2 통합 확정, 부서장 채택 대기) / 날짜 2026-12-08 / 원자료 m3 16.2

| 항목 | 내용 |
|---|---|
| 상태 | **제안** |
| 날짜 | 2026-12-08 |
| 맥락 | 클리어 연출 = 코어 `clearMoment` 가 `tones`·`toneMs` 반환 (`architecture.md` 2.3) / 시제품 HTML 이 이미 `AudioContext` 사용 [확인: 실행 grep `80_gameplay/prototypes/overpaint-order.html`] / 빌드 < 10MB (D13-2), 첫 다운로드 ≤ 500KB (`architecture.md` 12.2) / 광고 중 음소거 필수 (`architecture.md` 7.3) |
| 결정 | **A. 합성음 (WebAudio 발진기)** + 음소거 토글, 음원 파일 0 |

| 기준 | A. 합성음 WebAudio | B. 음원 파일 (ogg·mp3) | C. 무음 |
|---|---|---|---|
| 용량 | 0 B (코드 수백 B [추정]) | 효과음 수 개 = 수십 KB~ [추정] | 0 B |
| 라이선스 | 해당 없음 | 자산별 CC0 확인·기록 필요 (법률 결정 5) | 해당 없음 |
| 자동 재생 제약 | 사용자 입력 밖 `start()` = 자동 재생 규칙 대상 [확인: https://developer.mozilla.org/en-US/docs/Web/Media/Guides/Autoplay] → 첫 판 조작 입력 때 `resume()` | 같음 + 디코딩 대기 | 없음 |
| 광고 중 음소거 | `AudioContext.suspend()`/`resume()` 1곳 [확인: https://developer.mozilla.org/en-US/docs/Web/API/AudioContext/resume] | 같음 + 재생 중 소스 정지 | 불필요 |
| 재미 (클리어 순간 음정 상승) | 코어 `tones` 그대로 재생 → 시제품과 동일 | 음색 품질 ↑ 가능 | 연출 약화 (5부서 판단 대상) |
| 접근성 | 소리 = 보조 신호, 화면 기호 병기 유지 | 같음 | 같음 |

- 결과 (좋음): 오디오 자산 0 B, 외부 요청 0, 라이선스 검토 대상 0
- 결과 (좋음): `tones` = 코어 순수 출력 → 음 순서도 단위 시험 대상 (스냅샷)
- 결과 (나쁨): 음색 단조 → 5부서 소리 시안 (`free-asset-production` 경로) 결과에 따라 B 재검토
- 되돌림 조건: E0 관찰에서 "소리 품질" 부정 의견 다수 또는 5부서가 음원 자산 요구 → B (CC0 자산만, 합계 ≤ 100KB [추정])
- 오디오 모듈 API (`architecture.md` 2.2 #6) 불변 → A ↔ B 교체 = 모듈 내부만
- 무음(C) = 기본 설정값 아님, 사용자 음소거 토글로만 제공
