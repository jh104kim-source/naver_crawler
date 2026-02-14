## 아래 추가 확장

1. 데이터 수집: 앞서 만든 봇으로 상품 정보와 링크 확보
2. 원고 작성: 확보한 데이터를 AI(ChatGPT 등)에 넣어 글 초안 작성
3. 자동 업로드: Selenium을 이용해 블로그 글쓰기 창에 붙여넣기 후 발행


# 네이버 브랜드 커넥트 상품 수집기 (Naver Brand Connect Crawler)

이 프로젝트는 네이버 브랜드 커넥트 사이트에서 상품명을 검색하고 수집하여 CSV 파일로 저장하는 자동화 도구입니다.

## 기능

*   **자동 로그인**: Selenium과 Pyperclip을 사용하여 캡차를 우회하는 자동 로그인 기능을 제공합니다.
*   **상품 수집**: 특정 키워드로 상품을 검색하고, 상품명을 자동으로 수집합니다.
*   **CSV 저장**: 수집된 데이터를 `products.csv` 파일로 저장합니다.
*   **GUI 지원**: `tkinter`를 이용한 GUI 프로그램 및 실행 파일(`.exe`)을 제공합니다.

## 설치 및 실행

### 소스 코드로 실행

1.  Python 3.x 설치
2.  필요한 라이브러리 설치
    ```bash
    pip install selenium pyperclip
    ```
3.  실행
    ```bash
    python test.py
    # 또는 GUI 버전 실행
    python gui_app.py
    ```

### 실행 파일(.exe)로 실행

`dist/NaverCrawler.exe` 파일을 실행하면 Python 설치 없이도 사용 가능합니다.

## 개발 환경

*   OS: Windows
*   Language: Python 3.12
*   Libraries: Selenium, Pyperclip, Tkinter, PyInstaller

## 주의사항

*   네이버의 보안 정책이나 웹사이트 구조 변경(DOM 변경) 시 코드가 작동하지 않을 수 있습니다.
*   과도한 크롤링은 계정 제한의 원인이 될 수 있습니다.
