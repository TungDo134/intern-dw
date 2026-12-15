-- =================== A4 (8 điểm) =================== --

-- Với khách hàng mới (ngày tạo trong quý 3/2026) đã có ít nhất một ca điều trị:
-- Bao nhiêu phần trăm quay lại điều trị thêm trong vòng 60 ngày kể từ ca đầu tiên? Chia theo nguồn khách hàng.

/* 
GIẢ ĐỊNH 2
Không tính các dịch vụ phát sinh trong cùng ngày là một lần quay lại,
vì một lần khám có thể bao gồm nhiều dịch vụ.
*/

-- Có thể dùng INNER JOIN thay cho LEFT JOIN kết hợp HAVING
-- để loại bỏ khách hàng chưa có ca điều trị.

-- Điều kiện quay lại trong vòng 60 ngày: 0 < X <= 60
-- Với X = Ngày điều trị tiếp theo - Ngày điều trị đầu tiên.
WITH
    -- CTE ngay_KH_dieu_tri_dau_tien
    -- Lọc khách hàng được tạo trong quý 3/2026 và có ít nhất một ca điều trị.
    -- Dùng MIN để xác định ngày điều trị đầu tiên của từng khách hàng.
    ngay_KH_dieu_tri_dau_tien AS (
        SELECT kh.khach_hang_id, kh.nguon, MIN(cdt.ngay_dieu_tri::date) AS "Ngày điều trị đầu tiên"
        FROM
            khach_hang kh
            LEFT JOIN ca_dieu_tri cdt ON kh.khach_hang_id = cdt.khach_hang_id
        WHERE
            kh.ngay_tao::date >= '2026-07-01'
            AND kh.ngay_tao::date < '2026-10-01'
        GROUP BY
            kh.khach_hang_id,
            kh.nguon
        HAVING
            count(cdt.ca_id) >= 1
    ),
    -- CTE khach_hang_quay_lai
    -- Sử dụng kết quả từ "CTE ngay_KH_dieu_tri_dau_tien",
    -- JOIN với ca_dieu_tri để đối chiếu toàn bộ lịch sử điều trị.
    -- Dùng CASE WHEN để đánh dấu các ca quay lại trong vòng 60 ngày.
    -- Dùng MAX để xác định khách hàng có ít nhất một lần quay lại hợp lệ.
    khach_hang_quay_lai AS (
        SELECT cte.khach_hang_id, cte.nguon, MAX(
                CASE
                    WHEN (
                        cdt.ngay_dieu_tri::date - cte."Ngày điều trị đầu tiên"
                    ) BETWEEN 1 AND 60  THEN 1
                    ELSE 0
                END
            ) AS "Có quay lại"
        FROM
            ngay_KH_dieu_tri_dau_tien cte
            JOIN ca_dieu_tri cdt ON cte.khach_hang_id = cdt.khach_hang_id
        GROUP BY
            cte.khach_hang_id,
            cte.nguon
    )
    -- Sử dụng kết quả từ "CTE khach_hang_quay_lai",
    -- GROUP BY theo nguồn khách hàng để tính tỷ lệ quay lại.
    -- Vì mỗi khách hàng chỉ có một dòng với cờ "Có quay lại" bằng 0 hoặc 1,
    -- nên AVG của cờ này chính là tỷ lệ khách hàng quay lại.
SELECT
    cte2.nguon,
    ROUND(
        AVG(cte2."Có quay lại") * 100,
        2
    ) AS "Tỷ lệ quay lại trong 60 ngày (%)"
FROM khach_hang_quay_lai cte2
GROUP BY
    nguon
ORDER BY nguon;

