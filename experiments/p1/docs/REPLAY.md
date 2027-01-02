# Chấm kết quả sau khi thu thập đủ dữ liệu

Bước này dành cho người chấm. Không cần cài Docker để sinh test trên Windows. Dùng máy Linux x86-64 dùng một lần, tách khỏi máy giữ khóa. Dùng bản phát hành sạch, chạy prepare để có local/pairs, đưa duy nhất P1_FINAL.zip vào thư mục hiện tại, không mang theo cơ sở dữ liệu hoặc khóa. Kiểm tra file đầu vào trước khi chạy. Mã sinh bởi mô hình là mã chưa tin cậy.

Đã thử đường chấm trực tiếp trong Linux cách ly với Python 3.12.16, các gói trong design/requirements.txt và dữ liệu kiểm tra. Dockerfile là phương án triển khai tham khảo chưa được build. Nếu chọn Docker, chuẩn bị ảnh ở bước có mạng mà không đưa tệp kết quả vào build context. Chạy bước sau trên máy dùng một lần. Thư mục out phải mới, trống và chỉ dùng cho lần chạy đó.

~~~bash
docker build -f offline/Dockerfile -t team12-p1:v1 .
mkdir out
sudo chown 10001:10001 out
docker run --rm --network none --read-only --cap-drop ALL --security-opt no-new-privileges \
  --pids-limit 128 --memory 2g --cpus 2 --tmpfs /tmp:rw,nosuid,nodev,size=512m \
  -v "$PWD/P1_FINAL.zip:/input.zip:ro" -v "$PWD/out:/out:rw" team12-p1:v1
~~~

Hoặc trong môi trường Linux đã cách ly, chỉ còn loopback, tài khoản không đặc quyền, không có dữ liệu riêng, chỉ cấp quyền ghi thư mục tạm và thư mục kết quả mới. Đặt REQUIRE_OFFLINE=1, PYTEST_DISABLE_PLUGIN_AUTOLOAD=1, OPENBLAS_NUM_THREADS=1 rồi chạy

~~~bash
python3 -B offline/score.py P1_FINAL.zip /out/results
~~~

Xác minh mỗi lần chấm có 798 dòng per_suite.csv, 42 dòng summary.csv, 24 dòng size_sensitivity.csv, 6 dòng mcnemar.csv và 936 dòng contrasts.csv (không tính tiêu đề). Xem primary.json, by_kind.csv, per_test.csv, usage.csv, environment.json. Dùng trình đọc CSV ở chế độ văn bản, tắt diễn giải công thức. Đối chiếu hai lần chấm độc lập trước khi viết kết quả. Một môi trường dùng chung cho nhiều test không bảo đảm cô lập hoàn toàn giữa các test. Điều tra mọi dấu hiệu can thiệp trước khi sử dụng kết quả.

claims.csv chưa được gán nhãn. Tạo bản sao để rà tay, đối chiếu cả rationale không có ca khớp bằng records.jsonl. Dùng định nghĩa trong protocol.md. Ghi rõ số ca không xác minh được. Không coi pass là bằng chứng đúng đặc tả.

## Chuyển vào repo sau duyệt

Giữ nguyên thư mục P1_Freeze và byte gốc. Chỉ đưa mã, thiết kế, tài liệu và manifest đã rà giấy phép lên nhánh riêng khi được duyệt. templates.json có các đoạn mã trích. Không đưa thư mục local, runs, out, tệp ZIP kết quả hoặc thông tin tài khoản lên GitHub. Lưu SHA của commit khi nhóm thực sự đẩy mã. SHA-256 của freeze.json là định danh gói, khác với SHA của commit.
