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

