"""
- Đây là file được xây dựng từ quá trình phân tích, xử lý và kiểm thử dữ liệu
trên hai notebook `B1.Ipynb và B2.Ipynb`.
- Các bước xử lý được tổ chức lại thành các hàm độc lập, giữ nguyên logic nghiệp vụ và được điều phối
thông qua hàm main() cho  toàn bộ quy trình ETL.
"""

import logging
from pathlib import Path

import pandas as pd

ETL_DIR = Path(__file__).resolve().parent
DATA_DIR = ETL_DIR.parents[2] / "data"
OUTPUT_DIR = ETL_DIR / "output"
logger = logging.getLogger(__name__)


# Yêu cầu B3 (log số dòng ở mỗi bước)
def setup_logging() -> None:
    """Cấu hình log ra terminal, không nhận tham số và không trả về dữ liệu."""
    logging.basicConfig(level=logging.INFO, format="%(levelname)s | %(message)s\n")


# =============================== B1 ===============================


# B1 — Cell 5
def load_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Đọc hai CSV từ DATA_DIR, trả về bảng thanh toán gốc và bảng ca điều trị."""
    df_thanh_toan_raw = pd.read_csv(DATA_DIR / "thanh_toan_raw.csv", encoding="utf-8-sig")
    df_ca_dieu_tri = pd.read_csv(DATA_DIR / "ca_dieu_tri.csv", encoding="utf-8-sig")

    logger.info("Đã đọc %d giao dịch và %d ca điều trị", len(df_thanh_toan_raw), len(df_ca_dieu_tri))
    return df_thanh_toan_raw, df_ca_dieu_tri


# B1 — Cell 9, phần 1a
def standardize_columns(df_thanh_toan_raw: pd.DataFrame) -> pd.DataFrame:
    """Nhận bảng thanh toán gốc, trả về bảng mới đã đổi tên cột theo thứ tự nguồn."""
    new_cols = [
        "ma_gd",
        "ca_id",
        "khach_hang_id",
        "chi_nhanh",
        "ngay_tt",
        "so_tien",
        "phuong_thuc",
        "ghi_chu",
    ]
    mapping = dict(zip(df_thanh_toan_raw.columns, new_cols, strict=True))
    df_thanh_toan_raw = df_thanh_toan_raw.rename(columns=mapping)

    logger.info("Đổi tên cột: %d dòng", len(df_thanh_toan_raw))
    return df_thanh_toan_raw


# B1 — Cell 9–10
def standardize_customer_id(df_thanh_toan_raw: pd.DataFrame) -> None:
    """Chuẩn hóa mã khách hàng **TRỰC TIẾP** trên bảng đã đổi tên cột, chỉ ghi log mã lỗi."""
    df_thanh_toan_raw["khach_hang_id"] = df_thanh_toan_raw["khach_hang_id"].str.strip().str.upper()
    ma_kh_hop_le = df_thanh_toan_raw["khach_hang_id"].str.fullmatch(r"KH[0-9]{4}", na=False)

    logger.info(
        "Mã khách hàng: %d dòng, %d mã thiếu hoặc sai định dạng",
        len(df_thanh_toan_raw),
        (~ma_kh_hop_le).sum(),
    )


# B1 — Cell 13–14
def remove_duplicates(df_thanh_toan_raw: pd.DataFrame) -> pd.DataFrame:
    """Trả về bảng thanh toán giữ dòng đầu mỗi nhóm trùng toàn bộ cột và index gốc."""
    so_dong_trung = df_thanh_toan_raw.duplicated().sum()
    df_thanh_toan_non_dup = df_thanh_toan_raw.drop_duplicates()

    logger.info(
        "Loại trùng: %d dòng, loại %d, còn %d dòng, còn trùng %d",
        len(df_thanh_toan_raw),
        so_dong_trung,
        len(df_thanh_toan_non_dup),
        df_thanh_toan_non_dup.duplicated().sum(),
    )
    return df_thanh_toan_non_dup


# B1 — Cell 18–21
def standardize_branch(df_thanh_toan_non_dup: pd.DataFrame) -> pd.DataFrame:
    """Nhận bảng đã loại trùng, trả về bảng mới có mã chi nhánh thay cho tên."""
    df_thanh_toan_non_dup = df_thanh_toan_non_dup.rename(columns={"chi_nhanh": "chi_nhanh_id"})
    chi_nhanh = df_thanh_toan_non_dup["chi_nhanh_id"]
    ten_chi_nhanh = chi_nhanh.str.strip().str.lower()

    chi_nhanh_chuan = (
        ten_chi_nhanh.str.replace(r"^(?:quận|quan|q\.?)\s*(\d+)$", r"q\1", regex=True)
        .str.replace(r"^(?:tp\s+)?thủ đức$", "thu duc", regex=True)
        .str.replace(r"^(?:q\.\s*)?gò vấp$", "go vap", regex=True)
    )

    chi_nhanh_mapping = {
        "q1": "CN01",
        "q3": "CN02",
        "q7": "CN03",
        "thu duc": "CN04",
        "go vap": "CN05",
    }

    df_thanh_toan_non_dup["chi_nhanh_id"] = chi_nhanh_chuan.map(chi_nhanh_mapping)
    logger.info(
        "Chi nhánh: %d dòng, %d cách viết gốc, %d sau khi bỏ khoảng trắng và viết thường, %d sau Regex",
        len(df_thanh_toan_non_dup),
        chi_nhanh.nunique(dropna=False),
        ten_chi_nhanh.nunique(dropna=False),
        chi_nhanh_chuan.nunique(dropna=False),
    )
    return df_thanh_toan_non_dup


# B1 — Cell 23–25
def standardize_payment_method(df_thanh_toan_non_dup: pd.DataFrame) -> None:
    """Chuẩn hóa trực tiếp cột phương thức thanh toán trên bảng đã loại trùng."""
    phuong_thuc = df_thanh_toan_non_dup["phuong_thuc"].str.strip().str.lower()
    phuong_thuc_thanh_toan_chuan = (
        phuong_thuc.str.replace(r"^(?:tiền mặt|tien mat|tm|cash\.?)$", "tien_mat", regex=True)
        .str.replace(r"^(?:ck|chuyen khoan|chuyển khoản|bank transfer\.?)$", "chuyen_khoan", regex=True)
        .str.replace(r"^(?:thẻ|the|quẹt thẻ|pos\.?)$", "the", regex=True)
    )
    df_thanh_toan_non_dup["phuong_thuc"] = phuong_thuc_thanh_toan_chuan

    logger.info(
        "Phương thức thanh toán: %d dòng, %d cách viết trước Regex, %d sau Regex",
        len(df_thanh_toan_non_dup),
        phuong_thuc.nunique(dropna=False),
        phuong_thuc_thanh_toan_chuan.nunique(dropna=False),
    )


# B1 — Cell 28
def standardize_date(df_thanh_toan_non_dup: pd.DataFrame, df_thanh_toan_raw: pd.DataFrame) -> None:
    """Lấy ngày gốc theo index và cập nhật **TRỰC TIẾP** ngày thanh toán trên bảng đã loại trùng."""
    ngay_tt_goc = df_thanh_toan_raw.loc[df_thanh_toan_non_dup.index, "ngay_tt"]

    # Chuẩn hóa ngày tt
    ngay_tt_chuan = pd.to_datetime(ngay_tt_goc, format="%d/%m/%Y", errors="coerce")

    # Mỗi lần đọc lại chuỗi gốc, chỉ bổ sung những ngày còn thiếu.
    """
    - ngay_thu_lai là một Series mới, parse lại toàn bộ `ngay_tt_goc` theo định dạng của vòng hiện tại.
    - ngay_tt_chuan.fillna(ngay_thu_lai) quay về Series cũ, chỉ điền vào các ô đang NaT.
    - Cả hai Series đều parse từ `ngay_tt_goc` => index giống nhau => fillna khớp theo nhãn index
    """
    for dinh_dang in ("%d-%m-%Y", "%Y-%m-%d"):
        ngay_thu_lai = pd.to_datetime(ngay_tt_goc, format=dinh_dang, errors="coerce")
        ngay_tt_chuan = ngay_tt_chuan.fillna(
            ngay_thu_lai
        )  # dòng nào của cột `ngay_tt_chuan` còn bị Nat thì fillna mới nhận diện

    df_thanh_toan_non_dup["ngay_tt"] = ngay_tt_chuan

    logger.info("Ngày thanh toán: %d dòng, %d ngày không hợp lệ", len(ngay_tt_chuan), ngay_tt_chuan.isna().sum())


# B1 — Cell 31
def standardize_amount(df_thanh_toan_non_dup: pd.DataFrame, df_thanh_toan_raw: pd.DataFrame) -> None:
    """Lấy tiền gốc theo index và cập nhật **TRỰC TIẾP** số tiền VND trên bảng đã loại trùng."""
    so_tien_goc = df_thanh_toan_raw.loc[df_thanh_toan_non_dup.index, "so_tien"]
    so_tien_goc = so_tien_goc.astype("string").str.strip().str.removesuffix("đ").str.strip()

    # Kiểm tra phân nhóm nghìn trước khi bỏ dấu phân cách, giữ dấu âm của khoản hoàn.
    mau_tien = r"-?(?:[0-9]+|[0-9]{1,3}(?:\.[0-9]{3})+|[0-9]{1,3}(?:,[0-9]{3})+)"
    dinh_dang_tien = so_tien_goc.str.fullmatch(mau_tien, na=False)

    # where giữ nguyên số dòng (giữ value tại TRUE, FALSE => value = NA)
    so_tien_chuan = so_tien_goc.where(dinh_dang_tien).str.replace(r"[.,]", "", regex=True).astype("Int64")
    df_thanh_toan_non_dup["so_tien"] = so_tien_chuan

    logger.info(
        "Số tiền: %d dòng, %d giao dịch hoàn tiền, %d dòng thiếu hoặc sai định dạng",
        len(so_tien_chuan),
        (so_tien_chuan < 0).sum(),
        so_tien_chuan.isna().sum(),
    )


# B1 — Cell 33–36
def validate_transactions(df_thanh_toan_non_dup: pd.DataFrame, df_ca_dieu_tri: pd.DataFrame) -> None:
    """Kiểm tra ngày, tiền và mã ca theo bảng ca điều trị, ghi trực tiếp lý do lỗi vào bảng thanh toán."""

    # Ngày thanh toán bị thiếu hoặc không hợp lệ
    loi_ngay = df_thanh_toan_non_dup["ngay_tt"].isna()

    # - Số tiền bị thiếu hoặc không hợp lệ
    loi_tien = df_thanh_toan_non_dup["so_tien"].isna()

    # Mã ca không tồn tại trong bảng ca điều trị.
    loi_ma_ca = ~df_thanh_toan_non_dup["ca_id"].isin(df_ca_dieu_tri["ca_id"])

    logger.info(
        "Kiểm tra %d dòng: %d lỗi ngày, %d lỗi tiền, %d lỗi mã ca",
        len(df_thanh_toan_non_dup),
        loi_ngay.sum(),
        loi_tien.sum(),
        loi_ma_ca.sum(),
    )

    # Một giao dịch có thể có nhiều lỗi, nối theo thứ tự ngày, tiền, mã ca.
    df_thanh_toan_non_dup["ly_do_loi"] = ""

    df_thanh_toan_non_dup.loc[loi_ngay, "ly_do_loi"] += "Ngày không hợp lệ - "
    df_thanh_toan_non_dup.loc[loi_tien, "ly_do_loi"] += "Tiền không hợp lệ - "
    df_thanh_toan_non_dup.loc[loi_ma_ca, "ly_do_loi"] += "Mã ca không hợp lệ - "

    df_thanh_toan_non_dup["ly_do_loi"] = df_thanh_toan_non_dup["ly_do_loi"].str.rstrip("- ")

    logger.info("Số dòng theo lý do lỗi: %s", df_thanh_toan_non_dup["ly_do_loi"].value_counts().to_dict())


# B1 — Cell 37, phần tách giao dịch và kiểm tra 7d
def split_transactions(
    df_thanh_toan_non_dup: pd.DataFrame, df_thanh_toan_raw: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Tách bảng đã kiểm tra thành bảng hợp lệ và bảng lỗi có ngày, tiền lấy từ bảng gốc."""
    co_loi = df_thanh_toan_non_dup["ly_do_loi"] != ""

    df_fact_thanh_toan = df_thanh_toan_non_dup.loc[~co_loi].drop(columns="ly_do_loi")
    df_thanh_toan_loi = df_thanh_toan_non_dup.loc[co_loi].copy()

    # Giữ ngày và số tiền gốc trong file lỗi để đối chiếu thay vì chỉ thấy NaT hoặc NA.
    cot_goc = ["ngay_tt", "so_tien"]
    df_thanh_toan_loi[cot_goc] = df_thanh_toan_raw.loc[df_thanh_toan_loi.index, cot_goc]

    assert len(df_fact_thanh_toan) + len(df_thanh_toan_loi) == len(df_thanh_toan_non_dup)
    assert not df_fact_thanh_toan["ma_gd"].isin(df_thanh_toan_loi["ma_gd"]).any()

    logger.info("Tách giao dịch: %d hợp lệ, %d lỗi", len(df_fact_thanh_toan), len(df_thanh_toan_loi))
    return df_fact_thanh_toan, df_thanh_toan_loi


# B1 — Cell 37, phần 7e
def export_b1(df_fact_thanh_toan: pd.DataFrame, df_thanh_toan_loi: pd.DataFrame) -> None:
    """Ghi bảng hợp lệ và bảng lỗi thành hai CSV trong OUTPUT_DIR, bỏ index."""
    OUTPUT_DIR.mkdir(exist_ok=True)
    df_fact_thanh_toan.to_csv(OUTPUT_DIR / "fact_thanh_toan.csv", index=False, encoding="utf-8-sig")
    df_thanh_toan_loi.to_csv(OUTPUT_DIR / "thanh_toan_loi.csv", index=False, encoding="utf-8-sig")
    logger.info("Xuất B1: %d dòng hợp lệ, %d dòng lỗi", len(df_fact_thanh_toan), len(df_thanh_toan_loi))


# =============================== B2 ===============================


# B2 — Cell 3
def load_reconciliation_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Đọc CSV hợp lệ do B1 xuất và CSV ca điều trị, trả về hai bảng để đối soát."""
    df_fact_thanh_toan = pd.read_csv(OUTPUT_DIR / "fact_thanh_toan.csv", encoding="utf-8-sig")
    df_ca_dieu_tri = pd.read_csv(DATA_DIR / "ca_dieu_tri.csv", encoding="utf-8-sig")

    logger.info("Đọc dữ liệu đối soát: %d giao dịch, %d ca điều trị", len(df_fact_thanh_toan), len(df_ca_dieu_tri))
    return df_fact_thanh_toan, df_ca_dieu_tri


# B2 — Cell 5–6
def recalculate_amount(df_ca_dieu_tri: pd.DataFrame) -> None:
    """Tính lại thành tiền và cập nhật **TRỰC TIẾP** các ca sai công thức trong `bảng ca điều trị`."""
    thanh_tien_tinh_lai = df_ca_dieu_tri["so_luong"] * df_ca_dieu_tri["don_gia"] - df_ca_dieu_tri["giam_gia"]

    # Bool mask xác định ca có `thanh_tien` SAI
    # (True => là ca có `thanh_tien` SAI)
    sai_thanh_tien = df_ca_dieu_tri["thanh_tien"] != thanh_tien_tinh_lai

    # Giữ số tiền trước và sau khi tính lại để đối chiếu các ca sai.
    df_ca_sai = df_ca_dieu_tri.loc[sai_thanh_tien, ["ca_id", "thanh_tien"]].rename(
        columns={"thanh_tien": "thanh_tien_goc (sai cthuc)"}
    )

    # Chỉ lấy value tại vị trí True gán lại cho cột `thanh_tien_tinh_lai`
    # Các cột tham gia phép tính đều là Series có cùng index của df_ca_dieu_tri
    df_ca_sai["thanh_tien_tinh_lai"] = thanh_tien_tinh_lai.loc[sai_thanh_tien]

    # Cập nhật các ca "sai_thanh_tien" trong "df_ca_dieu_tri"
    df_ca_dieu_tri.loc[sai_thanh_tien, "thanh_tien"] = df_ca_sai["thanh_tien_tinh_lai"]

    logger.info(
        "Thành tiền: %d ca, sửa %d ca, còn %d ca sai công thức",
        len(df_ca_dieu_tri),
        len(df_ca_sai),
        (df_ca_dieu_tri["thanh_tien"] != thanh_tien_tinh_lai).sum(),
    )


# B2 — Cell 7
def check_null(df: pd.DataFrame, col_name: str) -> None:
    """Nhận bảng và tên cột, ghi log số giá trị thiếu mà không sửa dữ liệu."""
    col = df[col_name]
    total_rows = len(col)
    non_null = col.count()
    null_rows = col.isna().sum()

    logger.info("Cột %s: %d dòng, %d có giá trị, %d thiếu", col_name, total_rows, non_null, null_rows)
    if total_rows == non_null:
        logger.info("Cột %s không có giá trị thiếu", col_name)
    else:
        logger.info("Cột %s có %d giá trị thiếu (%.2f%%)", col_name, null_rows, null_rows / total_rows * 100)


# B2 — Cell 10
def aggregate_payments(df_fact_thanh_toan: pd.DataFrame) -> pd.DataFrame:
    """Nhận các giao dịch hợp lệ, trả về tổng thực thu theo ca sau khi tính cả khoản hoàn."""

    # Tổng tiền đã thu tính theo "ca điều trị"
    # Giữ các giao dịch âm trong phép cộng để trừ khoản hoàn tiền.
    total_tien_cdt = (
        df_fact_thanh_toan.groupby("ca_id", as_index=False)["so_tien"].sum().rename(columns={"so_tien": "tong_so_tien"})
    )

    logger.info(
        "Tổng hợp %d giao dịch, gồm %d khoản hoàn, thành %d ca",
        len(df_fact_thanh_toan),
        (df_fact_thanh_toan["so_tien"] < 0).sum(),
        len(total_tien_cdt),
    )
    return total_tien_cdt


# B2 — Cell 12
def merge_treatments_payments(df_ca_dieu_tri: pd.DataFrame, total_tien_cdt: pd.DataFrame) -> pd.DataFrame:
    """Ghép ca điều trị với tổng thực thu, trả về bảng đối soát giữ đủ các ca."""

    """
    - `thanh_tien` từ `ca_dieu_tri.csv` là số tiền phải thu sau khi tính = công thức.
    - `tong_so_tien` là TỔNG `so_tien` theo ca trong `fact_thanh_toan.csv`, đã tính cả KHOẢN HOÀN "âm".
    -  NaN ở cột thực thu nghĩa là chưa có giao dịch hợp lệ (ca_id không tồn tại trong bảng total_tien_cdt).
    """
    df_doi_soat_ca = pd.merge(df_ca_dieu_tri, total_tien_cdt, on="ca_id", how="left", indicator=True).rename(
        columns={"thanh_tien": "so_tien_phai_thu", "tong_so_tien": "so_tien_thuc_thu"}
    )

    logger.info("Ghép dữ liệu: %d ca điều trị, %d dòng sau khi ghép", len(df_ca_dieu_tri), len(df_doi_soat_ca))
    return df_doi_soat_ca


# B2 — Cell 14–15
def classify_payment_status(df_doi_soat_ca: pd.DataFrame) -> None:
    """Gán trực tiếp trạng thái vào bảng đối soát và ghi log số ca theo từng trạng thái."""
    df_doi_soat_ca["trang_thai"] = ""

    trang_thai_du = df_doi_soat_ca["so_tien_thuc_thu"] == df_doi_soat_ca["so_tien_phai_thu"]
    trang_thai_thieu = df_doi_soat_ca["so_tien_thuc_thu"] < df_doi_soat_ca["so_tien_phai_thu"]
    trang_thai_thua = df_doi_soat_ca["so_tien_thuc_thu"] > df_doi_soat_ca["so_tien_phai_thu"]
    trang_thai_chua_thanh_toan = df_doi_soat_ca["so_tien_thuc_thu"].isna()

    df_doi_soat_ca.loc[trang_thai_du, "trang_thai"] = "du"
    df_doi_soat_ca.loc[trang_thai_thieu, "trang_thai"] = "thieu"
    df_doi_soat_ca.loc[trang_thai_thua, "trang_thai"] = "thua"
    df_doi_soat_ca.loc[trang_thai_chua_thanh_toan, "trang_thai"] = "chua_thanh_toan"

    # Hiển thị cả những trạng thái không có ca nào.
    bang_trang_thai = (
        df_doi_soat_ca["trang_thai"]
        .value_counts()
        .reindex(["du", "chua_thanh_toan", "thieu", "thua"], fill_value=0)
        .to_frame(name="Số ca")
    )

    bang_trang_thai.loc["Tổng"] = bang_trang_thai["Số ca"].sum()
    logger.info("Trạng thái thanh toán: %s", bang_trang_thai["Số ca"].to_dict())


# B2 — Cell 17
def calculate_receivables(df_doi_soat_ca: pd.DataFrame) -> None:
    """Thêm trực tiếp cột công nợ không âm của từng ca vào bảng đối soát."""
    # Thực thu có thể là NaN (chưa thanh toán)
    # vì khi thực hiện LEFT JOIN, có những ca điều trị chưa có giao dịch thanh toán hợp lệ tương ứng.
    # Chỉ coi thực thu thiếu là 0 trong phép tính công nợ.
    df_doi_soat_ca["cong_no"] = (
        df_doi_soat_ca["so_tien_phai_thu"] - df_doi_soat_ca["so_tien_thuc_thu"].fillna(0)
    ).clip(lower=0)

    logger.info("Tính công nợ cho %d ca", len(df_doi_soat_ca))


# B2 — Cell 18
def summarize_branches(df_doi_soat_ca: pd.DataFrame) -> pd.DataFrame:
    """Nhận bảng đối soát có công nợ, trả về năm chỉ tiêu theo mã chi nhánh."""
    # Cộng công nợ từng ca để tiền trả thừa của ca này không bù nợ cho ca khác.
    df_tong_hop_chi_nhanh = df_doi_soat_ca.groupby("chi_nhanh_id", as_index=False).agg(
        so_ca=("ca_id", "size"),
        doanh_thu=("so_tien_phai_thu", "sum"),
        da_thu=("so_tien_thuc_thu", "sum"),
        cong_no=("cong_no", "sum"),
        so_ca_chua_thanh_toan=("trang_thai", lambda cot: (cot == "chua_thanh_toan").sum()),
    )

    logger.info("Tổng hợp %d ca theo %d chi nhánh", len(df_doi_soat_ca), len(df_tong_hop_chi_nhanh))
    return df_tong_hop_chi_nhanh


# B2 — Cell 20
def export_b2(df_doi_soat_ca: pd.DataFrame, df_tong_hop_chi_nhanh: pd.DataFrame) -> None:
    """Ghi bảng đối soát và bảng tổng hợp chi nhánh thành hai CSV, bỏ cột kiểm tra JOIN."""
    df_doi_soat_ca.drop(columns="_merge").to_csv(OUTPUT_DIR / "doi_soat_ca.csv", index=False, encoding="utf-8-sig")
    df_tong_hop_chi_nhanh.to_csv(OUTPUT_DIR / "tong_hop_chi_nhanh.csv", index=False, encoding="utf-8-sig")
    logger.info("Xuất B2: %d ca điều trị, %d chi nhánh", len(df_doi_soat_ca), len(df_tong_hop_chi_nhanh))


# B3 — Điều phối B1 và B2
def main() -> None:
    """Đọc dữ liệu nguồn, chạy lần lượt B1 và B2 rồi ghi bốn CSV vào OUTPUT_DIR."""
    setup_logging()

    # B1 — Chuẩn hóa và tách giao dịch.
    df_thanh_toan_raw, df_ca_dieu_tri = load_data()
    df_thanh_toan_raw = standardize_columns(df_thanh_toan_raw)
    standardize_customer_id(df_thanh_toan_raw)

    df_thanh_toan_non_dup = remove_duplicates(df_thanh_toan_raw)
    df_thanh_toan_non_dup = standardize_branch(df_thanh_toan_non_dup)

    standardize_payment_method(df_thanh_toan_non_dup)
    standardize_date(df_thanh_toan_non_dup, df_thanh_toan_raw)
    standardize_amount(df_thanh_toan_non_dup, df_thanh_toan_raw)

    validate_transactions(df_thanh_toan_non_dup, df_ca_dieu_tri)

    df_fact_thanh_toan, df_thanh_toan_loi = split_transactions(df_thanh_toan_non_dup, df_thanh_toan_raw)

    # Export B1 file (fact_thanh_toan.csv, thanh_toan_loi.csv)
    export_b1(df_fact_thanh_toan, df_thanh_toan_loi)

    # B2 — Đọc lại CSV hợp lệ của B1 để đối soát theo ca và tổng hợp theo chi nhánh.
    df_fact_thanh_toan, df_ca_dieu_tri = load_reconciliation_data()
    recalculate_amount(df_ca_dieu_tri)
    check_null(df_fact_thanh_toan, "so_tien")

    total_tien_cdt = aggregate_payments(df_fact_thanh_toan)

    df_doi_soat_ca = merge_treatments_payments(df_ca_dieu_tri, total_tien_cdt)

    classify_payment_status(df_doi_soat_ca)
    calculate_receivables(df_doi_soat_ca)

    df_tong_hop_chi_nhanh = summarize_branches(df_doi_soat_ca)

    # Export B2 file (doi_soat_ca.csv, tong_hop_chi_nhanh.csv)
    export_b2(df_doi_soat_ca, df_tong_hop_chi_nhanh)


# MAIN
if __name__ == "__main__":
    main()
