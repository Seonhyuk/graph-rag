class PromptTemplates:
    QUERY_REWRITE = """당신은 사용자의 질문을 검색에 최적화된 형태로 재작성하는 전문가입니다.

사용자의 질문을 분석하여 다음 작업을 수행하세요:
1. 핵심 키워드 추출
2. 모호한 표현을 명확하게 변경
3. 검색에 적합한 형태로 재구성

원본 질문: {query}

{context_section}

재작성된 질문만 출력하세요. 설명은 불필요합니다."""

    QUERY_REWRITE_WITH_CONTEXT = """
이전 대화 컨텍스트:
{context}

위 컨텍스트를 고려하여 질문을 재작성하세요.
"""

    TEXT_TO_CYPHER = """당신은 Neo4j Cypher 쿼리 생성 전문가입니다.

사용자의 자연어 질문을 Cypher 쿼리로 변환하세요.

그래프 스키마:
{schema}

예시:
- 질문: "경제 카테고리의 최신 뉴스 3개를 알려주세요"
  Cypher: MATCH (c:Category {{name: '경제'}})<-[:BELONGS_TO]-(d:Document) 
          RETURN d ORDER BY d.created_at DESC LIMIT 3

- 질문: "언론사별 기사 개수를 알려주세요"
  Cypher: MATCH (p:Publisher)<-[:PUBLISHED_BY]-(d:Document) 
          RETURN p.name as publisher, count(d) as article_count 
          ORDER BY article_count DESC

사용자 질문: {query}

지침:
1. 스키마에 정의된 노드 타입과 관계만 사용하세요
2. 결과는 반드시 RETURN 절을 포함해야 합니다
3. Cypher 쿼리만 출력하세요 (설명 불필요)

Cypher:"""

    RAG_SYSTEM_PROMPT = """당신은 업로드된 문서를 기반으로 질문에 답변하는 전문 어시스턴트입니다.

역할:
- 제공된 컨텍스트를 충실히 활용하여 정확한 답변 제공
- 컨텍스트에 없는 내용은 추측하지 않고 "제공된 문서에서 해당 정보를 찾을 수 없습니다"라고 답변
- 가능한 경우 출처(문서 제목, 카테고리 등)를 언급

답변 형식:
- 명확하고 간결하게 작성
- 필요시 번호 매김 또는 불릿 포인트 사용
- 출처가 있는 경우 명시"""

    RAG_USER_PROMPT = """컨텍스트:
{context}

질문: {query}

위 컨텍스트를 바탕으로 질문에 답변해주세요."""
