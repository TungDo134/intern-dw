-- =================== A5 (7 điểm) =================== --
-- Viết truy vấn kiểm tra chất lượng bảng `ca_dieu_tri`, tìm các ca có một trong các lỗi sau, kèm loại lỗi:
-- `lich_hen_id` không có trong bảng `lich_hen`
-- chi nhánh của ca khác chi nhánh của lịch hẹn
-- `thanh_tien` không khớp công thức

-- UNION ALL ghép các kết quả theo thứ tự cột, mỗi dòng tương ứng với một lỗi của một ca.
-- Ép hai cột đối chiếu sang text để hiển thị được cả mã và số tiền.
-- 1. `lich_hen_id` không có trong bảng `lich_hen`
CREATE TEMP TABLE bang_loi AS (
    SELECT
        cdt.ca_id AS "Ca lỗi",
        'Lịch hẹn không tồn tại' AS "Loại Lỗi",
        cdt.lich_hen_id::text AS "Lịch hẹn (CDT)",
        lh.lich_hen_id::text AS "Lịch hẹn (LH)"
    FROM ca_dieu_tri cdt
        LEFT JOIN lich_hen lh ON cdt.lich_hen_id = lh.lich_hen_id
    WHERE
        lh.lich_hen_id IS NULL
    UNION ALL
    -- 2. Chi nhánh của 'ca_dieu_tri' != chi nhánh của lịch hẹn
    SELECT cdt.ca_id, 'Chi nhánh không khớp', cdt.chi_nhanh_id::text, lh.chi_nhanh_id::text
    FROM ca_dieu_tri cdt
        LEFT JOIN lich_hen lh ON cdt.lich_hen_id = lh.lich_hen_id
    WHERE
        cdt.chi_nhanh_id != lh.chi_nhanh_id
    UNION ALL
    -- 3. `thanh_tien` không khớp công thức
    SELECT cdt.ca_id, 'Thành tiền sai công thức', cdt.thanh_tien::text, (
            cdt.so_luong * cdt.don_gia - cdt.giam_gia
        )::text
    FROM ca_dieu_tri cdt
    WHERE
        cdt.so_luong * cdt.don_gia - cdt.giam_gia <> cdt.thanh_tien
    ORDER BY "Ca lỗi", "Loại Lỗi"
);

SELECT * FROM bang_loi;

SELECT COALESCE("Loại Lỗi", 'Tổng') AS "Loại Lỗi", count(*) AS "Số lỗi"
FROM bang_loi
GROUP BY
    ROLLUP ("Loại Lỗi")
ORDER BY GROUPING("Loại Lỗi");