"""runs.jsonl이 없는 outputs 폴더 삭제"""
import os
import shutil

outputs_dir = "outputs"
dirs_to_delete = []

for dirname in os.listdir(outputs_dir):
    dirpath = os.path.join(outputs_dir, dirname)
    if os.path.isdir(dirpath):
        has_runs = False
        # 하위 폴더에서 runs.jsonl 찾기
        for root, dirs, files in os.walk(dirpath):
            if "runs.jsonl" in files:
                has_runs = True
                break
        if not has_runs:
            dirs_to_delete.append(dirpath)

print(f"삭제할 폴더 ({len(dirs_to_delete)}개):")
for d in dirs_to_delete:
    print(f"  - {d}")

if dirs_to_delete:
    response = input("\n정말 삭제하시겠습니까? (yes/no): ")
    if response.lower() == "yes":
        for d in dirs_to_delete:
            try:
                shutil.rmtree(d)
                print(f"삭제됨: {d}")
            except Exception as e:
                print(f"삭제 실패 {d}: {e}")
        print(f"\n총 {len(dirs_to_delete)}개 폴더 삭제 완료")
    else:
        print("취소되었습니다.")
else:
    print("삭제할 폴더가 없습니다.")
