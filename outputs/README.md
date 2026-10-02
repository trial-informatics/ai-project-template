# Outputs

README/보고에 쓸 대표 결과물(샘플 이미지, 추출 결과 JSON, 스크린샷 등)을 담는다.

- 시각적으로 결과를 보여줄 수 있는 **대표 샘플만** 커밋한다.
- 대용량 생성물(전체 배치 산출물, 모델 체크포인트 등)은 여기 두지 않는다 — `.gitignore` 기본 목록(`data/`, `runs/`, `checkpoints/` 등)에 해당 폴더를 쓰거나 추가한다.
- 주의: Hydra 기본 `hydra.run.dir`(`outputs/날짜/시각`)·`hydra.sweep.dir`(`multirun/`)과 이름이 겹친다 — Hydra·Trainer 런 산출물은 `runs/`(gitignore)로 보내고 이 폴더에는 손으로 고른 샘플만 둔다.
