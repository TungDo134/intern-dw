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

-- =================== A2 (7 điểm) =================== --

-- Ở mỗi chi nhánh, 3 bác sĩ có doanh thu cao nhất quý 3/2026, kèm thứ hạng.
-- Tính theo "chi nhánh" ghi "trên ca điều trị".
-- Dùng CTE để tính thứ hạng trước sau đó truy vấn bên ngoài để lọc các hạng từ "1 -> 3".

/* 
GIẢ ĐỊNH 1 — Cách xác định Top 3 khi có bác sĩ đồng hạng
Trong mỗi chi nhánh, một bác sĩ thuộc Top 3 nếu có ít hơn 3 bác sĩ khác đạt doanh thu cao hơn trong quý. 
RANK() phản ánh đúng cách hiểu này vì thứ hạng bằng 1 cộng với số bác sĩ có doanh thu cao hơn.

Ví dụ, với doanh thu lần lượt là 100, 90, 90 và 80 triệu đồng: 
- RANK():       1, 2, 2, 4. 
- DENSE_RANK(): 1, 2, 2, 3 vì chỉ đếm các mức doanh thu khác nhau => nên sẽ chọn cả 4 bác sĩ => không khớp ý với đề bài.

Đề không quy định tiêu chí phụ để phân biệt các bác sĩ có cùng doanh thu.
Vì vậy, "giữ tất cả bác sĩ đồng hạng trong Top 3" thay vì dùng ROW_NUMBER() để chọn đúng 3 người. 
Một chi nhánh có thể có hơn 3 bác sĩ trong kết quả, chẳng hạn khi thứ hạng là 1, 2, 2, 2 hoặc 1, 2, 3, 3.
*/

WITH
    Top_3_Bsi_DoanhThu_CaoNhat_Quy3 AS (
        SELECT
            cn.chi_nhanh_id,
            cn.ten_chi_nhanh,
            bs.ho_ten,
            SUM(cdt.thanh_tien) AS "Doanh thu",
            rank() OVER (
                PARTITION BY
                    cn.chi_nhanh_id
                ORDER BY SUM(cdt.thanh_tien) DESC
            ) AS "Thứ Hạng" -- Xếp hạng riêng cho từng chi nhánh
        FROM
            ca_dieu_tri cdt
            LEFT JOIN chi_nhanh cn ON cdt.chi_nhanh_id = cn.chi_nhanh_id
            LEFT JOIN bac_si bs ON cdt.bac_si_id = bs.bac_si_id -- Xác định bác sĩ thực hiện ca điều trị
        WHERE
            cdt.ngay_dieu_tri::date >= DATE '2026-07-01'
            AND cdt.ngay_dieu_tri::date < DATE '2026-10-01'
        GROUP BY
            cn.chi_nhanh_id,
            cn.ten_chi_nhanh,
            bs.ho_ten,
            bs.bac_si_id -- Tránh gộp nhầm bác sĩ, chi nhánh trùng tên (nếu có)
    )
    -- Dùng CTE Top_3_Bsi_DoanhThu_CaoNhat_Quy3
SELECT *
FROM
    Top_3_Bsi_DoanhThu_CaoNhat_Quy3
WHERE
    "Thứ Hạng" <= 3;

-- =================== A3 (7 điểm) =================== --
-- Tỷ lệ khách đến theo chi nhánh và theo tháng: số lịch `da_den` chia cho số lịch `da_den` cộng `khong_den`.
-- Lịch đã huỷ không tính. Chi nhánh nào có vấn đề, và bạn sẽ hỏi gì tiếp?

/*
- CN03 có vấn đề - Các câu hỏi: 
- Tháng đó có nhiều ngày nghỉ, lễ? => CN03 có tỉ lệ kéo dài cả quý thấp nhất so với các CN còn lại, nên câu này có vẻ không hợp lí
- Dữ liệu có thiếu sót hay thiếu? => KH thực sự ko đến hay do vấn đề về hệ thống
- Bước nào ở quy trình nào khiến KH gặp khó khăn? => Dẫn đến KH ko đến 
- Các đánh giá về dịch vụ ở CN đó? => Đặc điểm KH ở chi nhánh đó?
*/
SELECT
    cn.chi_nhanh_id,
    cn.ten_chi_nhanh,
    ROUND(
        SUM(
            CASE
                WHEN trang_thai = 'da_den' THEN 1
                ELSE 0
            END
        )::numeric / NULLIF(
            SUM(
                CASE
                    WHEN trang_thai IN ('da_den', 'khong_den') THEN 1
                    ELSE 0
                END
            ),
            0
        ) * 100,
        2
    ) AS "Tỉ lệ KH đến (%)",
    EXTRACT(
        MONTH
        FROM lh.thoi_gian_hen::date
    ) AS "Tháng"
FROM lich_hen lh
    LEFT JOIN chi_nhanh cn ON lh.chi_nhanh_id = cn.chi_nhanh_id
WHERE
    lh.thoi_gian_hen::date >= DATE '2026-07-01'
    AND lh.thoi_gian_hen::date < DATE '2026-10-01'
GROUP BY
    cn.chi_nhanh_id,
    cn.ten_chi_nhanh,
    "Tháng"
ORDER BY "Tỉ lệ KH đến (%)";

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