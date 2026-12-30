# Sysruna / spanproof

배포 승격 전 검증 가능한 실행 궤적을 강제하는 에이전트 트레이스 평가·인용 증명·`pass@k` 회귀 엔진(`:8803`)입니다.

[English README](./README.md) · [`llms.txt`](./llms.txt) · [`llms-full.txt`](./llms-full.txt) · [서비스 매니페스트](./manifest/sysruna-service.json) · [쇼케이스](https://www.sysruna.com/oss/spanproof?lang=ko)

## 핵심 기능
- 트레이스 수집, 궤적 감사 및 `pass@k` 회귀 게이팅
- 시크릿 정규식 마스킹 검사 및 RFC 9457 오류 계약
- 독립 컨테이너(`:8803`) 및 Stateless MCP `2026-07-28` 인터페이스

## 빠른 시작
```bash
git clone https://github.com/Sysruna/spanproof.git
```

## 생태계 호환성 및 라이선스
- **독립 실행 우선**: 다른 모듈 없이 단독으로 설치·실행·검증할 수 있습니다.
- **공통 계약**: Draft 2020-12 JSON Schema(`v0.2.2` 바이트 잠금) 및 RFC 9457 Problem Details 준수.
- **MSA 오케스트레이션**: [`Sysruna/ereon`](https://github.com/Sysruna/ereon) 뒤에 표준 HTTP/MCP 인터페이스로 연결됩니다.
- **라이선스 및 기여**: `Apache-2.0` (`git commit -s` DCO 1.1 서명 필수). 보안 제보: [`SECURITY.md`](./SECURITY.md) / `space@sysruna.com`.
