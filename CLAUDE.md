# Hướng dẫn cho agent

Đọc `README.md` trước. Tóm tắt luật:
- Chỉ ghi vào `runs/<agent>/<Txx>/aN/`. Không sửa `dataset/`, `tools/`, `projects/` trừ khi chủ repo yêu cầu.
- Mỗi lần thử một thư mục mới; không ghi đè lần thử cũ.
- Không tuyên bố PASS nếu chưa có `drc.json` từ `kicad-cli` và `score.json` có `status: PASS`.
- Không dùng Freerouting (theo quy định của chủ repo); agent tự quyết định đường đi, via và lớp.
- Luật layout: Hai2111/LayoutRule, ghi rõ commit đã dùng trong `NOTES.md`.
