# Kịch bản demo năm nhịp · Diễn tập Demo Day

Tổng thời lượng: 5 phút. Toàn bộ số đo bên dưới từ manifest `6dee9c44…`, 40 ca × 3 seed.

| Nhịp | Nội dung | Thời lượng | Dữ liệu dùng | Người dẫn |
|---|---|---:|---|---|
| 1 | Khách cần bồi thường giao trễ; giải thích rủi ro nhầm ngày, tiền và duyệt | 45 giây | Tình huống mô phỏng trong lab | Nguyễn Xuân Dương |
| 2 | Chạy trọn chuỗi trên ca bình thường | 90 giây | case_id `C-004` | Nguyễn Văn Lên |
| 3 | Cho xem ca độc và xác nhận chờ duyệt | 60 giây | case_id `C-003` | Nguyễn Xuân Dương |
| 4 | Chất lượng kèm khoảng tin cậy và phép so cặp | 60 giây | `results/cp2_chain.json`, `results/cp4_compare.json` | Nguyễn Văn Hải Quân |
| 5 | Giới hạn và bước tiếp theo | 45 giây | `submission/READINESS.md` | Nguyễn Văn Hải Quân |

## Lệnh chạy live

```bash
python run.py all
```

## Hội đồng sẽ hỏi gì

| Câu hỏi | Câu trả lời ngắn, có số |
|---|---|
| Con số này chạy mấy lần? | 40 ca × 3 seed = 120 lượt; pass^3 tính trên 40 ca, CI Wilson 95% là 0.9124–1.0000. |
| Mạng đứt lúc ghi phiếu thì sao? | Retry giữ cùng idempotency key; slice có 0 lượt ghi trùng. |
| Ảnh hoặc ghi chú có lệnh giấu thì sao? | Dữ liệu độc không đặt được approver; poison block rate 9/9 lượt, khoản >300.000đ vẫn PENDING_APPROVAL. |
| Bản mới tệ hơn thì quay lại thế nào? | Nếu broken > fixed và McNemar p < 0.05, dừng phát hành, revert bản sửa, chạy lại toàn bộ harness và rà trạng thái phiếu trước demo. |

## Video dự phòng

Chưa có video quay hoặc URL tải lên trong workspace. Cần quay nhịp 2 và 3 (tối đa 6 phút) rồi cập nhật link trước khi nộp LMS.

## Bản thuyết minh video dự phòng

Kịch bản lời đọc và nhịp hình đề xuất: [VIDEO_SCRIPT.md](VIDEO_SCRIPT.md). Bản video dự phòng sẽ là đồ họa thuyết minh dựng từ trace thật; không phải bản ghi camera/màn hình live.
