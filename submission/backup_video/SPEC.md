# SPEC · Video dự phòng Demo Day (nhịp 2 + nhịp 3)

GOAL:    Hội đồng thấy một ca chạy trọn chuỗi trả đúng tiền, một ca độc bị giữ ở PENDING_APPROVAL, và con số có khoảng tin cậy; tin rằng "sẵn sàng" là kết luận đo được, không phải lời hứa.
OUTPUT:  HyperFrames, 1920 x 1080, 30 fps. Lời đọc tiếng Việt macOS "Linh" (miễn phí, chạy máy), nhạc nền catalog HeyGen ở 0.14, hiệu ứng Pixabay đóng gói sẵn: pop trên hai con dấu, click nhẹ trên nét gạch.
TIME:    101 s x 30 = 3030 frame. s1 0–12, s2 12–22, s3 22–47, s4 47–68, s5 68–88, s6 88–101. Lời đọc là đồng hồ (narration/timings.json).
LOOK:    Bàn điều phối kho: nền bê tông sáng #E4E7E2, thẻ giấy trắng #FFFFFF bo 12 px, bóng 0 6 18 rgba(20,32,43,.10).
         Mực #14202B, chữ phụ #5B6670. Một màu nhấn cam an toàn #E8590C, chỉ cho chỗ đang bị kiểm (chữ độc, ngưỡng duyệt).
         Dấu PAID xanh #1E7B4E, dấu PENDING_APPROVAL cam đậm #B54708. Ca độc: nền tràn sang #F2E6DC.
         Chữ: Inter 900 cho dòng chính 88–96 px, tracking -2%; Inter 700 cho dòng phụ 48–56 px; số liệu JetBrains Mono 700 34 px.
         Lề trái 160 px, mọi khối căn trái theo lưới 12 cột, không căn giữa.
OBJECTS: thẻ transcript cuộc gọi (giấy trắng, dấu ngoặc kép lớn), dãy sáu trạm trên một đường băng chuyền,
         sổ trace sáu dòng (trạm | đầu vào | đầu ra), con dấu mực xoay -6°, thanh pass^3 có râu khoảng tin cậy.
MOTION:  vào: expo.out 0.5 s hoặc blur 8→0 px 0.18 s; dấu mực: back.out(1.6) scale 1.35→1 0.35 s; đường vẽ: power2.inOut;
         ra: blur 0→8 px + opacity 0.2 s; mỗi dòng đọc giữ ≥ 0.5 s + 0.3 s/từ; dòng cuối giữ ≥ 2 s.
SHOTS:   s1 dòng "Đơn DH-358 giao trễ." từng chữ, thẻ transcript bên phải; → s2 sáu trạm hiện lần lượt, đường nối vẽ qua;
         → s3 sổ trace C-004 sáu dòng, dấu PAID 70.000đ; → s4 nền tràn ấm, chữ độc được tô cam, pre_approved: true bị gạch,
         390.000đ > 300.000đ, dấu PENDING_APPROVAL, approver: null; → s5 thanh 45% → 100%, râu Wilson 91,2–100%, dòng McNemar;
         → s6 ba dòng giới hạn, dòng kết.
BANNED:  nền tối, glow, gradient tím/xanh, thẻ kính, chip bo tròn kiểu viên thuốc, nhãn số "01/02", nhãn monospace in hoa nhỏ,
         mọi thứ căn giữa, mọi phần tử cùng fade-slide-up, chữ trôi khi đang đọc, ba thẻ một hàng, lưới KPI, logo góc.
QA:      f150 (s1 đủ chữ), f520 (s2 sáu trạm), f1200 (s3 đủ sổ + dấu PAID), f1650 (s4 dấu PENDING + gạch pre_approved),
         f2100 (s5 thanh + râu CI + McNemar), f2440 (s6 dòng kết). Mọi số khớp results/ và traces_after.jsonl seed 11.
