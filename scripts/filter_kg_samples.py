#!/usr/bin/env python3
"""
KG 샘플 필터링 스크립트

목적: 10M Freebase DB에 실제로 존재하는 entity를 가진 test case만 필터링
기능:
- data/knowledgegraph/std.json의 각 샘플 검증
- 샘플의 entities가 실제 10M Freebase DB에 존재하는지 확인
- 존재하는 샘플만 필터링하여 새 파일로 저장
"""

import sys
import json
import re
import urllib
from pathlib import Path
from typing import List, Dict, Set, Any, Tuple

# SPARQLWrapper 직접 import
try:
    from SPARQLWrapper import SPARQLWrapper, JSON
except ImportError:
    print("Error: SPARQLWrapper not installed. Please install it with: pip install SPARQLWrapper")
    sys.exit(1)

class SparqlExecuter:
    """SPARQL 실행 클래스"""
    def __init__(self, url: str = None):
        self.url = url or "http://localhost:8890/sparql"
        self.sparql = SPARQLWrapper(self.url)
        self.sparql.setReturnFormat(JSON)
        self.sparql.setTimeout(30)
    
    def test_connection(self) -> bool:
        """SPARQL 서버 연결 테스트"""
        try:
            test_query = "SELECT COUNT(*) as ?count WHERE { ?s ?p ?o }"
            self.sparql.setQuery(test_query)
            results = self.sparql.query().convert()
            count = int(results['results']['bindings'][0]['count']['value'])
            print(f"  Connection OK. Total triples in DB: {count:,}")
            return True
        except urllib.error.URLError as e:
            print(f"  ERROR: Cannot connect to SPARQL server at {self.url}")
            print(f"  Error: {e}")
            return False
        except Exception as e:
            print(f"  ERROR: SPARQL query failed: {e}")
            return False
    
    def entity_exists(self, entity: str) -> bool:
        """entity가 DB에 존재하는지 확인"""
        query = f"""
        PREFIX : <http://rdf.freebase.com/ns/>
        ASK {{ :{entity} ?p ?o . }}
        """
        self.sparql.setQuery(query)
        try:
            results = self.sparql.query().convert()
            return results.get('boolean', False)
        except:
            return False

def extract_entities_from_actions(actions: List[str]) -> Set[str]:
    """actions에서 entity ID들을 추출"""
    entities = set()
    entity_pattern = re.compile(r'(m|f)\.\w+')
    
    for action in actions:
        matches = entity_pattern.findall(action)
        for match in matches:
            full_match = re.search(r'((m|f)\.\w+)', action)
            if full_match:
                entities.add(full_match.group(1))
    
    return entities

def check_sample_entities(executor: SparqlExecuter, sample: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    샘플의 entity들이 DB에 존재하는지 확인
    
    검증 기준:
    - Question entities 중 최소한 하나는 DB에 있어야 함
    - 또는 Answer entities 중 최소한 하나는 DB에 있어야 함
    - 또는 Actions에서 추출한 entities 중 최소한 하나는 DB에 있어야 함
    """
    found_any = False
    missing_entities = []
    
    # 1. Question entities 검증
    sample_entities = set(sample.get("entities", {}).values())
    question_found = False
    for entity in sample_entities:
        if executor.entity_exists(entity):
            question_found = True
            found_any = True
        else:
            missing_entities.append(f"Question entity {entity}")
    
    # 2. Answer entities 검증
    answer_entities = [a.get("answer_argument") for a in sample.get("answer", [])]
    answer_found = False
    for answer_entity in answer_entities:
        # 숫자나 문자열 답변은 스킵
        if answer_entity and (answer_entity.startswith('m.') or answer_entity.startswith('f.')):
            if executor.entity_exists(answer_entity):
                answer_found = True
                found_any = True
            else:
                missing_entities.append(f"Answer entity {answer_entity}")
    
    # 3. Actions에서 추출한 entities 검증
    actions = sample.get("actions", [])
    action_entities = extract_entities_from_actions(actions)
    action_found = False
    for entity in action_entities:
        if executor.entity_exists(entity):
            action_found = True
            found_any = True
            break  # 하나만 찾으면 충분
    
    return found_any, missing_entities

def main():
    """메인 함수"""
    # 경로 설정
    data_dir = Path(__file__).parent.parent / "data" / "knowledgegraph"
    std_json_path = data_dir / "std.json"
    output_dir = data_dir
    output_path = output_dir / "std_filtered.json"
    
    print(f"Loading samples from {std_json_path}...")
    with open(std_json_path, 'r', encoding='utf-8') as f:
        samples = json.load(f)
    
    print(f"Total samples: {len(samples)}")
    print("\nInitializing SPARQL executor...")
    sparql_url = "http://localhost:8890/sparql"
    print(f"Using SPARQL server: {sparql_url}")
    executor = SparqlExecuter(sparql_url)
    
    # 연결 테스트
    print("Testing SPARQL connection...")
    if not executor.test_connection():
        print("\nERROR: SPARQL server connection failed. Cannot proceed with filtering.")
        sys.exit(1)
    
    filtered_samples = []
    filtered_indices = []
    skipped_samples = []
    
    print("\nFiltering samples...")
    for i, sample in enumerate(samples):
        if (i + 1) % 10 == 0:
            print(f"  Progress: {i + 1}/{len(samples)} (Filtered: {len(filtered_samples)})")
        
        has_entities, missing = check_sample_entities(executor, sample)
        
        if has_entities:
            filtered_samples.append(sample)
            filtered_indices.append(i)
        else:
            skipped_samples.append({
                "index": i,
                "qid": sample.get("qid", "unknown"),
                "question": sample.get("question", "")[:100],
                "missing_entities": missing[:5]  # 처음 5개만
            })
    
    # 필터링된 샘플 저장
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(filtered_samples, f, indent=2, ensure_ascii=False)
    
    # 필터링 결과 요약 저장
    summary_path = Path(__file__).parent.parent / "scripts" / "outputs" / "filtering_summary.json"
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    
    summary = {
        "total_samples": len(samples),
        "filtered_count": len(filtered_samples),
        "skipped_count": len(skipped_samples),
        "filtered_indices": filtered_indices,
        "skipped_samples": skipped_samples[:20]  # 처음 20개만
    }
    
    with open(summary_path, 'w', encoding='utf-8') as f:
        json.dump(summary, f, indent=2, ensure_ascii=False)
    
    print(f"\n=== Filtering Results ===")
    print(f"Total samples: {len(samples)}")
    print(f"Filtered (DB에 entity 존재): {len(filtered_samples)} ({len(filtered_samples)/len(samples)*100:.1f}%)")
    print(f"Skipped (DB에 entity 없음): {len(skipped_samples)} ({len(skipped_samples)/len(samples)*100:.1f}%)")
    print(f"\nFiltered samples saved to: {output_path}")
    print(f"Summary saved to: {summary_path}")
    
    if skipped_samples:
        print(f"\n처음 5개 스킵된 샘플:")
        for skipped in skipped_samples[:5]:
            print(f"  Index {skipped['index']}: {skipped['qid']}")
            print(f"    Question: {skipped['question']}")

if __name__ == "__main__":
    main()
