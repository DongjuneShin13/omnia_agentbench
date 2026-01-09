#!/usr/bin/env python3
"""
실험 결과 비교 분석 및 Action 미감지 원인 분석 통합 스크립트

목적: 실험 결과 비교 분석과 action 미감지 원인 분석을 통합 수행
비교 대상:
- 10M + Llama 3.1-8B (outputs/2026-01-07-06-45-36)
- 10M + Gemma 27B (outputs/2026-01-08-10-39-43)
- GPT-3.5-turbo (gpt-3.5-turbo/kg-std)
"""

import sys
import json
import re
from pathlib import Path
from typing import List, Dict, Any, Set, Tuple
from collections import defaultdict, Counter

# UTF-8 출력 설정
if sys.stdout.encoding != 'utf-8':
    import codecs
    sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

def load_overall_json(path: Path) -> Dict[str, Any]:
    """overall.json 파일 로드"""
    if not path.exists():
        return None
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)

def load_runs_jsonl(path: Path) -> List[Dict[str, Any]]:
    """runs.jsonl 파일 로드 (스트리밍 방식)"""
    if not path.exists():
        return []
    data = []
    with open(path, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    data.append(json.loads(line))
                except json.JSONDecodeError as e:
                    print(f"Warning: JSON decode error in {path}: {e}")
    return data

def extract_action_patterns(content: str) -> Dict[str, Any]:
    """agent 응답에서 action 패턴 추출"""
    patterns = {
        'action_colon': False,  # "Action:" 형식
        'numbered_list': False,  # "1. get_relations(...)" 형식
        'function_calls': [],    # 함수 호출 목록
        'final_answer': False,   # "Final Answer:" 형식
        'has_thought': False,    # "Thought:" 포함 여부
    }
    
    # Action: 형식 확인
    if re.search(r'Action\s*:', content, re.IGNORECASE):
        patterns['action_colon'] = True
    
    # 번호 목록 형식 확인
    if re.search(r'\d+\.\s*\w+\(', content):
        patterns['numbered_list'] = True
    
    # 함수 호출 추출
    function_calls = re.findall(r'(\w+)\([^)]*\)', content)
    patterns['function_calls'] = function_calls[:10]  # 최대 10개만
    
    # Final Answer 확인
    if re.search(r'Final\s+Answer\s*:', content, re.IGNORECASE):
        patterns['final_answer'] = True
    
    # Thought 확인
    if re.search(r'Thought\s*:', content, re.IGNORECASE):
        patterns['has_thought'] = True
    
    return patterns

def analyze_action_detection_failure(sample: Dict[str, Any]) -> Dict[str, Any]:
    """action 미감지 원인 분석"""
    result = {
        'has_actions': False,
        'action_count': 0,
        'status': sample.get('output', {}).get('status', 'unknown'),
        'agent_messages': [],
        'action_patterns': [],
        'failure_reasons': [],
    }
    
    output = sample.get('output', {})
    result['has_actions'] = len(output.get('result', {}).get('actions', [])) > 0
    result['action_count'] = len(output.get('result', {}).get('actions', []))
    
    # 히스토리에서 agent 메시지 추출
    history = output.get('history', [])
    agent_messages = [msg for msg in history if msg.get('role') == 'agent']
    result['agent_messages'] = agent_messages
    
    # 각 agent 메시지의 패턴 분석
    for msg in agent_messages:
        content = msg.get('content', '')
        patterns = extract_action_patterns(content)
        result['action_patterns'].append(patterns)
    
    # 실패 원인 분석
    if not result['has_actions'] and agent_messages:
        last_msg = agent_messages[-1].get('content', '')
        patterns = extract_action_patterns(last_msg)
        
        if not patterns['action_colon'] and not patterns['numbered_list']:
            result['failure_reasons'].append('no_action_format')
        if patterns['numbered_list'] and not patterns['action_colon']:
            result['failure_reasons'].append('numbered_list_not_parsed')
        if 'USER:' in last_msg or 'AGENT:' in last_msg:
            result['failure_reasons'].append('prompter_prefix_in_response')
        if not patterns['function_calls']:
            result['failure_reasons'].append('no_function_calls')
    
    return result

def compare_overall_results(experiments: Dict[str, Dict[str, Any]]) -> Dict[str, Any]:
    """overall.json 결과 비교"""
    comparison = {
        'total_samples': {},
        'status_distribution': {},
        'average_history_length': {},
        'custom_metrics': {},
    }
    
    for exp_name, exp_data in experiments.items():
        overall = exp_data.get('overall')
        if overall:
            comparison['total_samples'][exp_name] = overall.get('total', 0)
            comparison['average_history_length'][exp_name] = overall.get('validation', {}).get('average_history_length', 0)
            
            # 상태 분포
            validation = overall.get('validation', {})
            comparison['status_distribution'][exp_name] = {
                'completed': validation.get('completed', 0),
                'task_limit_reached': validation.get('task limit reached', 0),
                'agent_context_limit': validation.get('agent context limit', 0),
                'agent_invalid_action': validation.get('agent invalid action', 0),
            }
            
            # 커스텀 메트릭
            comparison['custom_metrics'][exp_name] = overall.get('custom', {})
    
    return comparison

def compare_runs_results(experiments: Dict[str, List[Dict[str, Any]]]) -> Dict[str, Any]:
    """runs.jsonl 결과 비교"""
    comparison = {
        'action_statistics': {},
        'zero_action_samples': {},
        'action_detection_failures': {},
        'response_patterns': {},
    }
    
    for exp_name, runs_data in experiments.items():
        if not runs_data:
            continue
        
        # 액션 통계
        action_counts = [len(run.get('output', {}).get('result', {}).get('actions', [])) for run in runs_data]
        comparison['action_statistics'][exp_name] = {
            'total_samples': len(runs_data),
            'avg_actions': sum(action_counts) / len(action_counts) if action_counts else 0,
            'max_actions': max(action_counts) if action_counts else 0,
            'min_actions': min(action_counts) if action_counts else 0,
            'zero_action_count': sum(1 for count in action_counts if count == 0),
        }
        
        # 액션이 0개인 샘플
        zero_action_indices = [i for i, run in enumerate(runs_data) 
                               if len(run.get('output', {}).get('result', {}).get('actions', [])) == 0]
        comparison['zero_action_samples'][exp_name] = zero_action_indices[:20]  # 처음 20개만
        
        # Action 미감지 원인 분석 (처음 10개 샘플만)
        failures = []
        for idx in zero_action_indices[:10]:
            failure_analysis = analyze_action_detection_failure(runs_data[idx])
            failures.append({
                'index': idx,
                'analysis': failure_analysis
            })
        comparison['action_detection_failures'][exp_name] = failures
        
        # 응답 패턴 분석
        patterns_summary = {
            'action_colon_count': 0,
            'numbered_list_count': 0,
            'prompter_prefix_count': 0,
            'function_calls_count': 0,
        }
        
        for run in runs_data[:50]:  # 처음 50개 샘플만 분석
            history = run.get('output', {}).get('history', [])
            agent_messages = [msg for msg in history if msg.get('role') == 'agent']
            for msg in agent_messages:
                content = msg.get('content', '')
                patterns = extract_action_patterns(content)
                if patterns['action_colon']:
                    patterns_summary['action_colon_count'] += 1
                if patterns['numbered_list']:
                    patterns_summary['numbered_list_count'] += 1
                if 'USER:' in content or 'AGENT:' in content:
                    patterns_summary['prompter_prefix_count'] += 1
                if patterns['function_calls']:
                    patterns_summary['function_calls_count'] += 1
        
        comparison['response_patterns'][exp_name] = patterns_summary
    
    return comparison

def main():
    """메인 함수"""
    base_dir = Path(__file__).parent.parent
    
    # 실험 경로 정의
    experiments = {
        'llama_10m': {
            'overall_path': base_dir / 'outputs' / '2026-01-07-06-45-36' / 'http_llm' / 'kg-std' / 'overall.json',
            'runs_path': base_dir / 'outputs' / '2026-01-07-06-45-36' / 'http_llm' / 'kg-std' / 'runs.jsonl',
        },
        'gemma_10m': {
            'overall_path': base_dir / 'outputs' / '2026-01-08-10-39-43' / 'http_llm' / 'kg-std' / 'overall.json',
            'runs_path': base_dir / 'outputs' / '2026-01-08-10-39-43' / 'http_llm' / 'kg-std' / 'runs.jsonl',
        },
        'gpt35': {
            'overall_path': base_dir / 'gpt-3.5-turbo' / 'kg-std' / 'overall.json',
            'runs_path': base_dir / 'gpt-3.5-turbo' / 'kg-std' / 'runs.jsonl',
        },
    }
    
    print("=== 실험 결과 비교 분석 ===\n")
    
    # 데이터 로드
    print("데이터 로드 중...")
    loaded_experiments = {}
    overall_data = {}
    
    for exp_name, paths in experiments.items():
        print(f"  {exp_name} 로드 중...")
        overall = load_overall_json(paths['overall_path'])
        runs = load_runs_jsonl(paths['runs_path'])
        
        overall_data[exp_name] = overall
        loaded_experiments[exp_name] = runs
        
        print(f"    overall.json: {'✓' if overall else '✗'}")
        print(f"    runs.jsonl: {len(runs)} 샘플")
    
    # overall.json 비교
    print("\n=== Overall 결과 비교 ===")
    overall_comparison = compare_overall_results({name: {'overall': overall_data[name]} 
                                                  for name in overall_data})
    
    print(f"\n총 샘플 수:")
    for exp_name, total in overall_comparison['total_samples'].items():
        print(f"  {exp_name}: {total}")
    
    print(f"\n평균 히스토리 길이:")
    for exp_name, avg_len in overall_comparison['average_history_length'].items():
        print(f"  {exp_name}: {avg_len:.1f}")
    
    print(f"\n상태 분포:")
    for exp_name, status_dist in overall_comparison['status_distribution'].items():
        print(f"  {exp_name}:")
        print(f"    Completed: {status_dist['completed']}")
        print(f"    Task limit reached: {status_dist['task_limit_reached']}")
        print(f"    Agent context limit: {status_dist['agent_context_limit']}")
        print(f"    Agent invalid action: {status_dist['agent_invalid_action']}")
    
    # runs.jsonl 비교
    print("\n=== Runs 결과 비교 ===")
    runs_comparison = compare_runs_results(loaded_experiments)
    
    print(f"\n액션 통계:")
    for exp_name, stats in runs_comparison['action_statistics'].items():
        print(f"  {exp_name}:")
        print(f"    총 샘플: {stats['total_samples']}")
        print(f"    평균 액션 수: {stats['avg_actions']:.2f}")
        print(f"    액션 0개 샘플: {stats['zero_action_count']} ({stats['zero_action_count']/stats['total_samples']*100:.1f}%)")
    
    print(f"\n응답 패턴:")
    for exp_name, patterns in runs_comparison['response_patterns'].items():
        print(f"  {exp_name}:")
        print(f"    Action: 형식: {patterns['action_colon_count']}회")
        print(f"    번호 목록 형식: {patterns['numbered_list_count']}회")
        print(f"    Prompter 접두사 포함: {patterns['prompter_prefix_count']}회")
        print(f"    함수 호출 발견: {patterns['function_calls_count']}회")
    
    # Action 미감지 원인 분석
    print("\n=== Action 미감지 원인 분석 ===")
    for exp_name, failures in runs_comparison['action_detection_failures'].items():
        if not failures:
            continue
        print(f"\n{exp_name} (처음 5개 샘플):")
        for failure in failures[:5]:
            analysis = failure['analysis']
            print(f"  샘플 {failure['index']}:")
            print(f"    상태: {analysis['status']}")
            print(f"    액션 수: {analysis['action_count']}")
            print(f"    실패 원인: {', '.join(analysis['failure_reasons']) if analysis['failure_reasons'] else '없음'}")
            if analysis['agent_messages']:
                last_msg = analysis['agent_messages'][-1].get('content', '')[:200]
                print(f"    마지막 메시지 (처음 200자): {last_msg}...")
    
    # 결과 저장
    output_dir = base_dir / 'scripts' / 'outputs'
    output_dir.mkdir(parents=True, exist_ok=True)
    
    output_data = {
        'overall_comparison': overall_comparison,
        'runs_comparison': runs_comparison,
    }
    
    output_path = output_dir / 'experiment_comparison.json'
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)
    
    print(f"\n결과가 {output_path}에 저장되었습니다.")

if __name__ == "__main__":
    main()
