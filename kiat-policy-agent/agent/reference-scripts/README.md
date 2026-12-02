# 기존 이력 검사기 참고본

- `selection_history_institution.py`: `Source.institution` 필드를 사용하는 2,648바이트 구현.
- `selection.py`: `Source.publisher`와 DOI 접두어 정규화를 사용하는 2,993바이트 구현.

두 파일은 내용이 다른 기존 구현이다. 같은 이름으로 중복 등록하지 않는다. 기본 플러그인 선정 절차는 `kiat-select-topics/scripts/cloud_issue.py`를 사용하며 이 파일들은 자동 호출되지 않는다. 추가 이력 검사가 필요할 때 입력 구조와 용도를 확인하고 선택한다.
