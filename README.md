# AI 대화 트리 (Knowledge Tree Viewer)

이 프로젝트는 AI와의 대화를 시각적인 트리 구조로 관리하고 보여주는 도구입니다.

## 주요 기능
- **MCP Server**: LLM이 대화 흐름을 분석하여 노드와 엣지를 생성합니다.
- **FastAPI Web Server**: 생성된 지식 트리를 무한 캔버스 형태로 웹에서 시각화합니다.
- **동적 분기**: 대화의 맥락에 따라 메인 스트림과 곁가지를 자동으로 구분하여 레이아웃을 구성합니다.

## 프로젝트 구조
- `mcp_server.py`: 대화 분석 및 트리 데이터 생성을 담당하는 MCP 서버.
- `web_server.py`: 트리 시각화를 위한 FastAPI 기반 웹 서버.
- `templates/view.html`: Cytoscape.js를 이용한 시각화 프런트엔드.
- `data/`: 생성된 트리 데이터(JSON)가 저장되는 폴더.

## 실행 방법
1. **MCP 서버 실행**: `python mcp_server.py`
2. **웹 서버 실행**: `python web_server.py`
3. 웹 브라우저에서 서버가 안내하는 URL로 접속하여 트리를 확인합니다.

## 기술 스택
- Backend: Python (FastAPI, FastMCP)
- Frontend: HTML/JS, Cytoscape.js
- Visualization: Infinite Canvas Style with Dagre Layout
