# 샘플 관련 트리플 추출 가이드

샘플과 관련된 트리플만 추출하여 작은 DB를 생성할 수 있습니다.

## 사용법

### 기본 사용 (1단계 확장)

```bash
python scripts/extract_sample_triples.py
```

- 샘플의 엔티티와 직접 연결된 트리플만 추출
- 출력: `data/knowledgegraph/sample_subset.nt`

### 옵션

```bash
# 2단계 확장 (더 많은 관련 엔티티 포함)
python scripts/extract_sample_triples.py --depth 2

# 확장 없이 샘플 엔티티만
python scripts/extract_sample_triples.py --depth 0

# 출력 파일 지정
python scripts/extract_sample_triples.py --output data/knowledgegraph/my_sample.nt

# 다른 샘플 파일 사용
python scripts/extract_sample_triples.py --data_file data/knowledgegraph/std.json
```

## 동작 방식

1. **엔티티 추출**: 샘플 파일에서 모든 엔티티 추출
   - 질문에 명시된 엔티티
   - 정답 엔티티

2. **엔티티 확장** (선택적, `--depth` 옵션)
   - depth=0: 확장 없음 (샘플 엔티티만)
   - depth=1: 1단계 확장 (직접 연결된 엔티티 추가)
   - depth=2: 2단계 확장 (2단계 연결까지)

3. **트리플 추출**: 관련 엔티티와 연결된 모든 트리플 추출

4. **NT 파일 생성**: 표준 NT 형식으로 저장

## 예상 결과

- **depth=0**: 약 수백 MB ~ 수 GB (샘플 엔티티만)
- **depth=1**: 약 수 GB ~ 수십 GB (1단계 확장)
- **depth=2**: 수십 GB ~ 수백 GB (2단계 확장)

## 주의사항

1. **시간**: 트리플 추출은 시간이 오래 걸릴 수 있습니다 (수 시간)
2. **메모리**: 대량의 트리플을 메모리에 로드하므로 충분한 메모리가 필요합니다
3. **SPARQL 제한**: Virtuoso의 쿼리 제한에 따라 배치 크기를 조정해야 할 수 있습니다

## 추출된 DB 사용

### Virtuoso에 로드

```bash
# NT 파일을 Virtuoso 데이터 디렉토리로 복사
cp data/knowledgegraph/sample_subset.nt /path/to/virtuoso/data/

# Virtuoso에 로드
docker exec -i virtuoso-full isql-v <<EOF
ld_dir('/path/to/data', 'sample_subset.nt', 'http://rdf.freebase.com/ns/');
rdf_loader_run();
checkpoint;
exit;
EOF
```

### 기존 DB와 교체

1. 기존 Virtuoso 컨테이너 중지
2. 새 NT 파일로 DB 재구성
3. 컨테이너 재시작

## 문제 해결

### 메모리 부족
- `--batch_size`를 줄여서 사용 (기본값: 50)

### 쿼리 타임아웃
- 배치 크기를 더 줄이거나
- `--depth`를 줄여서 확장 범위 축소

### 파일이 너무 큼
- `--depth 0`으로 확장 없이 실행
- 또는 특정 샘플만 필터링하여 사용
