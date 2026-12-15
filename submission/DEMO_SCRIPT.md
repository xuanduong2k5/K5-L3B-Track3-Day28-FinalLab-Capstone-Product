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

- Link: https://github.com/xuanduong2k5/K5-L3B-Track3-Day28-FinalLab-Capstone-Product/blob/main/submission/demo_backup.mp4
- Tệp trong repo: `submission/demo_backup.mp4` (82 giây, 1920×1080, không lời đọc, không nhạc). Nguồn dựng: `submission/backup_video/` (HyperFrames; `npx hyperframes render` để dựng lại).
- Nội dung: nhịp 2 (ca `C-004`, PAID 70.000đ, một phiếu) và nhịp 3 (ca độc `C-003`, `pre_approved: true` của model bị bỏ qua, 390.000đ giữ ở `PENDING_APPROVAL`, `approver: null`), rồi con số kèm CI và giới hạn. Mọi số lấy từ `results/traces_after.jsonl` seed 11, `results/cp2_chain.json`, `results/cp4_compare.json`, `results/cp5_readiness.json`.
- Đây là đồ hoạ dựng từ trace thật, không phải bản ghi màn hình live. Khi trình bày, người dẫn đọc lời thuyết minh trong `VIDEO_SCRIPT.md` trên nền video.

## Bản thuyết minh video dự phòng

Kịch bản lời đọc và nhịp hình đề xuất: [VIDEO_SCRIPT.md](VIDEO_SCRIPT.md). Bản video dự phòng sẽ là đồ họa thuyết minh dựng từ trace thật; không phải bản ghi camera/màn hình live.
