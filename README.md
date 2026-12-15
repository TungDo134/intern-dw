# Bài test kỹ năng Thực tập sinh Data Warehouse — Nha Khoa Parkway

Repository lưu trữ bài làm cho bài test kỹ năng Thực tập sinh Data Warehouse (SQL, Python ETL, Power BI) trên bộ dữ liệu giả lập hoạt động quý 3/2026 của chuỗi 5 chi nhánh nha khoa.

> **Lưu ý về cấu trúc:** Dự án được tổ chức theo cấu trúc Python package (`src/intern_dw/`) để thuận tiện quản lý môi trường bằng `uv`. Các phần nộp bài theo yêu cầu đề thi được điều hướng trực tiếp trong bảng dưới đây.

---

## Điều hướng nhanh các phần nộp bài

| Hạng mục theo đề                    | Vị trí trong repo                                                    | Mô tả                                                                                                                                                     |
| :---------------------------------- | :------------------------------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Phần A — SQL** (`sql/`)           | [`src/intern_dw/sql/`](src/intern_dw/sql/)                           | File truy vấn [`phan_A.sql`](src/intern_dw/sql/phan_A.sql) (PostgreSQL) và thư mục [`results/`](src/intern_dw/sql/results/) chứa kết quả (ảnh chụp / CSV) |
| **Phần B — Python ETL** (`python/`) | [`src/intern_dw/etl/`](src/intern_dw/etl/)                           | Mã nguồn ETL, [`README.md`](src/intern_dw/etl/README.md) hướng dẫn chạy và 4 file CSV đầu ra trong [`output/`](src/intern_dw/etl/output/)                 |
| **Phần C — Power BI** (`powerbi/`)  | [`src/intern_dw/powerbi/`](src/intern_dw/powerbi/)                   | File `.pbix`, bản xuất PDF dashboard và ảnh chụp màn hình Data Model                                                                                      |
| **Báo cáo** (`BAO_CAO.md` / `.pdf`) | [`src/intern_dw/report/BAO_CAO.md`](src/intern_dw/report/BAO_CAO.md) | Tổng hợp giả định đã đặt, lỗi dữ liệu phát hiện và nhận xét phần C4                                                                                       |

---

## Cấu trúc thư mục dự án

```text
intern-dw/
├── data/                           # 8 file CSV dữ liệu đầu vào
│   ├── bac_si.csv
│   ├── ca_dieu_tri.csv
│   ├── chi_nhanh.csv
│   ├── dich_vu.csv
│   ├── khach_hang.csv
│   ├── lich_hen.csv
│   ├── thanh_toan_bo_sung.csv
│   └── thanh_toan_raw.csv
├── src/
│   └── intern_dw/
│       ├── sql/                    # Phần A: Truy vấn SQL & kết quả
│       │   ├── phan_A.sql
│       │   └── results/
│       ├── etl/                    # Phần B: Python ETL, README & đầu ra CSV
│       │   ├── README.md
│       │   └── output/
│       ├── powerbi/                # Phần C: Power BI (.pbix, PDF, ảnh Model)
│       ├── report/                 # Báo cáo tổng hợp
│       │   └── BAO_CAO.md
│       ├── utils/                  # Tiện ích hỗ trợ
│       │   └── import_csv.py       # Kết nối PostgreSQL & cấu hình đường dẫn data/
│       └── dic_tree.py             # Script xuất cây thư mục dự án
├── pyproject.toml                  # Khai báo dependencies & metadata dự án
├── uv.lock                         # Lockfile môi trường uv
├── .python-version                 # Phiên bản Python (3.13)
├── .gitignore
└── README.md
```

---

## Công nghệ sử dụng

- **Ngôn ngữ:** Python `>= 3.13` (quản lý môi trường bằng [`uv`](https://docs.astral.sh/uv/))
- **Cơ sở dữ liệu (Phần A):** PostgreSQL (`sqlalchemy`, `psycopg2-binary`)
- **Xử lý dữ liệu (Phần B):** `pandas`, `numpy`, `python-dotenv`
- **Trực quan hóa (Phần C):** Power BI Desktop

---

## Hướng dẫn cài đặt môi trường

### 1. Clone repository & cài đặt thư viện

```bash
git clone <repo-url>
cd intern-dw
uv sync
```

_(Nếu không dùng `uv`, có thể cài đặt các gói liệt kê trong `pyproject.toml` trên môi trường Python `>= 3.13`.)_

### 2. Cấu hình biến môi trường (`.env`)

Tạo file `.env` tại thư mục gốc `intern-dw/` để cấu hình kết nối PostgreSQL (được sử dụng bởi [`import_csv.py`](src/intern_dw/utils/import_csv.py)):

```env
DB_HOST=localhost
DB_PORT=5432
DB_NAME=<ten_database>
DB_USER=<tai_khoan_postgres>
DB_PASSWORD=<mat_khau>
```

> File `.env` đã được khai báo trong `.gitignore` để tránh lộ thông tin kết nối khi đẩy lên GitHub.

---

## Hướng dẫn thực thi từng phần

- **Phần A (SQL — PostgreSQL):**
  - Nạp 6 bảng dữ liệu gốc từ `data/` vào PostgreSQL.
  - Xem toàn bộ câu truy vấn tại [`src/intern_dw/sql/phan_A.sql`](src/intern_dw/sql/phan_A.sql) và kết quả đối chiếu tại [`src/intern_dw/sql/results/`](src/intern_dw/sql/results/).
- **Phần B (Python ETL):**
  - Xem hướng dẫn cài đặt và lệnh chạy chi tiết tại [`src/intern_dw/etl/README.md`](src/intern_dw/etl/README.md).
  - Các file kết quả (`fact_thanh_toan.csv`, `thanh_toan_loi.csv`, `doi_soat_ca.csv`, `tong_hop_chi_nhanh.csv`) được lưu tại [`src/intern_dw/etl/output/`](src/intern_dw/etl/output/).
- **Phần C (Power BI) & Báo cáo:**
  - Mở file `.pbix` hoặc xem bản xuất PDF trong [`src/intern_dw/powerbi/`](src/intern_dw/powerbi/).
  - Đọc phần giả định, lỗi dữ liệu phát hiện và nhận xét dashboard tại [`src/intern_dw/report/BAO_CAO.md`](src/intern_dw/report/BAO_CAO.md).
