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

