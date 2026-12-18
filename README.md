# Bài test kỹ năng Thực tập sinh Data Warehouse — Nha Khoa Parkway

Dự án phân tích hoạt động của 5 chi nhánh nha khoa trong quý 3/2026 trên dữ liệu giả lập. Phần SQL khai thác dữ liệu lịch hẹn và ca điều trị. Phần Python làm sạch giao dịch, đối soát số tiền đã thu với số tiền phải thu và tổng hợp công nợ theo chi nhánh. Dashboard Power BI cho phép xem doanh thu, số ca, thực thu và công nợ theo chi nhánh và tháng.

## Xem nhanh kết quả và cách làm

| Yêu cầu đề bài                                                               | Xem kết quả                                                                                                                                                                                                                                                                             | Xem logic xử lý                                                                                                                                                                                                                                                                           |
| ---------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **A · SQL** (`sql/`)                                                         | Ảnh kết quả từng câu · [A1](src/intern_dw/sql/results/A1_pic.png) · [A2](src/intern_dw/sql/results/A2_pic.png) · [A3](src/intern_dw/sql/results/A3_pic.png) · [A4](src/intern_dw/sql/results/A4_pic.png) · [A5](src/intern_dw/sql/results/A5_pic.png)                                   | [5 truy vấn PostgreSQL](src/intern_dw/sql/tong_5_cau.sql) · [Đối chiếu từng câu với ảnh kết quả](#phần-a--sql)                                                                                                                                                                            |
| **B · Python** (`python/` trong đề, [`etl/`](src/intern_dw/etl/) trong repo) | **4 CSV** · [Giao dịch hợp lệ](src/intern_dw/etl/output/fact_thanh_toan.csv) · [Giao dịch lỗi](src/intern_dw/etl/output/thanh_toan_loi.csv) · [Đối soát từng ca](src/intern_dw/etl/output/doi_soat_ca.csv) · [Tổng hợp theo chi nhánh](src/intern_dw/etl/output/tong_hop_chi_nhanh.csv) | [README và lệnh chạy](src/intern_dw/etl/README.md) · [Làm sạch và đối soát](src/intern_dw/etl/main.py) · [Nạp bổ sung, loại trùng](src/intern_dw/etl/bonus.py)                                                                                                                            |
| **C · Power BI** (`powerbi/`)                                                | [Dashboard một trang (PDF)](src/intern_dw/powerbi/result/phan_C.pdf) · [Ảnh Model View](src/intern_dw/powerbi/result/model_view_final.png)                                                                                                                                              | [Mô hình và các measure DAX (.pbix)](src/intern_dw/powerbi/phan_C.pbix) · [Giải thích các bảng và quan hệ](src/intern_dw/report/BAO_CAO.md#13-phần-c--power-bi)                                                                                                                           |
| **Báo cáo** (tối đa 2 trang)                                                 | [BAO_CAO.md](src/intern_dw/report/BAO_CAO.md)                                                                                                                                                                                                                                           | [Giả định và quy ước](src/intern_dw/report/BAO_CAO.md#1-giả-định-và-quy-ước-nghiệp-vụ) · [Lỗi dữ liệu và cách xử lý](src/intern_dw/report/BAO_CAO.md#2-lỗi-dữ-liệu-và-cách-xử-lý) · [3 nhận xét và đề xuất (C4)](src/intern_dw/report/BAO_CAO.md#3-nhận-xét-và-đề-xuất-theo-dashboard-c4) |

**Vì sao số liệu B2 và Power BI khác nhau?** B2 đối soát và tổng hợp theo chi nhánh trên 2.705 giao dịch ban đầu. File `fact_thanh_toan.csv` và dashboard dùng 2.745 giao dịch sau khi nạp thêm 40 giao dịch mới ở câu thưởng.

## Dữ liệu đầu vào

Thư mục `data/` nằm trong [danh sách Git bỏ qua](.gitignore). Sau khi clone repo, tạo thư mục này ở cùng cấp với [pyproject.toml](pyproject.toml) và đặt các CSV từ bộ đề vào đó.

| Phạm vi        | File cần có trong `data/`                                                                                               |
| -------------- | ----------------------------------------------------------------------------------------------------------------------- |
| A — SQL        | `chi_nhanh.csv`, `bac_si.csv`, `dich_vu.csv`, `khach_hang.csv`, `lich_hen.csv`, `ca_dieu_tri.csv`                       |
| B — Python ETL | `thanh_toan_raw.csv`, `ca_dieu_tri.csv` và thêm `thanh_toan_bo_sung.csv` cho câu thưởng                                 |
| C — Power BI   | 6 CSV phần A và `fact_thanh_toan.csv` sau khi chạy câu thưởng. Hai CSV thanh toán thô chỉ dùng ở bước chuẩn bị dữ liệu. |

## Phần A — SQL

| Câu                            | Nội dung                                                                                           | Kết quả                                        |
| ------------------------------ | -------------------------------------------------------------------------------------------------- | ---------------------------------------------- |
| [A1](src/intern_dw/sql/A1.sql) | Doanh thu và số ca theo tháng tại từng chi nhánh                                                   | [Ảnh A1](src/intern_dw/sql/results/A1_pic.png) |
| [A2](src/intern_dw/sql/A2.sql) | Xếp hạng bác sĩ theo doanh thu tại từng chi nhánh, giữ các trường hợp đồng hạng trong top 3        | [Ảnh A2](src/intern_dw/sql/results/A2_pic.png) |
| [A3](src/intern_dw/sql/A3.sql) | Tỷ lệ khách đến theo tháng và chi nhánh, loại lịch đã hủy khỏi mẫu số                              | [Ảnh A3](src/intern_dw/sql/results/A3_pic.png) |
| [A4](src/intern_dw/sql/A4.sql) | Tỷ lệ khách mới quay lại từ ngày thứ 1 đến ngày thứ 60 sau lần điều trị đầu tiên, theo nguồn khách | [Ảnh A4](src/intern_dw/sql/results/A4_pic.png) |
| [A5](src/intern_dw/sql/A5.sql) | Kiểm tra lịch hẹn không tồn tại, chi nhánh không khớp và thành tiền sai công thức                  | [Ảnh A5](src/intern_dw/sql/results/A5_pic.png) |

### Chạy lại các truy vấn

1. Chuẩn bị một cơ sở dữ liệu PostgreSQL trống. Dự án dùng Python 3.13 và [uv](https://docs.astral.sh/uv/getting-started/installation/). Trong PowerShell, chạy lệnh sau tại thư mục gốc của dự án để tạo môi trường `.venv` nếu chưa có và cài các gói theo phiên bản đã khóa trong [uv.lock](uv.lock).

   ```powershell
   uv sync --locked --inexact
   ```

   **Lưu ý:** Phần A và phần B dùng chung môi trường `.venv`. Nếu đã chạy thành công lệnh trên trong dự án này và môi trường cùng các gói phụ thuộc chưa thay đổi, có thể bỏ qua bước này.

2. Tạo file `.env` ở thư mục gốc và điền thông tin kết nối PostgreSQL. Cấu hình này chỉ dùng cho bước nạp dữ liệu phần A.

   ```dotenv
   DB_HOST=localhost
   DB_PORT=5432
   DB_NAME=<ten_database>
   DB_USER=<tai_khoan_postgres>
   DB_PASSWORD=<mat_khau>
   ```

3. **Khởi động PostgreSQL** và kiểm tra máy chủ đã sẵn sàng nhận kết nối tại `DB_HOST` và `DB_PORT` trong `.env`. Nếu dùng Docker, hãy mở Docker Desktop và khởi động container PostgreSQL. Sau đó, chạy [import_csv.py](src/intern_dw/utils/import_csv.py) **một lần** để nạp 6 bảng. Script ghi nối vào bảng hiện có. Chạy lại trên cùng dữ liệu có thể tạo dòng trùng và làm sai kết quả tổng hợp.

   ```powershell
   .\.venv\Scripts\python.exe -X utf8 .\src\intern_dw\utils\import_csv.py
   ```

4. Kết nối tới cơ sở dữ liệu vừa nạp và chạy [tong_5_cau.sql](src/intern_dw/sql/tong_5_cau.sql) hoặc chọn từng câu trong bảng trên. Khi chạy lại A5, mở phiên kết nối mới vì truy vấn tạo bảng tạm `bang_loi`.

## Phần B — Python ETL

Xem [README phần B](src/intern_dw/etl/README.md) để cài đặt, chạy ETL và kiểm tra bốn CSV đầu ra.

| Hạng mục                                                         | Xử lý và kết quả                                                                                                                                                         |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [B1 — Làm sạch](src/intern_dw/etl/B1.Ipynb)                      | Từ 2.757 dòng, loại 40 dòng trùng, tách 12 giao dịch lỗi và giữ 2.705 giao dịch hợp lệ.                                                                                  |
| [B2 — Đối soát](src/intern_dw/etl/B2.Ipynb)                      | Đối soát 2.781 ca và tổng hợp công nợ theo 5 chi nhánh trước khi nạp bổ sung.                                                                                            |
| [B3 — Chạy ETL](src/intern_dw/etl/main.py)                       | Chạy B1 rồi B2, ghi log số dòng từng bước và xuất bốn CSV.                                                                                                               |
| [Câu thưởng — Nạp giao dịch bổ sung](src/intern_dw/etl/bonus.py) | Sau `main.py`, chạy `bonus.py` để ghi thêm 40 giao dịch mới vào [fact_thanh_toan.csv](src/intern_dw/etl/output/fact_thanh_toan.csv). Nạp lại cùng lô vẫn giữ 2.745 dòng. |

## Phần C — Power BI

| Hạng mục                                                                                            | Nội dung                                                                                                                                                                       |
| --------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| [C1 — Mô hình](src/intern_dw/powerbi/result/model_view_final.png)                                   | 5 bảng dimension và 3 bảng fact, liên kết bằng 12 quan hệ một-nhiều. [Giải thích từng bảng và cách lọc dữ liệu](src/intern_dw/report/BAO_CAO.md#13-phần-c--power-bi).          |
| [C2 — 9 measure DAX theo đề](src/intern_dw/powerbi/phan_C.pbix)                                     | Doanh thu, số ca, doanh thu trung bình mỗi ca, doanh thu tháng trước, tỷ lệ tăng trưởng theo tháng, tỷ lệ khách đến, số khách mới, đã thu và công nợ.                          |
| [C3 — Dashboard một trang](src/intern_dw/powerbi/result/phan_C.pdf)                                 | 4 chỉ số chính, doanh thu theo tháng, chi nhánh, nhóm dịch vụ và 5 bác sĩ có doanh thu cao nhất. Mở trang **Dashborad** trong Power BI Desktop để lọc theo chi nhánh và tháng. |
| [C4 — Nhận xét và đề xuất](src/intern_dw/report/BAO_CAO.md#3-nhận-xét-và-đề-xuất-theo-dashboard-c4) | Ba nhận xét kèm đề xuất hành động về số ca và doanh thu trung bình mỗi ca, biến động doanh thu theo chi nhánh và tỷ trọng doanh thu của ba nhóm dịch vụ.                       |

### Làm mới dữ liệu trên máy khác

1. Đặt 8 CSV gốc của đề vào `data/`. Sau khi chạy phần B gồm cả câu thưởng, sao chép [fact_thanh_toan.csv](src/intern_dw/etl/output/fact_thanh_toan.csv) vào `data/`, giữ nguyên tên. Đây là bản sao độc lập nên cần cập nhật lại nếu đầu ra ETL thay đổi.
2. Mở [phan_C.pbix](src/intern_dw/powerbi/phan_C.pbix). Nếu đường dẫn khác máy ban đầu, chọn **Home → Transform data → Data source settings → Data sources in current file**. Chọn từng nguồn CSV → **Change Source** và trỏ đến file tương ứng trong `data/`.
3. Chọn **Close → Apply changes** nếu có thông báo, sau đó chọn **Home → Refresh**. Khi cả hai bộ lọc ở **All**, dashboard hiển thị 2.781 ca, doanh thu 7.525.130.000 đồng, đã thu 7.115.750.000 đồng và công nợ 409.380.000 đồng.
