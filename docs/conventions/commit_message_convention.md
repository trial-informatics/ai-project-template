# Commit Message Convention

## 형식

```
<type>(<scope>): <subject>  # scope 선택
<type>: <subject>

<body> (선택)

<footer> (선택)
```

## Type (필수)

| Type | 설명 |
|------|------|
| `build` | 시스템 또는 외부 종속성에 영향을 미치는 변경사항 (npm, gulp, yarn 레벨) |
| `ci` | CI 구성파일 및 스크립트 변경 |
| `chore` | 패키지 매니저 설정할 경우, 코드 수정 없이 설정을 변경 |
| `docs` | documentation 변경 |
| `feat` | 새로운 기능 |
| `fix` | 버그 수정 |
| `perf` | 성능 개선 |
| `refactor` | 버그를 수정하거나 기능을 추가하지 않는 코드 변경, 리팩토링 |
| `style` | 코드 의미에 영향을 주지 않는 변경사항 (white space, formatting, colons) |
| `test` | 누락된 테스트 추가 또는 기존 테스트 수정 |
| `revert` | 작업 되돌리기 |
| `exp` | 파이프라인/제품과 직접 연관 없는 실험·프로토타입 |

## Scope (선택) - 프로젝트 도메인에 맞게 정의

scope는 프로젝트마다 다르다. 프로젝트 초기에 이 표를 자신의 도메인에 맞게 채워 넣는다.

| Scope | 설명 |
|-------|------|
| `{scope1}` | {설명} |
| `{scope2}` | {설명} |
| `experiment` | 레포와 직접 연관 없는 실험/프로토타입 |

## 예시

```
feat(data): Massive 데이터셋 한국어 수집 스크립트 추가
feat(data): BIO 태깅 전처리 로직 구현
feat(training): EXAONE-3.5-7.8B QLoRA 모델 구현
feat(training): early stopping 콜백 추가
feat(eval): slot F1 score 평가 로직 추가
feat(eval): 실시간 추론 데모 스크립트 구현
feat(pipeline): 수집-학습-평가 통합 실행 기능 추가

fix(data): BIO 태깅 시 공백 토큰 누락 수정
fix(training): gradient accumulation 스텝 계산 오류 수정
fix(eval): intent accuracy 계산 시 분모 0 예외 처리

perf(training): 데이터 로딩 병렬화로 학습 속도 개선
perf(eval): 배치 추론 캐싱 적용

refactor(training): dataset 로딩 로직 공통 유틸로 분리
style: 코드 포매팅 및 trailing whitespace 제거
test(eval): slot F1 score 엣지 케이스 테스트 추가
docs: README에 실행 방법 추가
chore: .gitignore에 runs/ 경로 추가
build: uv 의존성 업데이트
ci: GitHub Actions 워크플로우 추가
revert: feat(training): early stopping 콜백 추가
```

## 규칙

1. subject는 50자 이내, 한국어 또는 영어 통일
2. type과 scope는 소문자로 작성
3. subject 끝에 마침표 금지
4. body가 필요한 경우 빈 줄로 구분하여 상세 내용 기술
5. scope가 명확하면 사용하고, 해당사항이 없으면 생략 가능
6. 파이프라인과 무관한 실험은 `exp` 타입을 사용하고, 레포와 직접 연관이 없으면 scope로 `experiment` 사용을 권장
