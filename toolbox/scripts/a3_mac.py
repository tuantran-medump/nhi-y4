"""Chạy OCR A3 qua gate. Đặt GATE_URL hoặc gate_url trong hồ sơ/config.json."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from lib.gate import Gate
from scripts import a3_ocr


if __name__ == "__main__":
    a3_ocr.main(server_factory=Gate, description=__doc__)
