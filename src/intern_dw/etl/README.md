# Phần B - Python ETL

Chạy [main.py](main.py) để làm sạch giao dịch (B1), đối soát theo ca điều trị và tổng hợp theo chi nhánh (B2). Chương trình chạy độc lập với hai notebook.

## Cài đặt

Dự án dùng Python 3.13 và [uv](https://docs.astral.sh/uv/getting-started/installation/). Trong PowerShell, chạy lệnh sau tại thư mục gốc của dự án để tạo môi trường `.venv` nếu chưa có và cài các gói theo phiên bản đã khóa trong [uv.lock](../../../uv.lock).

```powershell
uv sync --locked --inexact
```

**Lưu ý:** Phần A và phần B dùng chung môi trường `.venv`. Nếu đã chạy thành công lệnh trên trong dự án này và môi trường cùng các gói phụ thuộc chưa thay đổi, có thể bỏ qua bước này.

Tùy chọn `--inexact` giữ lại các gói đã cài thêm trong `.venv`, chẳng hạn như `ipykernel` để chạy notebook.

## Dữ liệu đầu vào

| File                          | Nội dung                                  |
| ----------------------------- | ----------------------------------------- |
| `data/thanh_toan_raw.csv`     | Giao dịch thanh toán và hoàn tiền         |
| `data/ca_dieu_tri.csv`        | Danh sách ca điều trị và số tiền phải thu |
| `data/thanh_toan_bo_sung.csv` | Lô giao dịch dành cho câu thưởng          |

## Cách chạy

Từ thư mục gốc, chạy lệnh sau trong PowerShell.

```powershell
.\.venv\Scripts\python.exe -X utf8 .\src\intern_dw\etl\main.py
```

Terminal hiển thị số dòng ở từng bước. B2 đọc lại `fact_thanh_toan.csv` do B1 vừa xuất. Các ca sai công thức được tính lại trong bộ nhớ, giữ nguyên CSV nguồn.

### Câu thưởng — Nạp bổ sung

Sau khi chạy `main.py`, chạy [bonus.py](bonus.py) từ thư mục gốc.

```powershell
.\.venv\Scripts\python.exe -X utf8 .\src\intern_dw\etl\bonus.py
```

1. Đọc [fact_thanh_toan.csv](output/fact_thanh_toan.csv) và chuyển `ngay_tt` về cùng kiểu ngày với kết quả B1.
2. Dùng các hàm B1 để chuẩn hóa `thanh_toan_bo_sung.csv`, loại dòng trùng trong lô và tách giao dịch hợp lệ.
3. Ghép giao dịch hợp lệ với dữ liệu hiện có, loại các dòng trùng toàn bộ các cột rồi ghi lại vào chính `fact_thanh_toan.csv`. Giữ giao dịch cùng `ma_gd` nhưng khác ngày, số tiền hoặc thông tin khác.

Cả 52 dòng bổ sung đều hợp lệ. Lần đầu, 12 dòng đã có trong bảng nên chỉ thêm 40 dòng mới. Khi nạp lại, cả 52 dòng đều trùng và kết quả vẫn là **2.745 dòng**.

**Thứ tự chạy lại.** Mỗi lần chạy `main.py`, B1 tạo lại bảng thanh toán với 2.705 dòng. Chạy tiếp `bonus.py` để có đủ 2.745 giao dịch, sau đó sao chép file này vào `data/` nếu cần cập nhật nguồn Power BI.

## Kết quả

`main.py` ghi bốn file vào [src/intern_dw/etl/output/](output/). `bonus.py` chỉ cập nhật bảng thanh toán. Hai bảng B2 vẫn đối soát theo 2.705 giao dịch ban đầu.

| File                     | Nội dung                                                                   |
| ------------------------ | -------------------------------------------------------------------------- |
| `fact_thanh_toan.csv`    | 2.705 giao dịch hợp lệ sau B1, 2.745 sau câu thưởng                        |
| `thanh_toan_loi.csv`     | 12 giao dịch lỗi kèm lý do, ngày và số tiền gốc                            |
| `doi_soat_ca.csv`        | Số tiền phải thu, thực thu, trạng thái và công nợ của 2.781 ca             |
| `tong_hop_chi_nhanh.csv` | Số ca, doanh thu, đã thu, công nợ và số ca chưa thanh toán của 5 chi nhánh |
