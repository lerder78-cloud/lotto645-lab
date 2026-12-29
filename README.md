# LOTTO 645 LAB V1.2 — 설치 및 운영 가이드

기존 V1.1의 다크 네이비 화면, 5게임 생성(원본 1개 + 통계 기반 4개), 가중치, 회차 조회, 내 번호 저장, 당첨 대조, 백테스트, 수동 등록 및 백업 기능을 유지한 버전입니다.

## 1. 준비
- 기존 GitHub 계정 (커넥트인과 동일 계정도 가능하나 **새 저장소**에 설치)
- PC에서 ZIP 압축 해제
- 스마트폰으로 index.html을 전송하고 JavaScript 실행 가능한 브라우저로 열기
- 별도 Cloudflare, Supabase, 도메인, 별도 서버, 유료 API 키 필요 없음
- 공개 GitHub 저장소의 표준 호스팅 러너 사용 기준으로 무료 운영을 목표로 설계했습니다.

## 2. 공개 GitHub 저장소 만들기 (PC)
1. https://github.com 접속 후 로그인.
2. 우측 상단 + → New repository.
3. Repository name: lotto645-lab / Visibility: Public.
4. 빈 저장소로 Create repository (README 자동 생성 체크 해제).
5. ZIP을 풀어 아래의 폴더 구조를 유지한 채 업로드합니다. 특히 숨김 폴더인 .github가 반드시 들어가야 합니다.

```
lotto645-lab/
├── index.html
├── lotto-data.json
├── seed.json
├── README.md
├── .github/
│   └── workflows/
│       └── update-lotto.yml
├── scripts/
│   └── update_lotto.py
└── tests/
    ├── test_update.py
    └── test_client.js
```

### 터미널 업로드 (권장: WSL Ubuntu / Git Bash)
압축 해제한 폴더로 이동한 뒤 작업합니다. 아래 USERNAME은 GitHub 계정명으로 바꾸세요. 커넥트인 저장소 안에서 실행하지 마세요.

```bash
cd /path/to/lotto645-lab
git init -b main
git add .
git commit -m "Initial Lotto 645 Lab setup"
git remote add origin https://github.com/USERNAME/lotto645-lab.git
git push -u origin main
```

Git이 이름/이메일을 요구하면 본인 정보로 git config를 설정하세요. 인증은 기존 GitHub 로그인 방법을 사용합니다. .github/workflows 파일 업로드 시 사용하는 자격 증명에 워크플로 변경 권한이 필요할 수 있습니다. GitHub 웹에서 Add file → Upload files 또는 Create new file로도 가능하나 .github/workflows/update-lotto.yml 파일 경로가 정확한지 별도로 확인하세요.

## 3. GitHub Actions 설정
1. 새 저장소 상단 Settings → Actions → General.
2. Actions permissions: Actions 실행 허용.
3. Workflow permissions에서 Read and write permissions 선택이 가능하면 선택하고 Save. 워크플로 자체에도 contents: write 권한을 명시했습니다. 조직 정책이나 브랜치 보호로 push가 차단되면 해당 정책을 확인하세요.
4. Actions 탭 → Update Lotto 645 results → Run workflow → Branch main → Run workflow.
5. 실행을 클릭해 로그에서 `OK: ... rounds, added ...` 확인. 실패 로그가 나오면 기존 JSON은 그대로 유지되며, 오류 원인을 확인해야 합니다.
6. Code 탭에서 lotto-data.json의 latestRound/checkedAt 확인.
7. 아래 주소를 브라우저에서 열어 JSON이 내려오는지 확인합니다.
   https://raw.githubusercontent.com/USERNAME/lotto645-lab/main/lotto-data.json

## 4. 스마트폰 연결
1. V1.1에서 이미 번호를 저장했으면 먼저 당첨번호 직접 등록·백업 → 전체 백업 저장.
2. V1.2 index.html을 휴대폰의 다운로드 폴더에 복사.
3. JavaScript 실행 가능한 브라우저로 열기. 메신저 내 미리보기에서 실행하지 마세요.
4. 상단 “GitHub 자동 업데이트 연결” 펼치기.
5. 실제 GitHub 계정명/lotto645-lab 입력 → 연결 저장 및 확인.
6. 상단에 최신 회차, 신규 추가 건수, 서버 검증 시각 표시를 확인.
7. 기존 번호가 사라진 경우 “전체 백업 불러오기”로 V1.1 백업을 가져옵니다. 가져온 추가 회차는 자동 대조 전까지 미검증으로 유지됩니다.

이후 앱 실행/화면 복귀 시 자동 동기화(30분 간격 제한), 상단 업데이트 버튼으로 즉시 확인합니다. 인터넷이 없거나 연결이 실패하면 내장·저장 자료를 계속 사용합니다. 브라우저가 로컬 파일의 네트워크 또는 영구 저장을 제한할 수 있으므로 실제 기기에서 확인하세요. 저장이 지속되지 않으면 백업하거나 index.html의 DEFAULT_REPO 값에 본인 저장소명을 넣어 다시 전송하면 연결 입력은 줄일 수 있습니다. 그래도 파일 접근 제한이 있으면 정적 웹호스팅을 고려해야 합니다.

## 5. 수집/검증 정책 (한국 시간)
- 토요일 오후 10시(UTC 13:00) 수집 예약
- 토요일 23:35, 일요일 09:10 추가 확인 예약 (지연/미러 업데이트 지연 대응)
- GitHub 예약 실행은 지연되거나 누락될 수 있습니다. 기본 브랜치에 워크플로가 존재해야 합니다.
- 60일 동안 공개 저장소 활동이 없으면 예약 실행이 비활성화될 수 있으므로 Actions 탭에서 다시 활성화합니다.
- 직전 저장 회차를 공식 결과와 대조한 뒤 누락된 회차를 연속 수집(정상 추첨일 기준 토요일 22시 이후).
- 공식 조회 응답의 회차, 추첨일, 1~45 번호 및 보너스, 중복, 정렬, 연속성 검증.
- 기존 V1.1 내장 1~1255회는 seed.json에 고정. 기존 JSON의 변경/누락 감지.
- 미러(smok95, papaya5rhw1984)가 새 회차를 제공하면 공식 결과와 비교. 미러 지연/장애 시에는 공식 결과와 구조 검증만으로 반영(교차 대조 수 로그 표시).
- 공식 결과가 없거나 공식/유효 미러가 충돌하면 파일을 변경하지 않고 실패 처리. 부분 업데이트도 커밋하지 않습니다.
- 공식 데이터가 뒤늦게 수정되어 기존 회차와 충돌할 경우 관리자가 공식 결과를 확인한 뒤 수정 절차를 별도로 검토해야 합니다.
- 스마트폰 직접 입력은 미검증, 다음 서버 갱신 시 공식 서버 자료로 대조/정정.
- 휴대폰 개인 번호/가중치/백업은 GitHub에 업로드하지 않습니다. 저장소에는 공개 당첨번호 및 프로그램 코드만 두세요.

## 6. 문제 해결
| 증상 | 해결 |
|---|---|
| Actions 탭에 실행 항목 없음 | main 브랜치, .github/workflows/update-lotto.yml 파일 경로 확인 |
| permission denied / 403 push | Actions 권한 및 main 브랜치 보호 확인 |
| official round missing / HTTP / JSON 오류 | 공식 데이터 미발표 또는 조회 제한/형식 변경 가능. 공식 홈페이지에서 확인 후 재실행. 자동 우회는 하지 않습니다. |
| 공식/미러 충돌 | 해당 회차 공식 번호를 직접 확인하고 수집기 로그 점검. 임의로 데이터를 고치지 않습니다. |
| 휴대폰 404 | 저장소명이 정확하고 Public, main, lotto-data.json 존재 확인 |
| 서버 데이터가 더 오래됨 | Actions를 먼저 정상 실행해 서버 누락 회차를 수집 |
| 휴대폰 Failed to fetch | 인터넷, 로컬 파일 브라우저 정책 확인. 직접 등록 또는 백업 사용 |
| 다음 회차 오류 | 시스템 시간(한국 시간 기준) 확인 |

## 7. 데이터 출처 및 한계
- 공식 결과: https://www.dhlottery.co.kr/lt645/result
- 조회 주소: https://www.dhlottery.co.kr/lt645/selectPstLt645InfoNew.do?srchDir=center&srchLtEpsd=1255
- 이 경로는 공개 사이트에서 사용되는 JSON 조회 방식으로, 외부 개발자에게 장기 사용을 보장하는 정식 API인지 확인되지 않았습니다. 주소/응답 구조/접근 정책이 변경될 수 있습니다.
- 내장 기록은 기존 사용자의 V1.1에서 그대로 복사한 1~1255회이며 새로 전수 대조하지 않았습니다. 이 ZIP은 1256회 이후 실제 당첨번호를 임의로 추가하지 않았습니다.
- 로컬 테스트: Python 모의 응답 테스트 및 Node.js 클라이언트 검증. GitHub 실제 실행, 공식 사이트 접속, 스마트폰 브라우저 동기화는 설치 후 확인이 필요합니다.
- 테스트 파일에 쓰인 1256회 번호는 **의도적인 합성 테스트 값**이며 실제 당첨번호 파일에는 포함되어 있지 않습니다.
- 모든 조합의 1등 당첨 확률은 동일합니다(1/8,145,060). 과거 출현통계가 당첨 확률을 높이지 않습니다.

## 8. 개발 테스트 (선택)
```bash
python3 -m unittest discover -s tests -v
node tests/test_client.js
```

GitHub 공식 예약 실행 안내:
https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule
