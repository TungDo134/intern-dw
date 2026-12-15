-- =================== A1 (6 điểm) =================== --

-- Doanh thu và số ca theo từng chi nhánh, theo từng tháng trong quý 3/2026.
-- Kết quả gồm tên chi nhánh, tháng, số ca, doanh thu.
SELECT
    cn.ten_chi_nhanh AS "Tên chi nhánh",
    EXTRACT(
        MONTH
        FROM cdt.ngay_dieu_tri::date
    ) AS "Tháng",
    COUNT(cdt.ca_id) AS "Số ca",
    SUM(cdt.thanh_tien) AS "Doanh thu"
FROM
    chi_nhanh cn
    LEFT JOIN ca_dieu_tri cdt ON cn.chi_nhanh_id = cdt.chi_nhanh_id
    -- Đkien lọc quý 3/2026 
WHERE
    cdt.ngay_dieu_tri::date >= DATE '2026-07-01'
    AND cdt.ngay_dieu_tri::date < DATE '2026-10-01'
GROUP BY
    cn.chi_nhanh_id, -- Tránh gộp nhầm chi nhánh trùng tên (nếu có)
    cn.ten_chi_nhanh,
    "Tháng"
ORDER BY "Tháng", cn.ten_chi_nhanh;

