# [22 신규구축 -> 23 수익운영] Gate 2 졸업 인수인계서 템플릿 (`HANDOVER_NOTE.md`)

- **대상 자산**: `bifrost-b2b-signals` (`https://bifrost-b2b-signals.pages.dev`)
- **GitHub 저장소**: `https://github.com/ballostark-wq/bifrost-b2b-signals`
- **졸업 판정 체크리스트 (`SYSTEM_PRINCIPLES.md v1.1` 제3절)**:
  - [ ] 1. **정예 실데이터 품질 기준**: 발행된 모든 데이터·벤치마크 페이지가 고유 실측 `20행 이상`을 유지하며 `verify_dist_gate.py` 통과
  - [ ] 2. **스케줄 안정성 기준**: 클라우드 실배포 후 7일간 예정된 화·금 정기 `GitHub Actions` 빌드(`build_and_deploy_pages.yml`) 실패 `0건 (100% Green)` 달성
  - [ ] 3. **수익 배관 기준**: `PartnerStack`(`Instantly`·`ElevenLabs`, `$5` 최소 인출), `Make Affiliate`(`35%`), `Apify Affiliate`(`20~30%`) 심사 신청 완료
- **이관 후 `23 수익운영` 목요일 정기 점검 추가 항목 (읽기 전용 10초)**:
  - `gh run list -R ballostark-wq/bifrost-b2b-signals -L 3` Green 여부 확인
  - Google Search Console 색인 페이지 수 및 PartnerStack / FirstPromoter 클릭·전환 수 집계
