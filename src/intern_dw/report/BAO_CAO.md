# BÁO CÁO PHÂN TÍCH DỮ LIỆU

**Nha Khoa Parkway · Quý 3/2026 · Dữ liệu giả lập của 5 chi nhánh**

## Xem nhanh kết quả và cách làm

| Yêu cầu đề bài                                                    | Xem kết quả                                                                                                                                                                                                                                 | Xem logic xử lý                                                                                                                                                                              |
| ----------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **A · SQL** (`sql/`)                                              | Ảnh kết quả từng câu · [A1](../sql/results/A1_pic.png) · [A2](../sql/results/A2_pic.png) · [A3](../sql/results/A3_pic.png) · [A4](../sql/results/A4_pic.png) · [A5](../sql/results/A5_pic.png)                                              | [5 truy vấn PostgreSQL](../sql/tong_5_cau.sql) · [Đối chiếu từng câu với ảnh kết quả](../../../README.md#phần-a--sql)                                                                        |
| **B · Python** (`python/` trong đề, [`etl/`](../etl/) trong repo) | **4 CSV** · [Giao dịch hợp lệ](../etl/output/fact_thanh_toan.csv) · [Giao dịch lỗi](../etl/output/thanh_toan_loi.csv) · [Đối soát từng ca](../etl/output/doi_soat_ca.csv) · [Tổng hợp theo chi nhánh](../etl/output/tong_hop_chi_nhanh.csv) | [README và lệnh chạy](../etl/README.md) · [Làm sạch và đối soát](../etl/main.py) · [Nạp bổ sung, loại trùng](../etl/bonus.py)                                                                |
| **C · Power BI** (`powerbi/`)                                     | [Dashboard một trang (PDF)](../powerbi/result/phan_C.pdf) · [Ảnh Model View](../powerbi/result/model_view_final.png)                                                                                                                        | [Mô hình và các measure DAX (.pbix)](../powerbi/phan_C.pbix) · [Giải thích các bảng và quan hệ](#13-phần-c--power-bi)                                                                        |
| **Báo cáo** (tối đa 2 trang)                                      | [BAO_CAO.md](BAO_CAO.md)                                                                                                                                                                                                                    | [Giả định và quy ước](#1-giả-định-và-quy-ước-nghiệp-vụ) · [Lỗi dữ liệu và cách xử lý](#2-lỗi-dữ-liệu-và-cách-xử-lý) · [3 nhận xét và đề xuất (C4)](#3-nhận-xét-và-đề-xuất-theo-dashboard-c4) |

**Vì sao số liệu B2 và Power BI khác nhau?** B2 đối soát và tổng hợp theo chi nhánh trên 2.705 giao dịch ban đầu. File `fact_thanh_toan.csv` và dashboard dùng 2.745 giao dịch sau khi nạp thêm 40 giao dịch mới ở câu thưởng.

## 1. Giả định và quy ước nghiệp vụ

### 1.1. Phần A — SQL

| Nguồn                                              | Giả định và lý do                                                                                                                                                           |
| -------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [A1.sql](../sql/A1.sql) và [A2.sql](../sql/A2.sql) | Dùng `thanh_tien` gốc và chi nhánh ghi trên ca điều trị. A2 dùng `RANK()` để giữ tất cả bác sĩ đồng hạng trong ba hạng đầu mỗi chi nhánh vì đề không quy định tiêu chí phụ. |
| [A4.sql](../sql/A4.sql)                            | Tính lượt quay lại từ ngày thứ 1 đến ngày thứ 60 sau lần điều trị đầu tiên. Nhiều dịch vụ cùng ngày có thể thuộc một lần khám.                                              |

**Giới hạn của A4.** Dữ liệu kết thúc ngày 30/09/2026. Khách khám lần đầu vào cuối quý có ít hơn 60 ngày theo dõi nên tỷ lệ quay lại có thể bị đánh giá thấp.

### 1.2. Phần B — Python ETL

Trong cột Nguồn, `B1_main.py` và `B2_main.py` lần lượt chỉ phần làm sạch và phần đối soát trong cùng tệp [main.py](../etl/main.py).

| Nguồn                                                                                                                   | Giả định và lý do                                                                                                                                                    |
| ----------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| [B1_main.py - remove_duplicates()](../etl/main.py#L72)                                                                  | Chỉ loại dòng trùng toàn bộ các cột sau chuẩn hóa. Giữ giao dịch cùng mã nhưng khác thông tin để tránh loại nhầm các lần trả góp hoặc hoàn tiền.                     |
| [B1_main.py - standardize_branch()](../etl/main.py#L88)                                                                 | Quy các cách viết tên chi nhánh về cùng mã, ví dụ “Q.1” và “Quận 1” cùng ứng với CN01.<br>CN01: Quận 1 - CN02: Quận 3 - CN03: Quận 7<br>CN04: Thủ Đức - CN05: Gò Vấp |
| [B2_main.py - recalculate_amount()](../etl/main.py#L262)                                                                | Khi thành tiền gốc sai, dùng số lượng × đơn giá − giảm giá để đối soát. Giữ nguyên tệp nguồn.                                                                        |
| [B2_main.py - classify_payment_status()](../etl/main.py#L342)                                                           | Xếp 191 ca chưa ghi nhận giao dịch hợp lệ vào nhóm chưa thanh toán.                                                                                                  |
| [B2_main.py - calculate_receivables()](../etl/main.py#L369) và [B2_main.py - summarize_branches()](../etl/main.py#L382) | Chỉ coi thực thu bị thiếu là 0 khi tính nợ. Giới hạn nợ từng ca ở mức thấp nhất là 0 trước khi cộng theo chi nhánh để tránh bù trừ giữa các ca.                      |

### 1.3. Phần C — Power BI

**C1 — [Mô hình sao](../powerbi/result/model_view_final.png).** Năm bảng **Dimension** cung cấp thông tin để lọc và phân tích theo chi nhánh (`dim_chi_nhanh`), bác sĩ (`dim_bac_si`), dịch vụ (`dim_dich_vu`), khách hàng (`dim_khach_hang`) và thời gian (`dim_date`). Ba bảng **Fact** ghi nhận từng sự kiện nghiệp vụ.

| Bảng Fact          | Mỗi dòng đại diện cho                                             | Ngày liên kết với `dim_date` |
| ------------------ | ----------------------------------------------------------------- | ---------------------------- |
| `fact_lich_hen`    | Một lịch hẹn của khách hàng với bác sĩ tại một chi nhánh.         | `ngay_hen`                   |
| `fact_ca_dieu_tri` | Một dịch vụ được thực hiện trong một lần khách hàng đến điều trị. | `ngay_dieu_tri`              |
| `fact_thanh_toan`  | Một giao dịch thanh toán hoặc hoàn tiền cho một ca điều trị.      | `ngay_tt`                    |

Cả 12 quan hệ đều là một-nhiều, lọc một chiều từ Dimension đến Fact. Các bảng Fact dùng chung Dimension và không nối trực tiếp với nhau. Chi nhánh và bác sĩ lọc độc lập để tránh nhiều đường lọc đến cùng một bảng Fact. Doanh thu theo chi nhánh ghi trên ca, phù hợp với A2 và 4 ca lệch chi nhánh ở A5.

Bảng ngày tạo bằng DAX bao phủ liên tục năm 2026. Power Query giữ thành tiền gốc và tính lại theo B2.

- **Khách hàng.** Tỷ lệ khách đến = số lịch `da_den` / (số lịch `da_den` + số lịch `khong_den`) × 100%. Loại lịch `huy`. Khách mới tính theo ngày tạo và chi nhánh đăng ký.
- **Thời gian.** Doanh thu và số ca tính theo ngày điều trị. Khi chọn tháng 8/2026, Power BI so sánh doanh thu tháng 8 với tháng 7/2026. Khi xem tổng nhiều tháng, **Doanh thu tháng trước** và **% tăng trưởng** đều để trống. **% tăng trưởng** cũng để trống nếu một trong hai tháng thiếu doanh thu hoặc doanh thu tháng trước bằng 0.
- **Thanh toán.** [Dashboard](../powerbi/result/phan_C.pdf) dùng 2.745 giao dịch sau bổ sung, còn B2 dùng 2.705 giao dịch ban đầu. **Đã thu** tính theo ngày thanh toán. **Công nợ** tính riêng cho từng ca điều trị trong kỳ, kể cả các khoản thanh toán sau kỳ đến cuối dữ liệu.

## 2. Lỗi dữ liệu và cách xử lý

### 2.1. Ca điều trị

[Kiểm tra A5](../sql/A5.sql) phát hiện **15/2.781 ca có lỗi (0,54%)**. Mỗi ca trong nhóm này chỉ mắc một loại lỗi.

| Lỗi                                    | Số ca | Ví dụ và cách xử lý                                                                               |
| -------------------------------------- | ----: | ------------------------------------------------------------------------------------------------- |
| Lịch hẹn không tồn tại                 |     5 | CA00198 tham chiếu LH92486. Ghi nhận để đối chiếu, giữ nguyên mã lịch hẹn.                        |
| Chi nhánh của ca và lịch hẹn khác nhau |     4 | CA00297 thuộc CN05, lịch hẹn LH00320 thuộc CN01. Tính doanh thu theo chi nhánh của ca.            |
| Thành tiền sai công thức               |     6 | CA00353 ghi 500.000 đồng. B2 tính lại thành 1.500.000 đồng cho 3 đơn vị, mỗi đơn vị 500.000 đồng. |

Sau khi tính lại 6 ca sai công thức, doanh thu [B2](../etl/output/tong_hop_chi_nhanh.csv) đạt 7.525.130.000 đồng, cao hơn **2.400.000 đồng** so với 7.522.730.000 đồng theo dữ liệu gốc ở [A1](../sql/A1.sql).

### 2.2. Giao dịch thanh toán

Từ 2.757 dòng ban đầu, B1 loại 40 dòng trùng, tách [12 giao dịch lỗi](../etl/output/thanh_toan_loi.csv) và giữ lại 2.705 giao dịch hợp lệ để đối soát ở B2.

| Vấn đề              | Số dòng | Cách xử lý                                           |
| ------------------- | ------: | ---------------------------------------------------- |
| Trùng hoàn toàn     |      40 | Giữ dòng đầu tiên trong mỗi nhóm trùng.              |
| Ngày không hợp lệ   |       3 | Tách riêng các ngày như 31/02/2026 và 2026-13-05.    |
| Thiếu số tiền       |       4 | Ghi nhận lỗi và giữ trống số tiền để đối chiếu.      |
| Mã ca không tồn tại |       5 | Tách khỏi dữ liệu đối soát, giữ mã gốc và lý do lỗi. |

**Chuẩn hóa dữ liệu.** B1 xử lý khoảng trắng và chữ hoa, chữ thường ở 136 dòng mã khách hàng, quy 21 cách viết tên chi nhánh về 5 mã và 12 cách viết phương thức thanh toán về 3 nhóm. Giữ dấu âm của 8 giao dịch hoàn tiền khi tính thực thu.

**[Câu thưởng](../etl/bonus.py).** Trong 52 giao dịch bổ sung, 12 dòng trùng hoàn toàn với dữ liệu đã có. Chương trình ghi trực tiếp 40 giao dịch mới vào [fact_thanh_toan.csv](../etl/output/fact_thanh_toan.csv). Bảng tăng từ 2.705 lên 2.745 dòng và giữ nguyên khi nạp lại cùng lô.

## 3. Nhận xét và đề xuất theo dashboard (C4)

| Nhận xét                                                                                                                                                                                                                      | Đề xuất hành động                                                                                                                                                                                                                          |
| ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Số ca điều trị giảm liên tục từ 1.005 ca tháng 7 xuống 787 ca tháng 9. Nhưng trong cùng thời gian, doanh thu trung bình mỗi ca lại tăng từ 2,40 triệu lên 2,94 triệu đồng.                                                    | Phân tích số ca và doanh thu trung bình theo từng nhóm dịch vụ, kết hợp với khối lượng công việc của từng bác sĩ để xác định nhu cầu thực tế, từ đó chủ động phân bổ nhân sự, vật tư và đào tạo chuyên môn phù hợp.                        |
| Doanh thu tháng 9 giảm 17,19% so với tháng 8, tương đương 480,98 triệu đồng. Mức giảm tập trung chủ yếu tại Thủ Đức và Quận 7, trong khi Quận 1 và Quận 3 vẫn tăng trưởng.                                                    | Ưu tiên rà soát hoạt động tại Thủ Đức và Quận 7 thông qua số ca điều trị, cơ cấu dịch vụ, lịch làm việc của bác sĩ và số ngày hoạt động thực tế. Kết hợp phản hồi khách hàng nếu có để xác định nguyên nhân và đưa ra biện pháp cải thiện. |
| Ba nhóm dịch vụ Implant, Thẩm mỹ và Chỉnh nha chiếm 82,64% tổng doanh thu trong khi chỉ chiếm 31,75% tổng số ca điều trị, cho thấy giá trị doanh thu trung bình mỗi ca của các nhóm này cao hơn mức trung bình toàn hệ thống. | Ưu tiên phát triển năng lực chuyên môn, chuẩn bị nhân lực và trang thiết bị cho ba nhóm dịch vụ này. Thử nghiệm các chiến dịch quảng cáo có mục tiêu và đánh giá hiệu quả trước khi mở rộng ngân sách.                                     |
