import os
import json
from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

# 역할: 현재 스크립트 위치 기준 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATE_DIR = os.path.join(BASE_DIR, "templates")
DATA_DIR = os.path.join(BASE_DIR, "data")

# 역할: FastAPI 웹 서버 앱 초기화
app = FastAPI(title="Knowledge Tree Viewer")

# 역할: 템플릿 디렉토리 설정 (절대 경로)
templates = Jinja2Templates(directory=TEMPLATE_DIR)

@app.get("/view/{tree_uuid}", response_class=HTMLResponse)
async def view_tree(request: Request, tree_uuid: str):
    # 역할: 요청된 UUID에 해당하는 JSON 파일 경로 확인 (절대 경로)
    file_path = os.path.join(DATA_DIR, f"{tree_uuid}.json")
    
    if not os.path.exists(file_path):
        # 역할: 파일이 없을 경우 에러 메시지 반환
        return HTMLResponse("<h1>404 - 트리를 찾을 수 없습니다.</h1>", status_code=404)
        
    try:
        # 역할: JSON 파일 읽어오기
        with open(file_path, "r", encoding="utf-8") as f:
            tree_data = json.load(f)
            
        # 역할: view.html 템플릿에 데이터 주입하여 렌더링
        return templates.TemplateResponse(
            "view.html", 
            {
                "request": request, 
                "topic": tree_data.get("topic", "Unknown"), 
                "nodes": json.dumps(tree_data.get("nodes", []))
            }
        )
    except Exception as e:
        # 역할: 파일 읽기 실패 시 에러 처리
        return HTMLResponse(f"<h1>500 - 내부 서버 오류</h1><p>{str(e)}</p>", status_code=500)

if __name__ == "__main__":
    import uvicorn
    # 역할: uvicorn을 사용하여 FastAPI 앱 실행 (기본 포트 8000)
    # reload=True는 코드 수정 후 자동 재시작을 지원하지만, 
    # 때로는 Windows에서 포트 점유 문제가 생길 수 있어 기본 실행 방식으로 설정합니다.
    uvicorn.run(app, host="0.0.0.0", port=8000)
