import logging

import pandas as pd

# Dùng lại các hàm làm sạch của B1 trong main.py.
from intern_dw.etl import main as b1

FACT_THANH_TOAN = b1.OUTPUT_DIR / "fact_thanh_toan.csv"
logger = logging.getLogger(__name__)


def main() -> None:
    """
    Làm sạch lô bổ sung theo B1, ghép vào fact_thanh_toan.csv và loại các dòng trùng hoàn toàn.
    """
    b1.setup_logging()

    # Đọc ngày cùng kiểu với kết quả B1 để so sánh toàn bộ các cột sau khi ghép.
    df_dich = pd.read_csv(FACT_THANH_TOAN, parse_dates=["ngay_tt"], encoding="utf-8-sig")

    # Làm sạch lô bổ sung và dùng bảng ca điều trị để kiểm tra mã ca.
    df_thanh_toan_bo_sung = pd.read_csv(b1.DATA_DIR / "thanh_toan_bo_sung.csv", encoding="utf-8-sig")
    df_ca_dieu_tri = pd.read_csv(b1.DATA_DIR / "ca_dieu_tri.csv", encoding="utf-8-sig")

    logger.info("fact_thanh_toan.csv có %d giao dịch, lô bổ sung có %d dòng", len(df_dich), len(df_thanh_toan_bo_sung))

    # Giữ ngày và tiền gốc để B1 đối chiếu theo index sau khi loại trùng.
    df_thanh_toan_bo_sung = b1.standardize_columns(df_thanh_toan_bo_sung)
    b1.standardize_customer_id(df_thanh_toan_bo_sung)

    # Lần 1: chỉ loại các dòng trùng hoàn toàn trong lô bổ sung, như ở B1.
    df = b1.remove_duplicates(df_thanh_toan_bo_sung)
    df = b1.standardize_branch(df)

    b1.standardize_payment_method(df)
    b1.standardize_date(df, df_thanh_toan_bo_sung)
    b1.standardize_amount(df, df_thanh_toan_bo_sung)

    b1.validate_transactions(df, df_ca_dieu_tri)

    df_hop_le, df_loi = b1.split_transactions(df, df_thanh_toan_bo_sung)

    # Ghép các dòng hợp lệ vào sau dữ liệu đích và đánh lại index cho bảng đã ghép.
    df_tong = pd.concat(objs=[df_dich, df_hop_le], ignore_index=True)

    # Lần 2: so sánh toàn bộ các cột sau chuẩn hóa, kể cả với các dòng đã nạp từ trước.
    # Cùng `ma_gd` nhưng khác thông tin thì giữ cả hai vì chưa có căn cứ để loại một dòng.
    df_ket_qua = b1.remove_duplicates(df_tong)

    df_ket_qua.to_csv(FACT_THANH_TOAN, index=False, encoding="utf-8-sig")

    logger.info(
        "Bỏ qua %d dòng lỗi, loại %d dòng trùng hoàn toàn sau khi ghép. fact_thanh_toan.csv có %d dòng",
        len(df_loi),
        len(df_tong) - len(df_ket_qua),
        len(df_ket_qua),
    )


if __name__ == "__main__":
    main()
