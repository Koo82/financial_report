# 오늘의 시장

환율, 달러 인덱스, 기준금리, 미국 근원 PCE·CPI, 미국 국채 금리, 금과 원유 선물,
비트코인, VTI, 닛케이225 고배당 ETF를 매일 한 번 갱신해서 보여주는 정적
대시보드입니다. GitHub
Actions가 하루 두 번 데이터를 받아 `data/` 아래 JSON에 쌓고, GitHub Pages로
배포합니다. iPad에서는 Safari로 열고 **홈 화면에 추가**하면 앱처럼 사용할 수
있습니다.

- 서버나 데이터베이스가 필요 없고, 기준금리·근원 PCE·CPI는 무료 API 키를,
  닛케이 ETF는 KIS OpenAPI 키를 사용합니다.
- 일별 지표는 30일 / 90일 / 1년 / 3년 추이 차트를, 월별 근원 PCE·CPI는 1년 /
  3년 / 5년 / 10년 차트를 지원합니다.
- 전일 대비 등락과 다크 모드를 지원합니다.
- 일별 차트는 하나의 기간 선택 버튼으로 함께 움직이고, 근원 PCE·CPI는 별도
  버튼을 사용합니다.
- 엔/원은 **100엔 기준**으로 표시하고, 달러/엔은 1달러 기준으로 표시합니다.
- 비트코인은 업비트 원화 가격과 Binance US 달러 가격을 함께 보여주고, 두 가격과
  달러/원 환율로 **김치 프리미엄**을 계산합니다.

## 표시 항목

| 구분 | 항목 | 출처 |
| --- | --- | --- |
| 환율 | 달러/원(USD/KRW), 엔/원(100엔, JPY/KRW), 달러/엔(USD/JPY) | Yahoo Finance → ECB 기준환율 |
| 달러 인덱스 | ICE US Dollar Index(DXY) | Yahoo Finance |
| 기준금리 | 한국은행 기준금리, 일본은행 정책금리, 미국 연준 목표범위 | 한국은행 ECOS, BIS, FRED |
| 미국 물가 | 근원 PCE 전년동월비·전월비, 근원 CPI 전년동월비 | FRED · BEA · BLS |
| 미국 국채 | 2년물, 5년물, 10년물, 30년물 par yield(%), 10년–2년 스프레드 | 미국 재무부 |
| 원자재 선물 | 금(GC), WTI 원유(CL), 브렌트 원유(OIL) | Sina Finance → Eastmoney |
| 투자 자산 | 비트코인(BTC/KRW, BTC/USD), 김치 프리미엄, VTI, 닛케이225 고배당 50 ETF | 업비트, Binance US, KIS OpenAPI |

- 기준금리는 각 중앙은행의 정책금리이며, 미국은 **목표범위**(예: 3.75–4.00%)로
  표시합니다. 일본은 BOJ 자체 API가 정책목표가 아닌 실제 콜금리만 제공하므로
  BIS 중앙은행 정책금리 데이터를 사용합니다.
- 국채 금리는 미국 재무부가 고시하는 **par yield**입니다. 10년–2년 스프레드는
  두 금리의 차이를 %p로 계산해 화면에서 표시합니다.
- 근원 PCE는 미국 경제분석국(BEA)의 월별 PCE 물가지수(식료품·에너지 제외)에서
  전년동월비·전월비를 계산합니다. 근원 CPI는 미국 노동통계국(BLS)의
  계절조정 근원 CPI 지수(식료품·에너지 제외)에서 전년동월비를 계산합니다.
- 선물 가격은 최근월물 연속 계약의 **종가**이며, 진행 중인 당일 세션은
  제외합니다.
- 비트코인은 업비트 `KRW-BTC`와 Binance US `BTCUSD`의 일별 종가를 사용합니다.
  김치 프리미엄은 `업비트 BTC/KRW ÷ (Binance US BTC/USD × 달러/원) − 1`로
  계산하며, 주말에는 직전 달러/원 환율을 이어서 사용합니다. USDT 가격이나
  USDT 프리미엄은 사용하지 않습니다.
- VTI는 미국 전체 주식 시장 ETF의 Yahoo Finance 일별 종가입니다. 차트에는
  기준선($361.28)을 수평 점선으로 표시합니다.
- 닛케이225 고배당 50 ETF(TSE `1489`, NEXT FUNDS)는 KIS OpenAPI의 해외주식
  일별 시세(`HHDFS76240000`)를 사용합니다. 도쿄 증시 상장이라 국내주식
  API가 아니라 해외주식 API를 쓰며, 분배금 반영(조정) 종가를 엔(JPY) 단위로
  표시합니다. 차트에는 기준선(3,506.14엔)을 수평 점선으로 표시합니다.

## 구조

```
.github/workflows/daily-rates.yml  # 월-토 09:00 KST 전후 갱신, 데이터 커밋, Pages 배포
data/rates.json                    # 누적된 일별 환율
data/dollar.json                   # 누적된 달러 인덱스(DXY)
data/policy.json                   # 한국/일본/미국 기준금리 변경 이력
data/pce.json                      # 월별 근원 PCE·CPI 지수와 전년동월비/전월비
data/yields.json                   # 누적된 미국 국채 2/5/10/30년 금리
data/futures.json                  # 누적된 금/WTI/브렌트 선물 종가
data/crypto.json                   # 누적된 비트코인 업비트 원화/Binance US 달러 가격
data/stocks.json                   # 누적된 VTI 종가
data/etf1489.json                   # 누적된 닛케이225 고배당 50 ETF(TSE 1489) 조정 종가(엔)
site/                              # 정적 대시보드 (index.html, app.js, styles.css)
src/financial_report/              # 수집/병합 CLI (KIS OpenAPI 클라이언트 포함)
tests/                             # 단위 테스트
```

시장 데이터 파일은 각각 약 3년치를, 근원 PCE·CPI는 약 10년치를 보관합니다.
한 그룹의
출처가 실패해도 기존 파일은 그대로 유지되며, 화면에는 마지막 데이터와 함께
**갱신 지연** 배지가 표시됩니다.

## 로컬에서 실행

기준금리와 근원 PCE·CPI 수집에는 무료 API 키가 필요합니다. 한국 기준금리는
[한국은행 ECOS](https://ecos.bok.or.kr/api/) 키를, 미국 기준금리와 근원 PCE·CPI는
[FRED](https://fred.stlouisfed.org/docs/api/api_key.html) 키를 사용합니다.
발급받아 환경변수로 지정합니다. 키가 없어도 환율·국채·선물은 정상 동작합니다.

```bash
export ECOS_API_KEY="..."
export FRED_API_KEY="..."
```

닛케이225 고배당 ETF(TSE 1489)는 KIS OpenAPI 키가 필요합니다. 키는 프로세스
환경변수(`KIS_APP_KEY`, `KIS_APP_SECRET`)로 지정할 수 있고, 없으면
`~/.secrets/finance.env`(KEY=VALUE 형식)에서 읽어옵니다. `KIS_BASE_URL`도 같은
순서로 읽으며 지정하지 않으면 공개 기본 주소(`https://openapi.koreainvestment.com`)
를 사용합니다. 파일 경로가 다르면 `FINANCE_ENV`로 지정할 수 있고, 이 파일에는
API 키 외에 다른 서비스 키(예: `ECOS_API_KEY`)도 같이 둘 수 있습니다.

```bash
# ~/.secrets/finance.env
KIS_APP_KEY="..."
KIS_APP_SECRET="..."
# KIS_BASE_URL="https://openapi.koreainvestment.com"   # 생략 가능
```

KIS 키가 없어도 나머지 그룹(환율·국채·선물·비트코인·VTI 등)은 정상
동작합니다.

```bash
# 1) 환율 받아오기 (처음 실행 시 최근 3년 남짓을 채웁니다)
uv run financial-report fetch --data data/rates.json

# 1-1) 기존 이력의 달러/엔을 Yahoo 3년치로 한 번 채우기
uv run financial-report fetch-usdjpy --data data/rates.json --days 1200

# 2) 국채 금리, 선물, 달러 인덱스, 비트코인, VTI, 닛케이 고배당 ETF 받아오기
uv run financial-report fetch-markets --data-dir data

# 3) 기준금리 받아오기
uv run financial-report fetch-policy --data data/policy.json

# 4) 근원 PCE/CPI 받아오기
uv run financial-report fetch-pce --data data/pce.json

# 5) 미리보기
mkdir -p site/data
cp data/rates.json data/dollar.json data/policy.json data/pce.json data/yields.json data/futures.json data/crypto.json data/stocks.json data/etf1489.json site/data/
python3 -m http.server 8000 -d site
```

브라우저에서 <http://localhost:8000> 을 엽니다. Yahoo가 차단된 네트워크라면
경고가 출력되고 Frankfurter 데이터로 대체됩니다.

유용한 옵션:

```bash
uv run financial-report fetch --dry-run          # 파일을 쓰지 않고 결과만 확인
uv run financial-report fetch --source frankfurter
uv run financial-report fetch --days 1200        # 3년치를 한 번에 채우기/갱신
uv run financial-report fetch --force            # 최신 데이터여도 강제 갱신
```

`fetch-markets`는 그룹 단위로 동작합니다.

```bash
uv run financial-report fetch-markets --group yields       # 국채만
uv run financial-report fetch-markets --group yields --days 1200 --force  # 2년물 포함 3년치 백필
uv run financial-report fetch-markets --group futures      # 선물만
uv run financial-report fetch-markets --group dollar       # 달러 인덱스만
uv run financial-report fetch-markets --group crypto       # 비트코인만
uv run financial-report fetch-markets --group stocks       # VTI만
uv run financial-report fetch-markets --group etf1489      # 닛케이225 고배당 ETF만
uv run financial-report fetch-markets --days 1200 --force  # 3년치 백필
uv run financial-report fetch-markets --dry-run            # 결과만 확인
uv run financial-report fetch-markets --skip-if-fresh 180  # 3시간 내 갱신됐으면 건너뜀
```

`fetch-policy`는 국가별로 독립적으로 갱신합니다. 한 국가의 출처가 실패해도 나머지
국가의 이력은 저장됩니다.

```bash
uv run financial-report fetch-policy --data data/policy.json
uv run financial-report fetch-policy --days 3650 --dry-run  # 10년치, 결과만 확인
```

`fetch-pce`는 FRED에서 월별 근원 PCE 지수를 받아 전년동월비·전월비를 계산합니다.
지수와 상승률을 함께 저장하므로, 이후 갱신에서도 과거 값을 다시 계산할 필요가
없습니다.

```bash
uv run financial-report fetch-pce --data data/pce.json
uv run financial-report fetch-pce --days 3650 --dry-run  # 10년치, 결과만 확인
uv run financial-report fetch-pce --skip-if-fresh 180    # 3시간 내 갱신됐으면 건너뜀
```

기존 데이터를 더 길게 채우려면 각각 한 번만 실행하면 됩니다.

```bash
uv run financial-report fetch --data data/rates.json --source frankfurter --days 1200 --force
uv run financial-report fetch-markets --data-dir data --days 1200 --force
uv run financial-report fetch-pce --data data/pce.json --days 3650 --force
```

## GitHub Pages 배포

1. GitHub에서 **공개 저장소**를 만듭니다. (예: `financial-report`)
2. 이 폴더에서:

   ```bash
   git add .
   git commit -m "Initial commit"
   git branch -M main
   git remote add origin https://github.com/<사용자명>/financial-report.git
   git push -u origin main
   ```

3. 저장소 **Settings → Pages → Build and deployment → Source**에서
   **GitHub Actions**를 선택합니다.
4. **Settings → Secrets and variables → Actions**에 API 키를 추가합니다.
   - `ECOS_API_KEY`: 한국은행 ECOS API 키
   - `FRED_API_KEY`: 미국 기준금리·근원 PCE용 FRED API 키
   - `KIS_APP_KEY`, `KIS_APP_SECRET`: 닛케이225 고배당 ETF용 KIS OpenAPI 키
   - (선택) `KIS_BASE_URL`: **Variables**에 KIS 기본 주소를 지정할 수 있으며,
     지정하지 않으면 코드에서 공개 기본 주소를 사용합니다.
5. **Actions** 탭 → `Daily market data` → **Run workflow**를 한 번 실행합니다.
   첫 push 시점에는 Pages 설정이 없어 배포가 한 번 실패할 수 있습니다. 3번을
   마친 뒤 다시 실행하면 됩니다. 첫 실행이 끝나면
   `https://<사용자명>.github.io/financial-report/` 가 열립니다.
6. iPad Safari에서 주소를 열고 **공유 → 홈 화면에 추가**를 누릅니다.

이후에는 월-토 09:00 KST 전후에 자동으로 갱신됩니다. GitHub의 예약 실행이
평소 8~9시간 늦게 시작되는 점을 감안해 cron을 00:00/01:00 KST(전날 15:00/16:00
UTC, 일-금)로 잡았습니다. 지연이 없어지면 실행 시각도 그만큼 앞당겨지며, 01:00
KST 재시도는 첫 실행이 이미 갱신한 경우 건너뜁니다. 워크플로는 데이터 파일을
모두 커밋하고 `_site/data/`에 복사한 뒤 Pages로 배포합니다.

## 데이터에 대해

- **환율**: Yahoo Finance의 시장 환율입니다. 한국은행/은행의 매매기준율과는 몇 원
  차이가 날 수 있습니다. 달러/엔은 Yahoo의 `USDJPY=X`를 사용하며,
  `fetch-usdjpy`로 과거 3년치를 한 번에 채울 수 있습니다. Yahoo가 응답하지
  않으면 ECB 기준환율(Frankfurter)을 사용하며, 달러/엔은 두 원화 환율에서
  교차 계산합니다. 화면 하단에 표시됩니다. 두 출처가 섞여 있을 수 있고, 최근
  값은 마지막으로 성공한 출처를 따르며 과거 구간은 당시 수집된 값이 유지됩니다.
- **달러 인덱스**: Yahoo Finance의 ICE US Dollar Index(`DX-Y.NYB`) 일별 종가를
  우선 사용합니다. 유로·엔·파운드 등 주요 통화 바스켓 대비 달러 가치를 100
  기준으로 나타냅니다. Yahoo가 응답하지 않으면 ECB 기준환율(Frankfurter)의
  유로·엔·파운드·캐나다달러·스웨덴크로나·스위스프랑 6개 통화로 ICE와 같은
  산식의 지수를 계산해 대체합니다. ECB 고시는 미국 장 마감보다 이르므로 실제
  종가와 수십 bp 차이가 날 수 있고, 주말·유럽 공휴일에는 값이 없습니다. 두
  출처가 섞일 수 있으며, 최근 값은 마지막으로 성공한 출처를 따릅니다.
- **기준금리**: 한국은 ECOS의 기준금리 일별 계열, 미국은 FRED의 연준 목표범위
  상·하한, 일본은 BIS 중앙은행 정책금리(일본은행 발표 기준)를 사용합니다.
  금리가 바뀐 날짜만 이력으로 저장하며, 화면에는 최근 3년간의 변경 이력을
  표시합니다. 한 국가의 출처가 실패해도 나머지 국가의 이력은 유지됩니다.
- **근원 물가(PCE·CPI)**: FRED의 `PCEPILFE`(식료품·에너지 제외 PCE
  연쇄가격지수, 월별·계절조정)와 `CPILFESL`(식료품·에너지 제외 근원 CPI 지수,
  월별·계절조정)를 같은 `data/pce.json`에 함께 수집합니다. 지수에서
  전년동월비·전월비를 계산하며, BEA·BLS 발표 일정에 따라 최신 관측치는 전월
  이전일 수 있습니다. 화면에는 관측 월을 표시합니다. 두 시계열 중 한쪽만
  실패해도 다른 쪽은 저장되어 계속 갱신됩니다.
- **미국 국채**: 미국 재무부 일별 금리 CSV의 2·5·10·30년 par yield를
  사용합니다. 미국 공휴일에는 새 고시가 없어 직전 값이 유지됩니다. 2026-11-11은
  재향군인의 날이라 최신 값이 11-10입니다. 10년–2년 스프레드는 두 금리의 차이
  (10년물 − 2년물, %p)이며, 음수면 장단기 금리가 역전된 상태입니다. 스프레드는
  별도 파일에 저장하지 않고 화면에서 계산합니다.
- **원자재 선물**: Sina Finance의 최근월물 연속 계약 종가를 우선 사용하고,
  실패하면 Eastmoney의 연속 계약으로 전환합니다. 두 출처의 값은 소수점 단위까지
  일치하는 것을 확인했습니다. 당일 진행 중인 세션은 제외하므로 최신 값은 직전
  거래일 종가입니다.
- **비트코인**: 업비트 공개 API의 `KRW-BTC` 일별 캔들 종가와 Binance US 공개
  API의 `BTCUSD` 일별 kline 종가를 사용합니다. Binance.com은 미국 러너에서
  차단되는 경우가 있어 실제 USD 쌍을 제공하는 Binance US를 사용하며, USDT
  가격은 사용하지 않습니다. 두 거래소의 마감 시각이 달라 같은 날짜에 한쪽
  가격만 있을 수 있고, 이 경우에도 나머지 시리즈는 계속 갱신됩니다.
- **김치 프리미엄**: 화면에서 `업비트 BTC/KRW ÷ (Binance US BTC/USD × 달러/원)
  − 1`로 계산합니다. 달러/원은 `data/rates.json`의 값을 사용하며, 주말처럼 새
  환율이 없는 날은 직전 영업일 환율을 이어서 적용합니다. 별도 파일로 저장하지
  않습니다.
- **VTI**: KIS OpenAPI 해외주식 일별 시세
  (`/uapi/overseas-price/v1/quotations/dailyprice`, TR ID `HHDFS76240000`,
  `EXCD=AMS`, `SYMB=VTI`, `MODP=0` 원시 종가)를 사용합니다. 이전에 쓰던
  Yahoo(429 차단)와 Nasdaq(접속 차단) 소스는 2026년 12월에 retired 되었고,
  KIS가 유일한 소스입니다. 미국 전체 주식 시장을 추종하는 ETF 가격이며,
  배당이나 환율을 반영한 총수익이 아닌 종가입니다.
  차트에는 기준선($361.28)을 수평 점선으로 표시합니다.
- **닛케이225 고배당 50 ETF**: KIS OpenAPI 해외주식 일별 시세
  (`/uapi/overseas-price/v1/quotations/dailyprice`, TR ID `HHDFS76240000`,
  `EXCD=TSE`, `SYMB=1489`)의 `MODP=1` 조정 종가(분배금 반영)를 사용합니다.
  참고 날짜(`BYMD`) 기준 과거로 100개씩 페이지를 넘기며, 연속 조회 세션이
  소진되면 가장 오래받은 날짜에서 세션을 새로 시작해 이어서 걷습니다.
  토큰 발급은 1분당 1회로 제한되어 있어 실패 시 65초 후 한 번 재시도합니다.
  토큰은 저장하지 않고 매 실행마다 새로 발급받습니다. 차트에는 기준선
  (3,506.14엔)을 수평 점선으로 표시합니다.
- 시장 휴장일이나 출처 장애로 새 값이 없으면 직전 데이터가 유지되고, 96시간
  이상 갱신되지 않은 그룹에는 **갱신 지연** 배지가 표시됩니다.
- 모든 값은 참고용이며 실제 거래 가격과 다를 수 있습니다.

## 문제 해결

**Yahoo가 `429 Too Many Requests`를 반환하는 경우**
Yahoo의 비공식 API는 공유 IP에 대해 요청을 제한합니다. 달러 인덱스는
자동으로 재시도하고 Frankfurter로 전환하므로 화면은 계속 동작합니다.
VTI는 2026년 12월부터 KIS OpenAPI로 수집하므로 Yahoo 장애의 영향이
없습니다.

**Eastmoney가 `502`를 반환하는 경우**
Eastmoney는 호스트별로 간헐적으로 차단됩니다. 수집기는 `push2his` →
`push2delay` → `push2` 순서로 호스트를 바꿔가며 재시도하고, 모두 실패하면
Sina 데이터를 유지합니다.

**기준금리나 근원 PCE·CPI가 갱신되지 않는 경우**
`ECOS_API_KEY`와 `FRED_API_KEY`가 설정되어 있는지 확인합니다. 로컬에서는
`export`로 지정하고, Actions에서는 저장소 Secrets에 같은 이름으로 추가합니다.
키가 없으면 한국(ECOS)과 미국(FRED)만 건너뛰고 일본(BIS)은 계속 갱신됩니다.
근원 PCE·CPI도 같은 `FRED_API_KEY`를 사용하며, 실패하면 기존
`data/pce.json`을 그대로 둡니다. 두 시계열 중 한쪽만 실패해도 다른
시계열은 갱신됩니다. 모든 출처가 실패하면 기존 `data/policy.json`도 유지됩니다.

**닛케이225 고배당 ETF(1489)가 갱신되지 않는 경우**
`KIS_APP_KEY`/`KIS_APP_SECRET`가 환경변수나 `~/.secrets/finance.env`에
있는지, Actions에서는 저장소 Secrets에 추가되어 있는지 확인합니다. 키가 없거나
제한에 걸리면 `etf1489.json`만 직전 값을 유지하고 다른 그룹은 정상 갱신됩니다.
KIS는 요청 빈도가 높은 세션에서 `500`을 간헐적으로 반환하므로, 실패한 날에
`force`로 한 번 더 실행하면 됩니다.

**Actions가 멈춘 경우**
GitHub는 저장소에 60일간 변경이 없으면 예약 워크플로를 비활성화합니다. 이
프로젝트는 매일 데이터를 커밋하므로 보통 해당되지 않지만, Actions 탭에서
비활성화되었다면 `Enable workflow`를 누르고 한 번 수동 실행하세요.

**데이터를 강제로 갱신하고 싶은 경우**
Actions → `Daily market data` → **Run workflow**에서 `force`를 체크합니다.

## 개발

```bash
uv run python -m unittest discover -s tests -v
uvx ruff check src tests
```

의존성은 없으며 Python 3.14 표준 라이브러리만 사용합니다.
