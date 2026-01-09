"""
샘플과 관련된 트리플만 추출하여 작은 DB 생성

사용법:
    python scripts/extract_sample_triples.py
    python scripts/extract_sample_triples.py --depth 1 --output sample_minimal.nt
"""

import json
import argparse
from typing import Set, List
from SPARQLWrapper import SPARQLWrapper, JSON
from tqdm import tqdm
import os


def extract_all_entities_from_samples(data_file: str) -> Set[str]:
    """샘플 파일에서 모든 엔티티 추출 (질문 엔티티 + 정답 엔티티)"""
    entities = set()
    
    print(f"샘플 파일 읽는 중: {data_file}")
    with open(data_file, 'r', encoding='utf-8') as f:
        samples = json.load(f)
    
    print(f"총 샘플 수: {len(samples)}")
    
    for sample in tqdm(samples, desc="엔티티 추출"):
        # 질문에 명시된 엔티티
        if 'entities' in sample:
            if isinstance(sample['entities'], dict):
                entities.update(sample['entities'].values())
            elif isinstance(sample['entities'], list):
                entities.update(sample['entities'])
        
        # 정답 엔티티
        if 'answer' in sample:
            for ans in sample['answer']:
                if 'answer_argument' in ans:
                    arg = ans['answer_argument']
                    # 엔티티 ID인 경우만 추가 (m.으로 시작)
                    if isinstance(arg, str) and arg.startswith('m.'):
                        entities.add(arg)
    
    return entities


def extract_triples_batch(sparql: SPARQLWrapper, entities: List[str], batch_size: int = 50) -> List[tuple]:
    """배치로 트리플 추출"""
    all_triples = []
    entities_list = list(entities)
    
    for i in range(0, len(entities_list), batch_size):
        batch = entities_list[i:i+batch_size]
        
        # SPARQL IN 절 생성
        entities_uris = [f'<http://rdf.freebase.com/ns/{e}>' for e in batch]
        entities_str = ' '.join(entities_uris)
        
        query = f"""
        PREFIX ns: <http://rdf.freebase.com/ns/>
        SELECT DISTINCT ?s ?p ?o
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
            results = sparql.query().convert()
            
            for result in results["results"]["bindings"]:
                s = result["s"]["value"]
                p = result["p"]["value"]
                o = result["o"]["value"]
                all_triples.append((s, p, o))
                
        except Exception as e:
            print(f"  배치 {i//batch_size + 1} 오류: {e}")
            continue
    
    return all_triples


def expand_entities_one_hop(sparql: SPARQLWrapper, seed_entities: Set[str]) -> Set[str]:
    """1단계 확장: 시드 엔티티와 직접 연결된 엔티티 추가"""
    expanded = set(seed_entities)
    
    print(f"\n1단계 확장 중... (시드: {len(seed_entities)}개)")
    
    batch_size = 100
    entities_list = list(seed_entities)
    
    for i in tqdm(range(0, len(entities_list), batch_size), desc="  확장"):
        batch = entities_list[i:i+batch_size]
        entities_uris = [f'<http://rdf.freebase.com/ns/{e}>' for e in batch]
        entities_str = ' '.join(entities_uris)
        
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
        LIMIT 50000
        """
        
        try:
            sparql.setQuery(query)
            results = sparql.query().convert()
            
            for result in results["results"]["bindings"]:
                entity_uri = result["entity"]["value"]
                if "/ns/" in entity_uri:
                    entity_id = entity_uri.split("/ns/")[-1]
                    if entity_id not in expanded:
                        expanded.add(entity_id)
        except Exception as e:
            print(f"    배치 {i//batch_size + 1} 오류: {e}")
            continue
    
    print(f"  확장 후: {len(expanded)}개 엔티티 (+{len(expanded) - len(seed_entities)}개)")
    return expanded


def write_nt_file(triples: List[tuple], output_file: str):
    """트리플을 NT 형식으로 저장"""
    print(f"\nNT 파일 작성 중: {output_file}")
    
    with open(output_file, 'w', encoding='utf-8') as f:
        for s, p, o in tqdm(triples, desc="  작성"):
            # 객체가 URI인지 리터럴인지 확인
            if o.startswith("http://"):
                f.write(f"<{s}> <{p}> <{o}> .\n")
            else:
                # 리터럴 처리
                o_escaped = o.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n')
                f.write(f'<{s}> <{p}> "{o_escaped}" .\n')


def main():
    parser = argparse.ArgumentParser(
        description='샘플과 관련된 트리플만 추출하여 작은 DB 생성',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
예제:
  # 기본 실행 (depth=1, 직접 연결만)
  python scripts/extract_sample_triples.py
  
  # 2단계 확장
  python scripts/extract_sample_triples.py --depth 2
  
  # 확장 없이 샘플 엔티티만
  python scripts/extract_sample_triples.py --depth 0
  
  # 출력 파일 지정
  python scripts/extract_sample_triples.py --output data/knowledgegraph/sample_db.nt
        """
    )
    
    parser.add_argument('--data_file', type=str,
                       default='data/knowledgegraph/std_filtered.json',
                       help='샘플 데이터 파일 (기본값: std_filtered.json)')
    parser.add_argument('--sparql_url', type=str,
                       default='http://localhost:8890/sparql',
                       help='SPARQL 엔드포인트 URL')
    parser.add_argument('--output', type=str,
                       default='data/knowledgegraph/sample_subset.nt',
                       help='출력 NT 파일 경로')
    parser.add_argument('--depth', type=int, default=1,
                       help='엔티티 확장 깊이 (0=확장 없음, 1=1단계, 2=2단계)')
    parser.add_argument('--batch_size', type=int, default=50,
                       help='SPARQL 쿼리 배치 크기')
    
    args = parser.parse_args()
    
    print("=" * 70)
    print("샘플 관련 트리플 추출 도구")
    print("=" * 70)
    print(f"\n설정:")
    print(f"  샘플 파일: {args.data_file}")
    print(f"  SPARQL URL: {args.sparql_url}")
    print(f"  출력 파일: {args.output}")
    print(f"  확장 깊이: {args.depth}")
    print()
    
    # SPARQL 연결
    sparql = SPARQLWrapper(args.sparql_url)
    sparql.setReturnFormat(JSON)
    
    # 1. 샘플에서 엔티티 추출
    print("[1단계] 샘플에서 엔티티 추출")
    seed_entities = extract_all_entities_from_samples(args.data_file)
    print(f"  추출된 엔티티 수: {len(seed_entities):,}")
    
    # 2. 엔티티 확장 (선택적)
    if args.depth > 0:
        print(f"\n[2단계] 엔티티 확장 (깊이: {args.depth})")
        all_entities = seed_entities
        for d in range(args.depth):
            all_entities = expand_entities_one_hop(sparql, all_entities)
    else:
        print("\n[2단계] 엔티티 확장 건너뛰기")
        all_entities = seed_entities
    
    # 3. 트리플 추출
    print(f"\n[3단계] 트리플 추출 (엔티티: {len(all_entities):,}개)")
    triples = extract_triples_batch(sparql, list(all_entities), batch_size=args.batch_size)
    print(f"  추출된 트리플 수: {len(triples):,}")
    
    # 4. NT 파일로 저장
    print(f"\n[4단계] NT 파일 저장")
    os.makedirs(os.path.dirname(args.output), exist_ok=True)
    write_nt_file(triples, args.output)
    
    # 파일 크기 확인
    file_size = os.path.getsize(args.output) / (1024 * 1024)  # MB
    print(f"\n" + "=" * 70)
    print("완료!")
    print("=" * 70)
    print(f"\n출력 파일:")
    print(f"  경로: {args.output}")
    print(f"  크기: {file_size:.2f} MB")
    print(f"  트리플 수: {len(triples):,}")
    print(f"\n사용 방법:")
    print(f"  1. Virtuoso에 로드:")
    print(f"     docker exec -i virtuoso-full isql-v < <(echo 'ld_dir(''/path/to/data'', ''sample_subset.nt'', ''http://rdf.freebase.com/ns/''); rdf_loader_run();')")
    print(f"  2. 또는 기존 DB와 교체")


if __name__ == "__main__":
    main()
