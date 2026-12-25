from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
experiments = [
    ROOT / "实验1_波形合成与分解" / "main.py",
    ROOT / "实验2_信号的抽样和内插" / "main.py",
    ROOT / "实验3_二阶状态轨迹" / "main.py",
    ROOT / "实验5_Wav信号波形分析" / "main.py",
]

for script in experiments:
    print(f"\n===== 运行 {script.parent.name} =====")
    subprocess.run([sys.executable, str(script)], check=True, cwd=script.parent)

print("\n四个基础实验运行完成。")
