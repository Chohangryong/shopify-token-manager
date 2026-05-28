# Shopify Token Manager

Shopify Dev Dashboard(신 방식) Custom App의 GraphQL 토큰을 관리하는 Windows GUI 도구.

- Client Credentials Grant 방식으로 24시간 만료 토큰 발급/갱신
- GraphQL API로 앱 권한(scope) 조회
- 토큰 만료 상태 실시간 표시

## Windows 실행 방법

### 방법 1: EXE 실행 (권장, Python 설치 불필요)

1. GitHub [Releases](https://github.com/Chohangryong/shopify-token-manager/releases) 에서 `ShopifyTokenManager.exe` 다운로드
2. 더블클릭으로 실행

### 방법 2: Python으로 직접 실행

1. https://www.python.org/downloads/ 에서 **Python 3.11 이상** 다운로드
2. 설치 시 **"Add Python to PATH"** 반드시 체크
3. 프로그램 다운로드:
   ```
   git clone https://github.com/Chohangryong/shopify-token-manager.git
   cd shopify-token-manager
   ```
   또는 GitHub에서 **Code → Download ZIP** 후 압축 해제
4. 의존성 설치 + 실행:
   ```
   pip install -r requirements.txt
   python main.py
   ```

### EXE 직접 빌드 (개발자용)

Windows 명령 프롬프트에서:
```
build.bat
```
→ `dist\ShopifyTokenManager.exe` 생성

## 사용 방법

### 설정 입력

| 필드 | 값 | 확인 위치 |
|------|-----|----------|
| Store URL | 스토어 서브도메인 (예: `my-store`) | Shopify Admin URL에서 확인 |
| Client ID | Dev Dashboard에서 발급된 API Key | Dev Dashboard → 앱 → Settings |
| Client Secret | Dev Dashboard에서 발급된 API Secret | Dev Dashboard → 앱 → Settings |
| API Version | GraphQL API 버전 선택 | 기본값 2026-04 권장 |

입력 후 **[저장]** 클릭 → `config.json`에 저장됨

### 토큰 발급

1. 설정 입력 완료 후 **[토큰 발급]** 클릭
2. 성공 시 토큰 상태가 "● 유효 (남은시간: 23h 59m)"으로 표시
3. 토큰은 **24시간 후 만료** → 만료 시 **[토큰 갱신]** 클릭

### 토큰 검증

**[토큰 검증]** 클릭 → 스토어 이름이 표시되면 유효한 토큰

### 권한(Scope) 조회

**[권한 조회]** 클릭 → 현재 토큰에 부여된 API 권한 목록 표시

### 다른 스토어 체크

설정 필드의 Store URL, Client ID, Client Secret을 변경 → **[저장]** → **[토큰 발급]**

## 에러 메시지

| 메시지 | 원인 | 해결 |
|--------|------|------|
| 앱과 스토어가 같은 조직에 속해야 합니다 | 앱과 스토어가 다른 Shopify 조직 | Dev Dashboard에서 조직 확인 |
| 인증 정보가 올바르지 않습니다 | Client ID 또는 Secret 오류 | Dev Dashboard에서 값 재확인 |
| 토큰이 만료되었거나 유효하지 않습니다 | 24시간 경과 | [토큰 갱신] 클릭 |
| 네트워크 연결을 확인하세요 | 인터넷 연결 없음 또는 회사 보안 솔루션 차단 | 아래 회사 네트워크 가이드 참조 |

## 회사 네트워크 환경 (Megapi / SSL 인터셉트 등)

회사에서 HTTPS 트래픽을 가로채는 보안 솔루션(Megapi, Symantec Endpoint, Zscaler 등)을 사용하면 SSL 인증서 검증 실패로 접속이 차단됩니다.

**해결:** 설정 영역의 **"SSL 검증 비활성화 (회사 프록시/Megapi 환경에서 체크)"** 체크박스를 활성화하고 [저장] → [토큰 발급] 다시 시도.

> ⚠️ SSL 검증을 끄면 통신 자체는 여전히 암호화되지만 인증서 검증을 건너뜁니다. 회사 내부망 환경에서만 사용하세요.

## 파일 구조

```
shopify-token-manager/
├── main.py              # GUI 프로그램 (진입점)
├── auth.py              # 토큰 발급 로직
├── graphql_client.py    # GraphQL API 호출
├── token_store.py       # 설정 저장/로드
├── config.json          # 설정 파일 (자동 생성, git 미추적)
├── requirements.txt     # Python 의존성
├── build.bat            # Windows EXE 빌드 스크립트
└── Shopify_Scope_Guide.pptx  # 앱 권한 설정 가이드
```

## 참조

- [Shopify Dev Dashboard 앱 생성](https://shopify.dev/docs/apps/build/dev-dashboard/create-apps-using-dev-dashboard)
- [Client Credentials 토큰 발급](https://shopify.dev/docs/apps/build/dev-dashboard/get-api-access-tokens)
- [Access Scopes 설정](https://shopify.dev/docs/apps/build/cli-for-apps/app-configuration#access_scopes)
- [GraphQL Admin API](https://shopify.dev/docs/api/admin-graphql)
