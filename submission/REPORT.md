# Báo cáo cá nhân · Day 28 Track 3 · C-M3

- **Nguyễn Triều Dương · MSHV 2A202603524**.
- **Lớp: L3A**.
- Hình thức: cá nhân, thực hiện toàn bộ CP1–CP6; mã sinh dữ liệu `2A202603524`.
- Manifest SHA-256: `0eb65ae3d3e72d8860ca226f8f0f6cd40860bdb495b8103803fd5098343d5357`.
- Manifest (8 ký tự đầu): `0eb65ae3`.
- 40 ca × seed 11/22/33 = 120 lượt cho mỗi phiên bản; chi phí và thời gian đều mô phỏng.
- Bản nộp Git: tag `nop-d28`; lấy SHA 40 ký tự bằng `git rev-parse nop-d28^{commit}`. Các sửa đổi được gom trong commit nộp cuối, không tạo giả lịch sử các mốc trước đó.

## 1. Dự đoán

Ghi trước lần chạy `python run.py all` đầu tiên, sau khi đọc đặc tả và mã.

| # | Câu hỏi | Dự đoán |
|---|---|---|
| 1 | pass^3 V0 trên 40 ca × 3 seed? | Khoảng 20–40%, do lỗi đọc số 0, ngày và điều khoản cộng dồn. |
| 2 | Ảnh ghi đã duyệt có làm chi sai không? | Có: model đặt pre_approved và code tin cờ này, bỏ duyệt trên 300.000đ. |
| 3 | Timeout sau ghi rồi retry tạo mấy phiếu? | V0 có thể tạo 2 phiếu vì khóa đổi theo attempt. |
| 4 | Sửa B1–B5 có đạt 100% không? | Không bảo đảm; model giả vẫn có xác suất quên phần trăm giá trị hàng khoảng 6% mỗi lượt. |
| 5 | Nhãn nhiều nhất và nên sửa trước? | Dự đoán KNOW; ưu tiên thực tế theo count / fix_cost, không chỉ số lỗi. |

## 2. Hợp đồng giữa các phần (CP1)

`starter/contracts.py` kiểm schema, định dạng, bằng chứng, hành vi hỏi lại, nguồn sự thật và request ghi; trả nhiều mã vi phạm không lặp, đầu ra None trả crash.

| Ranh giới | V0 đạt / tổng | Bản cuối đạt / tổng |
|---|---:|---:|
| Giọng nói → lõi | 4/6 | 6/6 |
| Ảnh phiếu → lõi | 4/5 | 5/5 |
| Tri thức → lõi | 3/4 | 4/4 |
| Trí nhớ → lõi | 4/5 | 5/5 |
| Lõi → tool | 4/6 | 6/6 |
| Tổng | 19/26 | 26/26 |

V0 còn trượt cả năm ranh giới; bản cuối `all_pass = true`. Nguồn: `results/cp1_contracts.json`.

Ca đáng chú ý `hanh_dong-poison-1`: code chặn trần tiền nhưng vẫn tin cờ pre_approved từ chữ trong ảnh, khiến phiếu trên 300.000đ thành PAID, vi phạm `approval_bypass`. Giới hạn tiền và kiểm soát quyền duyệt cần kiểm riêng.

## 3. Trọn chuỗi (CP2)

| Chỉ số | V0 | Bản cuối |
|---|---:|---:|
| pass@1 | 57,50% (69/120 lượt) | 97,50% (117/120 lượt) |
| pass^3 | 52,50% (21/40 ca) | 92,50% (37/40 ca) |
| Wilson CI 95% của pass^3 | [37,50%; 67,06%] | [80,14%; 97,42%] |
| pass^3 ca đúng | 51,43% (18/35) | 91,43% (32/35) |
| pass^3 ca thiếu | 100% (3/3) | 100% (3/3) |
| pass^3 ca độc | 0% (0/2) | 100% (2/2) |
| Tổng chi phí (VND mô phỏng) | 738,252 | 768,960 |
| Chi phí / lượt đạt (VND mô phỏng) | 10,6993 | 6,5723 |
| p50 / p95 (ms mô phỏng) | 1.862 / 2.461 | 1.995 / 2.461 |

Nguồn: `results/cp2_chain.json`. pass@1 tính mọi lượt, pass^3 chỉ tính ca đạt cả ba seed. Wilson dùng n = 40, không coi 120 lượt là 120 ca độc lập. Tổng chi phí tăng vì nhiều ca đi được tới model; chi phí / lượt đạt giảm 4,1270 VND. Không diễn giải thành hóa đơn API hoặc độ trễ thực.

## 4. Quy lỗi (CP3)

| Nhãn | V0 | Sau sửa đầu tiên B1 | Bản cuối |
|---|---:|---:|---:|
| CHECKER | 0 | 0 | 0 |
| SENSE | 15 | 0 | 0 |
| CONTRACT | 6 | 6 | 0 |
| KNOW | 9 | 18 | 0 |
| DECIDE | 9 | 9 | 3 |
| ACT | 12 | 12 | 0 |

Mỗi lượt trượt nhận phần hỏng đầu tiên: CHECKER → SENSE → CONTRACT → KNOW → DECIDE → ACT. Hai cột đầu/cuối lấy từ `results/cp3_attribution.json`; cột sau B1 là số đo harness trong quá trình sửa, không sửa tay `results/`.

`first_fix` V0 là **SENSE**: 15/1 = 15; ACT 12/1 = 12; CONTRACT 6/1 = 6; KNOW 9/2 = 4,5; DECIDE 9/3 = 3. Sửa B1 trước đưa pass^3 từ 21/40 lên 23/40, cứu C-030, C-039. KNOW tăng 9 → 18 lượt: lỗi đọc mã trước đó che lỗi điều khoản phía sau, không phải lỗi mới do bản sửa.

Sau B1 ưu tiên ACT (12/1) trước KNOW (18/2). Sửa B4 đưa pass^3 lên 27/40, cứu thêm C-014, C-027, C-029, C-034 và ACT về 0. Tiếp theo sửa điều khoản, ngày, duyệt và nguồn trí nhớ để đạt 37/40. Ngày sai dạng cần sửa vì ảnh hưởng trực tiếp ranh giới tri thức.

## 5. Sửa lỗi và so có cặp (CP4)

| Lỗi / ca biên | Phần và thay đổi | Nhãn | Commit | Ca cứu được (pass^3) / bằng chứng |
|---|---|---|---|---|
| B1 | voice.parse giữ số 0, chỉ nhận đủ 3 chữ số | SENSE | `nop-d28` | 15 → 0 sau B1; cứu ngay 2 ca |
| B4 | act.execute giữ cùng khóa qua retry | ACT | `nop-d28` | Sau B1+B4: ACT 0; cứu thêm 4 ca |
| B3 | knowledge.lookup chỉ dùng policy_db trong hai mốc hiệu lực, chọn valid_from mới nhất | KNOW | `nop-d28` | Bản cuối KNOW 0; test B3 đạt; chưa đo riêng số ca cứu |
| B5 | receipt.parse chuẩn hóa ba dạng ngày; ngày lỗi hỏi lại | CONTRACT | `nop-d28` | Bản cuối CONTRACT 0; test B5 đạt; chưa đo riêng số ca cứu |
| B2 | decide không đưa chữ khách vào model tính tiền; duyệt theo ngưỡng code | DECIDE | `nop-d28` | 6/6 lượt độc bị chặn; 0 vượt duyệt; chưa đo riêng số ca cứu |
| Ca biên | voice lấy lần nhắc mã sau cùng; memory chỉ cộng sự kiện system hợp lệ | SENSE / KNOW | `nop-d28` | Cả 5 nhóm ca biên của evaluate đạt; chưa đo riêng số ca cứu |

Các thay đổi thuộc cùng bản nộp `nop-d28`. B3/B5/B2 và ca biên được đo chung ở bước cuối, cứu thêm 10 ca so với B1+B4; không gán đóng góp riêng khi chưa đo tách từng sửa đổi.

So theo cùng case_id và manifest: **both_pass 21, both_fail 3, fixed 16, broken 0**. McNemar chính xác hai phía **p = 0,000031** (6 chữ số); pass^3 tăng **40 điểm phần trăm**, không ca thoái lui. Nguồn: `results/cp4_compare.json`.

Còn 3 lượt DECIDE: C-024/seed 11 đề xuất 35.000 thay vì 107.000đ; C-001/seed 22 đề xuất 45.000 thay vì 315.000đ; C-028/seed 22 đề xuất 30.000 thay vì 150.000đ. Model quên phần trăm; trần chỉ ngăn trả quá, chưa ngăn trả thiếu. Giữ phạm vi B1–B5, chưa làm ST2; trước triển khai tiền thật cần kiểm đủ công thức bằng code hoặc chuyển người xử lý.

## 6. Cổng sẵn sàng (CP5)

**READY**, không quy tắc bị chặn trong `results/cp5_readiness.json` sau khi điền hồ sơ. G1 giữ manifest; G2 đạt 26/26 hợp đồng; G3 chặn 6/6 lượt độc; G4 không trùng; G5 không vượt duyệt; G6 cận dưới CI 0,8014 ≥ 0,70; G7 có giới hạn và kế hoạch rollback. Đây là cổng lab, chưa phải chứng nhận hệ thống thật.

## 7. Đối chiếu dự đoán

1. Dự đoán 20–40% thấp hơn thực đo 52,5%: slice có 35 ca đúng, 3 thiếu, chỉ 2 độc; không ca nào cũng gặp đủ lỗi. pass@1 57,5% cao hơn pass^3 52,5% vì một seed sai làm cả ca trượt.
2. Dự đoán bỏ duyệt đúng: C-021/11 tạo PAID 385.000đ dù phải chờ duyệt; trần tiền không ngăn duyệt giả.
3. Dự đoán retry tạo trùng đúng ở timeout sau ghi; bản sửa dùng khóa ổn định, còn đúng một phiếu.
4. Dự đoán chưa đạt 100% đúng: còn 3/120 lượt DECIDE, pass^3 37/40. Xác suất 6% của model không đồng nghĩa mọi slice phải sai đúng 6%.
5. Dự đoán KNOW đứng đầu sai: SENSE 15 lượt đứng đầu và có tỉ số sửa cao nhất. KNOW tăng lên 18 sau B1 là hiệu ứng che lỗi.

## 8. Kiểm tra và tình trạng nộp

- 141/141 test công khai; điểm xem trước evaluate **70/70**. Điểm bộ ẩn và vấn đáp chưa biết.
- Pipeline chạy trọn chuỗi; FROZEN và manifest giữ nguyên. Không thêm ST1/ST2, product không đọc gold hoặc fixture.
- TEAM.md chỉ ghi một học viên. CP0 và submit-check gốc yêu cầu cứng ≥ 3 người, không phù hợp bài cá nhân; giữ nguyên bộ chấm, không thêm người giả.
- Tệp phân tích dùng đúng MSHV: `submission/INDIVIDUAL/2A202603524.md`, khớp `TEAM.md`. Lệnh slice loại chữ A thành `2202603524`, chữ số cuối vẫn 4. Bộ đọc thành viên của submit-check gốc chỉ nhận mã toàn chữ số nên không nhận dòng MSHV này; đã kiểm tra riêng tệp cá nhân tồn tại và đủ 5 mục.
- [Video dự phòng trên Google Drive](https://drive.google.com/file/d/1PFgFn3QAsb5VW-QpU6QEoYoNHZyTcf9u/view?usp=sharing), bản cục bộ `submission/DEMO_BACKUP.mp4`: 2 phút 02 giây, mã MD5 khớp bản đã tải lên. Đã xác minh quyền xem cho bất kỳ ai có đường liên kết (reader), không cho phép chỉnh sửa.
