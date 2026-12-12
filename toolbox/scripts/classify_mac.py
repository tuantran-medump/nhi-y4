"""Chạy A0 qua gate. Đặt GATE_URL hoặc gate_url trong hồ sơ/config.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.gate import Gate
from scripts import a0_classify


if __name__ == "__main__":
    a0_classify.main(server_factory=Gate, description=__doc__)
