HÒN ĐẢO TỬ THẦN — FINAL EDITION (17.12–21)
Bộ cập nhật dành riêng cho bản Day 17.11 Combat HUD đã cài đặt. Không phải game độc lập.

CÀI ĐẶT: Tắt game, lưu mọi file VS Code, giải nén vào D:\Death_Island.
Chạy INSTALL_FINAL.bat (hoặc .\.venv\Scripts\python.exe install_final.py rồi test_final.py).
Bộ cài kiểm tra SHA-256 main.py, từ chối nếu khác bản 17.11. Không ghi đè file đang làm dở.
Sau khi PASS, chạy RUN_GAME.bat hoặc .\.venv\Scripts\python.exe main.py.
Hoàn tác: .\.venv\Scripts\python.exe install_final.py --rollback
File lưu và cài đặt mới không bị xóa khi hoàn tác.

THAY ĐỔI
- Menu mới có Bắt đầu, Chơi tiếp, Hướng dẫn, Cài đặt, Thoát.
- Điểm lưu đầu mỗi màn, tự lưu khi bắt đầu game/màn mới. Khôi phục chỉ số, kho đồ, trang bị, phần thưởng NPC của checkpoint. Không lưu giữa trận; quái phụ và Boss của màn đó bắt đầu lại. Sau chiến thắng, chơi tiếp vẫn là đầu màn 4. Trò chơi mới cần Enter xác nhận nếu có điểm lưu.
- 1: Khiên; 2: Xung kích; 3: Chậm thời gian; 4: Bão năng lượng. Cùng dùng kỹ năng và hồi chiêu game-side với cử chỉ, không tăng sát thương. Hồi chiêu đề xuất 10/5/15/30 giây.
- M mute, F6/F7 SFX, F8/F9 nhạc, F10 rung, F11 giới hạn 30/60 FPS, F12 lưu thống kê FPS. Cài đặt lưu tự động.
- H bật/tắt camera; K hiệu chỉnh; R quét; I kho; C chế tạo; J NPC; G GPS; T kiếm; E/Q/F dùng vật phẩm; WASD, SHIFT, SPACE; ESC menu.
- Giảm gọi nhạc nền trùng lặp; chuyển nền tĩnh về định dạng màn hình, tạo nền menu một lần; giữ cache sprite hiện có. Xử lý lỗi update/preview/hiệu chỉnh camera và dọn camera khi thoát. Không đổi model AI, không khẳng định tăng FPS hoặc độ chính xác.
- File final_data/checkpoint.json, settings.json, fps_report.json được tạo trên máy của bạn. Chỉ checkpoint đầu màn, không có dữ liệu webcam lưu lại.

TỔNG KIỂM THỬ: .\.venv\Scripts\python.exe check_final.py
Chạy từng test cũ và test_final.py; ghi kết quả thật final_data/test_report.json. MISSING/FAIL không được tính PASS. Các script test cũ vẫn ở project gốc, không đi kèm gói cập nhật.
Chơi thử: ít nhất 30 giây mỗi chế độ bàn phím, camera, quét. F12 xuất report; thoát game bình thường cũng xuất. Xem final_data/fps_report.json. Chỉ so sánh cùng máy/cùng màn/cùng điều kiện; SHORT SAMPLE và INSUFFICIENT DATA không chứng minh tối ưu.

ĐÓNG GÓI NỘP: .\.venv\Scripts\python.exe package_final.py
Tạo ZIP mã nguồn + assets + models ở ổ D: cạnh thư mục dự án; loại .venv, backup, save cá nhân, cache. Báo cáo test/FPS nếu có. Không phải EXE. Giải nén ZIP nộp ở thư mục mới để kiểm tra; cần Python 3.11 và các thư viện đã cài của dự án. requirements.txt gốc được giữ nếu có, danh sách pip freeze là báo cáo môi trường, không cam kết tương thích mọi máy.

GIỚI HẠN: Bộ này chỉ thay main.py và thêm module/hỗ trợ mới, giữ nguyên đồ họa, Boss, NPC, camera module cũ. Chưa đo FPS webcam thực tế tại môi trường tạo gói, không có toàn bộ dự án gốc (models/audio/levels/CV không được tải lên ở đây). Không tạo EXE và không huấn luyện lại mô hình AI. Báo cáo cuối cần điền kết quả đo thật trên máy bạn.
