import os
import sys

# Python của KiCad bỏ qua PYTHONPATH (file ._pth): tự thêm thư mục kit để chạy được từ thư mục bất kỳ
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from pcbops.ops import entry  # noqa: E402

entry()
