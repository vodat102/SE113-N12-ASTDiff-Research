# Kiểm tra trước phát hành ngày 31/12/2026

| Phạm vi | Kết quả | Dữ liệu |
|---|---|---|
| Nguồn GitHub và giấy phép | 76/76 đúng SHA-256 | Hai phiên bản cho 19 dự án |
| Mẫu đầu vào | 209/209 trùng mã băm | 11 bước mỗi cặp, bước sau dùng dấu giữ chỗ |
| Chạy kiểm tra không cần khóa | 798 vị trí, 1.254 bước | Không gửi yêu cầu tới mô hình |
| Chạy lại ca viết tay | 38 ca khớp trên 19 cặp, mỗi cặp một strict hit | Linux ngắt mạng, bộ witness của Task 05 v2 |
| Mô phỏng sổ theo dõi | 627 bước duy nhất mỗi mô hình, 12 cửa sổ quota giả lập | Không có yêu cầu trả phí hay khóa thật |
| Mô phỏng xử lý lỗi | 401, 429, 503, timeout, phiên bản sai, phản hồi thiếu khối mã, quá giới hạn đầu vào, thay đổi hash | Kiểm tra dừng, chờ, ghi nhận và chạy tiếp |
| Chấm thử trên dữ liệu dựng | 798 dòng suite, 42 dòng tổng hợp, 936 dòng đối chiếu, 6 McNemar, 24 phân tích kích thước | 6 slot chứa cùng witness H20, 792 slot giả lập lỗi. Đã bỏ kết quả giả sau kiểm tra |

Không có kết quả DETECT chính thức của hai mô hình trong gói. Không dùng số giả lập trong paper. Chưa thử trực tiếp trên máy Windows của An, chưa build ảnh Docker. Lệnh prepare xác minh môi trường sinh tại máy người chạy. Giá trị thật của API và hạn mức do nhà cung cấp quyết định.

Để kiểm tra cơ chế lưu tiếp bằng phản hồi giả sau prepare, có thể dùng py .\docs\simulate.py khi không có phiên đang chạy. Dữ liệu tạm bị xóa khi thoát. Lệnh này chỉ phục vụ kiểm thử, không cần chạy để bắt đầu nghiên cứu.
