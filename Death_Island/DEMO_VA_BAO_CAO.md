# HÒN ĐẢO TỬ THẦN — Hướng dẫn demo và khung báo cáo

## Mục tiêu
Game sinh tồn 2D bằng Python/Pygame, tương tác hai tay bằng webcam và quét vật thật để thu thập nguyên liệu. Bàn phím là phương án dự phòng. Alex trải qua bốn màn: Bãi biển chết chóc, Rừng đột biến, Phòng thí nghiệm bí mật, Căn cứ quân sự bỏ hoang.

## Kiến trúc
- Pygame: vòng lặp game, giao diện, vật lý đơn giản, animation, âm thanh.
- OpenCV/MediaPipe: webcam, nhận diện cử chỉ tay, điều khiển di chuyển và kỹ năng.
- YOLO: nhận diện vật thể để bổ sung vật phẩm. Kiểm tra nhãn và thời gian giữ vật theo code cài đặt thực tế.
- Hệ thống Wave: 19 quái phụ theo đợt, 4 Boss; EXP, cấp độ, trang bị và NPC. GPS là điều kiện chuyển màn/giải cứu.
- Final Edition: checkpoint đầu màn, cài đặt, phím kỹ năng dự phòng, thống kê FPS.

## Demo đề xuất 5–7 phút
1. Giới thiệu menu, mục tiêu và bàn phím dự phòng; vào game, xem cốt truyện.
2. Bật webcam bằng H, hiệu chỉnh K, trình diễn di chuyển và một kỹ năng. Nếu lỗi, chuyển sang WASD/1–4.
3. Bật quét R, đưa vật phù hợp mô hình hiện tại vào khung camera, kiểm tra kho I, chế tạo C, sau đó tắt quét R.
4. Nói chuyện NPC bằng J/Enter, tiêu diệt các đợt quái, giới thiệu HUD Boss và kỹ năng. Chế tạo GPS, bật G, di chuyển tới đích.
5. Chuyển màn, ESC về menu, Chơi tiếp để minh họa checkpoint. Đóng game và mở lại kiểm tra lưu.
6. Trình bày kết quả thực tế của test_report.json và fps_report.json; kết luận, hạn chế và hướng phát triển.

## Bảng kết quả thực nghiệm — điền số liệu thực tế
| Chế độ | Thời gian lấy mẫu | FPS trung bình | P95 khung hình (ms) | Ghi chú |
|---|---|---|---|---|
| Bàn phím | Chưa đo | Chưa đo | Chưa đo | |
| Camera | Chưa đo | Chưa đo | Chưa đo | |
| Quét vật | Chưa đo | Chưa đo | Chưa đo | |

Độ chính xác cử chỉ: thử từng cử chỉ 10 lần trong điều kiện ánh sáng xác định; ghi số nhận đúng/tổng số lần. Độ chính xác nhận diện vật: thử từng vật 10 lần, ghi số nhận đúng. Không dùng kết quả test logic thay cho độ chính xác AI. Độ trễ: nếu đo được, ghi phương pháp và số liệu; nếu chưa đo, ghi rõ chưa đo.

## Checklist trước khi nộp
- [ ] Mở game từ RUN_GAME.bat; bàn phím/camera/quét vật hoạt động.
- [ ] Chơi tiếp đúng màn sau khi đóng game; thử game mới và xác nhận.
- [ ] NPC, EXP, GPS, cả 4 Boss, màn chiến thắng hoạt động.
- [ ] Chạy check_final.py, xem từng lỗi (nếu có), không tuyên bố pass nếu thiếu test.
- [ ] Chơi đủ thời gian đo FPS, lưu F12; ghi cấu hình máy.
- [ ] Chạy package_final.py, giải nén bản nộp vào thư mục khác, kiểm tra đủ assets và models.
- [ ] Chuẩn bị video/ảnh demo dự phòng, báo cáo và slide dựa trên số liệu thực.
