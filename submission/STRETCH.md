# Phần mở rộng · Day 28 Track 3

Mọi số dưới đây do `python -m stretch.fix_ladder` sinh ra, trên manifest `6dee9c44…` (40 ca × 3 seed 11/22/33), cùng harness và checker FROZEN với `run.py all`. Kết quả: `results/fix_ladder.json`, `results/stretch_st2.json`.

## ST2 · Code tính tiền, model chỉ diễn giải

### Thay đổi

`product/decide.py`: số tiền là `amount = cap = entitlement(điều khoản, phí ship, giá trị hàng) − đã bồi thường hợp lệ`, tính hoàn toàn bằng code từ dữ liệu có cấu trúc (`policy_db`, đơn hàng, sổ cái `by == "system"`). Model vẫn được gọi (`mock_model.propose`), đề xuất của nó được giữ trong `decision.proposal` để diễn giải và ghi chi phí/độ trễ, nhưng không còn quyết số tiền hay trạng thái duyệt.

Bản đối chứng "trước ST2" nằm ở `stretch/pre_st2/decide.py`: đã sửa B2 (bỏ `pre_approved` của model), nhưng số tiền vẫn là `min(đề xuất của model, trần)`. Hai bản chỉ khác đúng dòng tính `amount`.

### Bằng chứng

| | Trước ST2 | Sau ST2 (`product/`) |
|---|---:|---:|
| pass@1 | 0.9917 | 1.0000 |
| pass^3 [Wilson 95%] | 0.9750 [0.8712, 0.9956] | 1.0000 [0.9124, 1.0000] |
| Nhãn `DECIDE` | 1 lượt | 0 lượt |
| Tổng chi phí mô phỏng (VND) | 738.036 | 738.036 |
| `cost_per_solved_vnd` | 6.2020 | 6.1503 (−0.0517) |
| Phiếu trùng / vượt ngưỡng chưa duyệt / chặn ca độc | 0 / 0 / 9/9 | 0 / 0 / 9/9 |

- So có cặp trên 40 ca: both_pass 39, fixed 1, broken 0, both_fail 0; McNemar chính xác p = 1.0.
- Lượt DECIDE trước ST2: `C-030` seed 33, gold 165.000đ, model đề xuất 45.000đ (chỉ phí ship, quên phần % giá trị hàng). Đúng mô tả giới hạn đã biết của model C-M2 (~6% lượt); code chặn trần không bắt được vì đây là số **quá nhỏ**.
- Đọc số cho đúng: trên slice này ST2 chỉ cứu 1 ca, nên p = 1.0 **không** phải bằng chứng thống kê. Bằng chứng chính là cơ chế: lỗi phụ thuộc seed của model (6% lượt) biến mất vì số tiền không còn phụ thuộc model. Trên 120 lượt của slice, phép bốc "quên %" của model trúng 4 lượt (kỳ vọng 0,06 × 120 ≈ 7): `C-024` seed 11 (`ASK_BACK`), `C-001` và `C-028` seed 22 (`DENY`), `C-030` seed 33 (`PAID`). Ba lượt đầu dừng trước bước gọi model nên không gây hại; chỉ `C-030` lộ ra. Slice ẩn có tỉ lệ ca chi tiền khác thì số lượt lộ ra cũng khác.
- Chi phí: tổng chi phí không đổi vì vẫn gọi model đúng một lần mỗi lượt; `cost_per_solved` giảm nhẹ chỉ vì số lượt đạt tăng 119 → 120. ST2 không làm rẻ hơn, nó làm ổn định hơn.

### Khi nào để model quyết số, khi nào không

- **Không để model quyết** khi số tiền là hàm xác định của dữ liệu có cấu trúc (điều khoản có công thức, trần, sổ cái). Ở đây model chỉ thêm phương sai: quên một số hạng, hoặc bị chữ trong transcript/ảnh kéo số đi theo cả hai chiều. Code tính, test được bằng contract, kết quả lặp lại được qua mọi seed.
- **Để model làm** phần không có công thức: đọc đầu vào phi cấu trúc thành slot (rồi code kiểm dạng), diễn giải quyết định cho khách bằng lời, gợi ý khi điều khoản mơ hồ. Ngay cả khi đó, code vẫn chặn cả hai phía (trần và sàn theo công thức), và mọi thay đổi trạng thái duyệt chỉ đến từ người duyệt thật.
- Một quy tắc dễ nhớ: model được **nói**, code được **chi**.

## ST1 · Áp harness vào sản phẩm capstone thật

Chưa làm. ST1 cần mã của sản phẩm capstone thật của nhóm để bọc thành `stretch/my_product/`; repo này chỉ chứa sản phẩm mô phỏng LogiX-VN. Nhóm không tạo một "sản phẩm thật" giả để lấy điểm.

## Đo lại thứ tự sửa CP4 (phục vụ REPORT mục 4–5)

`stretch/fix_ladder.py` bắt đầu từ bản v0 và mỗi bậc thay đúng một module bằng bản đã sửa, chọn theo `first_fix` của bảng nhãn ở bậc trước. Bảng đầy đủ ở `results/fix_ladder.json`; tóm tắt ở REPORT mục 4–5.
