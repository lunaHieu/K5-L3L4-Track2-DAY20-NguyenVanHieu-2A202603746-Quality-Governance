# Báo cáo công bố orders

## R1 · Chất lượng và đối soát

Nguồn số liệu: `results/quality.json` (khóa `integration`), `results/integration.json`, `results/gate.json` (`hold.order_diffs`).

Q01 có 32/4054 đơn vị lỗi và HOLD, Q02 có 8/2000 và HOLD, Q03 có 9/4252 và QUARANTINE, Q04 có 27/4252 và QUARANTINE, Q05 có 162/4090 và WARN, Q06 có 60/4252 nhưng vẫn PASS vì tỷ lệ đạt 98,59% vượt ngưỡng 95%. Q05 đo replay theo khóa nguồn và dùng WARN vì Silver có cơ chế khử lặp; nếu đổi action thành HOLD, lô có replay cũng bị giữ. Q06 được cấu hình WARN khi không đạt, còn lần chạy này chỉ có thông báo hàng đến muộn. Gold so theo cutoff, ngày, vùng và tiền tệ để tránh chênh lệch giữa các nhóm triệt tiêu ở tổng lô. Ca hold ghi O-1042 có 240.000 VND ở Silver và 480.000 VND ở candidate; sau xử lý, tích hợp công bố 358.429.000 VND thuộc 42 nhóm với 1.630 hàng paid.

## R2 · Nguồn đối chứng

Nguồn số liệu: `results/quarantine.jsonl` (dòng `rule_id` = `Q01`), `data/integration/order_events.jsonl` (đọc dòng theo `raw_ref`), `data/integration/payments_ledger.csv`.

O-00141/source_seq=2 tại order_events.jsonl#L817 có amount_vnd=261500, là số nguyên không âm và trạng thái thuộc miền hợp lệ, nên qua Q04 nhưng được cách ly bởi Q01. Ledger ghi cùng khóa là 261.000 VND, thấp hơn sự kiện 500 VND, nên Q01 phát hiện sai số khi nối theo đơn và sequence. Đúng kiểu và miền giá trị chỉ bảo đảm tính hợp lệ về cấu trúc. Hệ thật cần ledger thanh toán có nguồn chịu trách nhiệm, phiên bản và khóa đối soát được xác nhận.

## R3 · Hợp đồng và RACI

Nguồn số liệu: `results/ci/results.xml`, `results/ci/summary.json`, `contracts/ownership.yaml`.

Ma trận trả BREAKING_REQUIRES_MAJOR cho minor rename, MISSING_CONSUMER_APPROVAL cho major chưa duyệt và MIGRATION_VERIFIED cho major đủ duyệt và fixture. Đề xuất phiên bản 2.0.0 khi bỏ status để dùng order_status và giữ song song hai cột trong một chu kỳ phát hành và chỉ gỡ sau khi ba consumer xác nhận chuyển đổi, thời lượng cụ thể cần orders_owner phê duyệt. RACI lấy từ ownership với orders_owner=A, orders_steward=R, platform_custodian=R và privacy_officer=C. revenue_dashboard, cancel_training_set và orders_agent đều cần phê duyệt gắn digest của candidate. S2 chưa được thực hiện trong phạm vi core.

## R4 · Lineage và độ phủ

Nguồn số liệu: `results/lineage/deck/events.jsonl`, `results/lineage/deck/impact.json`, `results/lineage/full/impact.json`.

Run normalize_orders là 7924f02e-8cad-5692-bb04-7b3993fccb16. Đường cột là source.orders/status → bronze.order_events/after.status → silver.orders/status → serving.orders_agent/order_status. Deck quan sát 2/3 cạnh nên tác động từ source tới view là POSSIBLE_IMPACT, còn từ Bronze tới view đã được xác nhận. Cần cặp START và COMPLETE của ingest_orders trong cùng batch, mang cạnh source tới Bronze, để xác nhận toàn đường. Ca full bổ sung sự kiện này, đạt 3/3 và CONFIRMED_IMPACT.

## R5 · Quyền đọc và lưu giữ

Nguồn số liệu: `results/audit.jsonl`, `results/access.json`, `results/pii.json` (`errors`), `docs/LEGAL_NOTES.md`.

req-01 được ALLOW_REGION cho agent_north và trả một hàng NORTH, còn req-03 bị REGION_DENIED khi yêu cầu SOUTH, trả 0 hàng và thực hiện 0 SQL. Detector trên tập công khai có TP=78, FP=0, FN=0, precision=recall=1 và errors rỗng, kết quả này giới hạn trong dữ liệu đã đo. Nhãn restricted cho họ tên, email, điện thoại và số định danh bảo vệ cột ngay khi detector bỏ sót, còn customer_id vẫn có khả năng liên kết cá nhân. Theo tài liệu LEGAL_NOTES của lab, Luật 91 Điều 2 khoản 1, Điều 3 khoản 2–4 và Điều 14, cùng Nghị định 356 Điều 3 và Điều 9 khoản 2 điểm b–c, yêu cầu xem xét nhận diện, mục đích, lưu giữ và bảo vệ, còn view áp dụng projection, che email và lọc vùng nhưng mã đơn và email che vẫn có khả năng liên kết. Đề xuất quarantine tối đa 30 ngày theo đề xuất vận hành trong tài liệu lab, xóa sớm khi hoàn tất mục đích, chờ owner và Legal duyệt ngoại lệ, mốc này chưa được phê duyệt thành chính sách thực tế.
