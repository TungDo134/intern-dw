import os
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import URL

csv_dir = Path(__file__).resolve().parents[3] / "data"

# 6 file đầu dùng cho Phần A
# (không nạp thanh_toan_raw.csv và thanh_toan_bo_sung.csv)
PART_A_FILES = [
    "chi_nhanh.csv",
    "bac_si.csv",
    "dich_vu.csv",
    "khach_hang.csv",
    "lich_hen.csv",
    "ca_dieu_tri.csv",
]


# Import csv => postgres
def import_csv_to_postgres(csv_dir: Path | str) -> None:
    # Read env
    load_dotenv()

    csv_path = Path(csv_dir)
    csv_files = [csv_path / filename for filename in PART_A_FILES]

    missing_files = [f.name for f in csv_files if not f.exists()]
    if missing_files:
        raise FileNotFoundError(f"Thiếu file CSV phần A: {missing_files}")

    url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME"),
    )
    engine = create_engine(url)

    # Print
    print("Thư mục CSV:", csv_path.resolve())
    print("\n File cần nạp (Phần A):", [f.name for f in csv_files])
    print("\n Kết nối tới:", url.render_as_string(hide_password=True))

    # Import
    for csv_file in csv_files:
        table_name = csv_file.stem.lower().replace(" ", "_")
        df = pd.read_csv(csv_file, encoding="utf-8-sig")

        # if_exists="append": append data thay vì xóa + tạo lại
        df.to_sql(table_name, engine, if_exists="append", index=False)
        print(f"Đã import {csv_file.name} -> {table_name} ({len(df)} dòng)")


# Run
if __name__ == "__main__":
    import_csv_to_postgres(csv_dir)
