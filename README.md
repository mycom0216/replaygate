# ReplayGate

가상 스튜디오의 상담 챗봇에 똑같은 질문을 두 검색 설정으로 재생합니다. 총점이 같아도 후보의 신규 오답을 찾아 배포 판단과 증거를 남깁니다.

## 실행

Python 3.10 이상과 표준 라이브러리를 사용합니다. 화면 모드는 Tkinter가 필요합니다.

```sh
python replaygate.py
python replaygate.py --eval
python replaygate.py --show 1
python replaygate.py --ask "입장 코드" --version baseline
python -m unittest discover -s tests -v
python tests/gui_smoke.py
```

예제에서 기준과 후보는 각각 5/6입니다. 개선 1건, 회귀 1건으로 HOLD이며 `--eval`과 `--show`는 종료 코드 1을 반환합니다. 질문과 가이드 문서는 자체 작성한 가상 데이터입니다.

## 문서

| 문서 | 파일 |
| --- | --- |
| 12월 4일 제출용 기획서 | [PDF](docs/01-proposal.pdf) · [PPTX](docs/01-proposal.pptx) · [내용](docs/01-proposal.md) |
| 요구사항 분석서 | [PDF](docs/02-analysis.pdf) · [PPTX](docs/02-analysis.pptx) · [내용](docs/02-analysis.md) |
| 요구사항 명세서 | [PDF](docs/03-specification.pdf) · [PPTX](docs/03-specification.pptx) · [내용](docs/03-specification.md) |
| 개발 일정표 | [PDF](docs/04-schedule.pdf) · [PPTX](docs/04-schedule.pptx) · [내용](docs/04-schedule.md) |
| 프로젝트 포트폴리오 | [PDF](docs/05-portfolio.pdf) · [PPTX](docs/05-portfolio.pptx) · [내용](docs/05-portfolio.md) |
| 데이터 정의서 | [PDF](docs/06-data-dictionary.pdf) · [PPTX](docs/06-data-dictionary.pptx) · [내용](docs/06-data-dictionary.md) |
| 서비스 순서도 | [PDF](docs/07-flowchart.pdf) · [PPTX](docs/07-flowchart.pptx) · [내용](docs/07-flowchart.md) |
| ReplayGate 최종 발표 | [PDF](docs/08-presentation.pdf) · [PPTX](docs/08-presentation.pptx) · [내용](docs/08-presentation.md) |

[채용공고 표본과 기술 근거](docs/recruiting-sources.md)
