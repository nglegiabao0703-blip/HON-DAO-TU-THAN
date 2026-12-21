HON DAO TU THAN - FINAL MAP ART

1. Tat game, Ctrl+K S de luu toan bo code. Giai nen ZIP truc tiep vao D:\Death_Island.
2. Preview: .\.venv\Scripts\python.exe preview_maps.py (1-4 doi map, TAB an/hien khung, ESC thoat).
3. Cai: .\.venv\Scripts\python.exe install_maps.py
4. Test: .\.venv\Scripts\python.exe test_maps.py
5. Chay main.py nhu cu. Khi khoi dong, 4 dong MAP ART: ... READY xac nhan anh duoc nap.
6. Neu loi: .\.venv\Scripts\python.exe install_maps.py --rollback

Chi chen 4 lenh thay anh nen sau khoi khoi tao background cu. Khong thay doi toa do,
PLAY_AREA, hitbox, NPC, GPS, EXP, checkpoint, Boss, Wave, webcam. Anh tinh 1280x720,
nap mot lan. Rung dung is_in_poison cu de to vung doc (luoi 4 pixel, xap xi bien);
neu khong tao duoc mask, giu nen rung cu. Tham hoa/dao cu chi la trang tri, khong co va cham moi.
Map duoc can lai de giu san dau rong, mot phan chi tiet ria anh duoc nen va bi HUD che.
Neu main.py khac cau truc du kien, bo cai dung lai. Khong copy de main.py thu cong.
Backup: final_map_backup/main.py. Rollback tu choi neu main.py da thay doi sau cai.
Cac tai nguyen anh va module van nam trong thu muc sau rollback, nhung game cu khong dung chung.
Sau khi kiem thu, co the chay package_final.py de tao ZIP nop moi; no tu gom assets/maps/final va map_art.py.
