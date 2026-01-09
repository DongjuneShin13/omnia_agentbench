"""
샘플과 관련된 트리플만 추출하여 작은 DB 생성

사용법:
    python scripts/extract_sample_related_triples.py --sparql_url http://localhost:8890/sparql --output sample_subset.nt
"""

import json
import argparse
import requests
from typing import Set, List, Dict
from SPARQLWrapper import SPARQLWrapper, JSON
from tqdm import tqdm


def extract_entities_from_samples(data_file: str) -> Set[str]:
    """샘플 파일에서 모든 엔티티 추출"""
    entities = set()
    
    with open(data_file, 'r', encoding='utf-8') as f:
        samples = json.load(f)
    
    for sample in samples:
        # 질문에 명시된 엔티티
        if 'entities' in sample:
            entities.update(sample['entities'])
        
        # 정답 엔티티
        if 'answer' in sample:
            for ans in sample['answer']:
                if 'answer_argument' in ans:
                    entities.add(ans['answer_argument'])
    
    return entities


def get_related_entities(sparql_url: str, seed_entities: Set[str], depth: int = 2) -> Set[str]:
    """
    시드 엔티티와 관련된 모든 엔티티를 BFS로 탐색
    
    Args:
        sparql_url: SPARQL 엔드포인트 URL
        seed_entities: 시작 엔티티 집합
        depth: 탐색 깊이 (1 = 직접 연결, 2 = 2단계 연결 등)
    
    Returns:
        관련된 모든 엔티티 집합
    """
    sparql = SPARQLWrapper(sparql_url)
    sparql.setReturnFormat(JSON)
    
    all_entities = set(seed_entities)
    current_level = set(seed_entities)
    
    print(f"시드 엔티티 수: {len(seed_entities)}")
    
    for d in range(depth):
        print(f"\n깊이 {d+1} 탐색 중...")
        next_level = set()
        
        # 배치로 처리 (SPARQL 쿼리 길이 제한 고려)
        batch_size = 100
        entities_list = list(current_level)
        
        for i in tqdm(range(0, len(entities_list), batch_size), desc=f"  배치 처리"):
            batch = entities_list[i:i+batch_size]
            
            # IN 절로 여러 엔티티를 한 번에 쿼리
            entities_str = ' '.join([f'<http://rdf.freebase.com/ns/{e}>' for e in batch])
            
            query = f"""
            PREFIX ns: <http://rdf.freebase.com/ns/>
            SELECT DISTINCT ?entity
            WHERE {{
                {{
                    ?entity ?p {entities_str} .
                }}
                UNION
                {{
                    {entities_str} ?p ?entity .
                }}
            }}
            LIMIT 10000
            """
            
            try:
                sparql.setQuery(query)
                results = sparql.query().convert()
                
                for result in results["results"]["bindings"]:
                    entity_uri = result["entity"]["value"]
                    # Freebase URI에서 엔티티 ID 추출
                    if "/ns/" in entity_uri:
                        entity_id = entity_uri.split("/ns/")[-1]
                        if entity_id not in all_entities:
                            next_level.add(entity_id)
                            all_entities.add(entity_id)
            except Exception as e:
                print(f"  쿼리 오류 (배치 {i//batch_size + 1}): {e}")
                continue
        
        print(f"  깊이 {d+1}에서 발견된 새 엔티티: {len(next_level)}개")
        current_level = next_level
        
        if not next_level:
            break
    
    print(f"\n총 관련 엔티티 수: {len(all_entities)}")
    return all_entities


def extract_triples_for_entities(sparql_url: str, entities: Set[str], output_file: str):
    """
    주어진 엔티티와 관련된 모든 트리플 추출
    
    Args:
        sparql_url: SPARQL 엔드포인트 URL
        entities: 엔티티 집합
        output_file: 출력 NT 파일 경로
    """
    sparql = SPARQLWrapper(sparql_url)
    sparql.setReturnFormat(JSON)
    
    print(f"\n트리플 추출 중... (엔티티 수: {len(entities)})")
    
    batch_size = 50  # SPARQL 쿼리 길이 제한 고려
    entities_list = list(entities)
    total_triples = 0
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for i in tqdm(range(0, len(entities_list), batch_size), desc="트리플 추출"):
            batch = entities_list[i:i+batch_size]
            
            # 배치의 엔티티들
            entities_str = ' '.join([f'<http://rdf.freebase.com/ns/{e}>' for e in batch])
            
            query = f"""
            PREFIX ns: <http://rdf.freebase.com/ns/>
            CONSTRUCT {{
                ?s ?p ?o
            }}
            WHERE {{
                {{
                    ?s ?p ?o .
                    FILTER (?s IN ({entities_str}) || ?o IN ({entities_str}))
                }}
            }}
            LIMIT 100000
            """
            
            try:
                sparql.setQuery(query)
                # CONSTRUCT 쿼리는 직접 RDF를 반환하므로 다른 방식 필요
                # 대신 SELECT로 트리플을 가져와서 NT 형식으로 변환
                query_select = f"""
                PREFIX ns: <http://rdf.freebase.com/ns/>
                SELECT ?s ?p ?o
                WHERE {{
                    {{
                        ?s ?p ?o .
                        FILTER (?s IN ({entities_str}) || ?o IN ({entities_str}))
                    }}
                }}
                LIMIT 100000
                """
                
                sparql.setQuery(query_select)
                results = sparql.query().convert()
                
                for result in results["results"]["bindings"]:
                    s = result["s"]["value"]
                    p = result["p"]["value"]
                    o = result["o"]["value"]
                    
                    # NT 형식으로 변환
                    # 객체가 URI인지 리터럴인지 확인
                    if o.startswith("http://"):
                        f.write(f"<{s}> <{p}> <{o}> .\n")
                    else:
                        # 리터럴 처리 (따옴표 이스케이프)
                        o_escaped = o.replace('"', '\\"')
                        f.write(f'<{s}> <{p}> "{o_escaped}" .\n')
                    
                    total_triples += 1
                    
            except Exception as e:
                print(f"  쿼리 오류 (배치 {i//batch_size + 1}): {e}")
                continue
    
    print(f"\n총 추출된 트리플 수: {total_triples:,}")
    print(f"출력 파일: {output_file}")


def main():
    parser = argparse.ArgumentParser(description='샘플과 관련된 트리플만 추출')
    parser.add_argument('--data_file', type=str, 
                       default='data/knowledgegraph/std_filtered.json',
                       help='샘플 데이터 파일')
    parser.add_argument('--sparql_url', type=str,
                       default='http://localhost:8890/sparql',
                       help='SPARQL 엔드포인트 URL')
    parser.add_argument('--output', type=str,
                       default='data/knowledgegraph/sample_subset.nt',
                       help='출력 NT 파일 경로')
    parser.add_argument('--depth', type=int, default=2,
                       help='엔티티 탐색 깊이 (기본값: 2)')
    parser.add_argument('--skip_expansion', action='store_true',
                       help='엔티티 확장 건너뛰기 (샘플의 엔티티만 사용)')
    
    args = parser.parse_args()
    
    print("=" * 60)
    print("샘플 관련 트리플 추출 도구")
    print("=" * 60)
    
    # 1. 샘플에서 엔티티 추출
    print("\n[1단계] 샘플에서 엔티티 추출 중...")
    seed_entities = extract_entities_from_samples(args.data_file)
    print(f"추출된 엔티티 수: {len(seed_entities)}")
    
    # 2. 관련 엔티티 확장 (선택적)
    if not args.skip_expansion:
        print("\n[2단계] 관련 엔티티 탐색 중...")
        all_entities = get_related_entities(args.sparql_url, seed_entities, depth=args.depth)
    else:
        print("\n[2단계] 엔티티 확장 건너뛰기")
        all_entities = seed_entities
    
    # 3. 트리플 추출
    print("\n[3단계] 트리플 추출 중...")
    extract_triples_for_entities(args.sparql_url, all_entities, args.output)
    
    print("\n" + "=" * 60)
    print("완료!")
    print("=" * 60)
    print(f"\n출력 파일 크기 확인:")
    print(f"  ls -lh {args.output}")


if __name__ == "__main__":
    main()
