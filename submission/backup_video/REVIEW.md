# REVIEW · video dự phòng

- `hyperframes check`: 0 lỗi, 0 cảnh báo.
- Hình: đã xem khung 0, 8, 11, 18, 20, 37, 43, 55, 63, 69, 81, 85, 99 s. Đã sửa tiêu đề mở đầu ngắt dòng xấu, tên trạm xuống dòng,
  dấu PENDING_APPROVAL đè chữ, dòng kết tách "sẵn / sàng", khung 0 trống, chữ 26 px dưới ngưỡng 28 px.
- Lời đọc: macOS `say -v Linh`, tổng hợp từng câu (`narration/build_voice.py`), mốc câu trong `narration/timings.json`;
  mỗi phần tử hiện đúng câu nhắc tới nó. Đã chép lại bằng whisper small (vi) để kiểm: khớp lời gốc; các từ tiếng Anh
  (trace, code, ship, model, seed, manifest) bị đọc sai nên đã đổi sang tiếng Việt.
- Âm thanh bản xuất: -14,7 LUFS tích hợp, đỉnh thật -1 dBTP, không vỡ tiếng. Nhạc nền 0.14 dưới giọng, bắt đầu từ giây 20
  của bài (20 giây đầu bài gần như im). Hiệu ứng: pop lúc dấu PAID (43,36 s) và dấu PENDING (62,96 s), click nhẹ lúc gạch
  `pre_approved` (55,91 s), đặt để đỉnh tiếng trễ hình một khung. Đã đo bằng máy, chưa có người nghe thử.
- Số liệu đối chiếu: C-004 và C-003 từ `results/traces_after.jsonl` seed 11; pass^3, CI Wilson, McNemar từ
  `results/cp2_chain.json`, `results/cp4_compare.json`; 9/9 ca độc, 0 phiếu trùng, READY từ `results/cp5_readiness.json`.
