From Vincent, Dear Theo — 웹사이트 + ComfyUI 폴더 연결
======================================================

이 폴더 구성
  index.html      웹페이지 (첫 화면 스케치 + 모눈종이 위 편지들)
  paper.jpg       모눈종이 배경
  sketch.webp     첫 화면의 파란 잉크 스케치
  *.woff2         폰트들 (편지 손글씨 Homemade Apple, 제목 Baskerville 등)
  sync_loop.py    ComfyUI output\loop 폴더 -> 웹사이트 loop 폴더로 옮겨주는 스크립트

1) 처음 한 번
   pip install pillow

2) 폴더 내용을 웹사이트로 옮기기 (이 폴더에서 PowerShell 열고)
   python sync_loop.py
   -> loop\ 폴더에 그림(.webp)과 manifest.json 이 생겨요.
   예전 프롬프트로 만든 앞쪽 10개를 빼고 싶으면:
   python sync_loop.py --skip 10

3) 내 컴퓨터에서 보기
   python -m http.server 8000
   브라우저에서 http://localhost:8000 열기
   (index.html 을 그냥 더블클릭하면 편지를 못 불러와요. 꼭 위처럼 서버로 여세요.)

4) ComfyUI 돌리는 동안 실시간으로
   python sync_loop.py --watch
   -> 새 그림/편지가 생길 때마다 자동으로 추가되고,
      열려 있는 웹페이지는 20초마다 새 편지를 아래에 붙여요.

5) 사이트(GitHub)에 자동으로 올리기
   이 폴더를 포트폴리오 repo 안(예: Website\dear-theo\)에 두고:
   python sync_loop.py --watch --push
   -> 새 편지가 생기면 5분마다 git commit + push 해요. (--push-every 2 로 간격 조절)
   push 후 사이트에 보이기까지 1~2분 걸릴 수 있어요.
