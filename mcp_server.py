import json
import uuid
import logging
import os
from pydantic import BaseModel, Field
from typing import Optional, List
from mcp.server.fastmcp import FastMCP

# 역할: 현재 스크립트 파일이 위치한 디렉토리 찾기 (절대 경로)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# 역할: 로깅 설정
logging.basicConfig(
    filename=os.path.join(BASE_DIR, 'mcp_app.log'),
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

# 역할: FastMCP 서버 초기화
mcp = FastMCP("KnowledgeTree")

# 역할: 데이터를 저장할 디렉토리 보장
DATA_DIR = os.path.join(BASE_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

# ====== [스키마 강제 영역] ======
# 역할: LLM이 대화 흐름을 스스로 평가해 노드를 선형(Main)으로 할지 가지(Branch)로 칠지 강제하는 프롬프트
class Node(BaseModel):
    id: str = Field(description="노드의 고유 ID (문자열)")
    label: str = Field(
        description="사용자의 질문이나 대화 주제를 짧게 요약한 핵심 제목 (예: 'MCP 연결 방법?'). 1개의 대화 턴(질문+답변)을 대표해야 합니다."
    )
    summary: str = Field(
        description="해당 턴에 대한 AI의 답변 내용 상세 구조화 요약. (마우스 오버 툴팁용)"
    )
    parent_id: Optional[str] = Field(
        None, 
        description=(
            "부모 노드의 고유 ID (루트 노드는 null). 다음 규칙을 무조건 따르세요:\n"
            "1. 메인 스트림(Main Stream): 질문이 원래 대화 목적을 향해 순차적으로 나아가면 직전 본론 노드를 부모로 삼아 일렬 연결.\n"
            "2. 곁가지 파생(Side Branch): 특정 단어 뜻을 묻거나 쌩뚱맞은 질문으로 빠지면, 해당 질문이 촉발된 메인 노드의 자식으로 분기 처리. 딴소리 후 다시 본론으로 질문하면 과거의 메인 노드에 이어붙일 것.\n"
            "3. 다중 선택지 파생: 하나의 AI 대답 안에 여러 방법(방법1, 방법2)이 제시될 경우, 해당 대답 턴(부모)에서 여러 개의 방법 노드(자식)들로 각각 파생시킬 것."
        )
    )

# 역할: 지식 트리 생성 도구 정의
@mcp.tool()
def create_knowledge_tree(topic: str, nodes: list[Node]) -> str:
    """
    LLM과 사용자가 나눈 지금까지의 전체 대화 맥락을 기반으로 지식 트리를 생성합니다.
    주의사항: 1개의 대화 턴(1 질문 + 1 답변)은 무조건 하나의 노드로 구성해야 하며, 임의로 문장마다 분할하지 마세요.
    """
    logging.info(f"Tool call received! Topic: {topic}, Node count: {len(nodes)}")
    
    try:
        # 고유한 식별자 생성
        tree_uuid = str(uuid.uuid4())
        
        # Pydantic 모델 리스트를 JSON 직렬화 가능한 딕셔너리로 변환
        serialized_nodes = [node.model_dump() for node in nodes]
        
        # 데이터 구성
        data = {
            "topic": topic,
            "nodes": serialized_nodes
        }
        
        file_path = os.path.join(DATA_DIR, f"{tree_uuid}.json")
        
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
            
        logging.info(f"Successfully created knowledge tree: {tree_uuid}")
        
        return f"지식 트리가 성공적으로 생성되었습니다. 사용자가 다음 링크를 클릭하여 무한 캔버스에서 트리를 볼 수 있게 안내해 주세요: http://localhost:8000/view/{tree_uuid}"
    
    except Exception as e:
        logging.error(f"Error creating knowledge tree: {str(e)}")
        return f"지식 트리 생성 중 오류가 발생했습니다: {str(e)}"

if __name__ == "__main__":
    mcp.run()
