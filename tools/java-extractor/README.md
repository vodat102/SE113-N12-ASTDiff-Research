# Java AST-Diff Extractor · Task 06

Đầu ra kỹ thuật riêng của Team 12. Phân tích hai phiên bản của một tệp Java. JavaParser xuất cây cú pháp có kiểu, thông tin thuộc tính và vị trí. Python ghép hàm và nút, xuất JSON cùng bản mô tả ngắn. Chỉ đọc mã nguồn đích. Không biên dịch hoặc chạy chương trình đích, không gọi mô hình.

## Chạy nhanh

Đọc BAT_DAU.txt để có hướng dẫn trên Windows. Gói cần Python từ 3.10. Chỉ các lệnh thực thi Java mới cần JDK. Đã kiểm tra trên Linux x86-64, CPython 3.12.16, OpenJDK 21.0.13.1 và JavaParser Core 3.26.3. Dùng JDK 21 có jdk.compiler và java trên PATH. Công cụ dùng chế độ chạy tệp nguồn của Java. Có kèm JAR gốc từ Maven Central, thông tin nguồn và giấy phép trong lib. Không cần Maven hay pip cho quy trình mặc định. Trên Linux, thay py bằng python3.

```powershell
py kiem_tra.py
py kiem_tra.py --run
py extract.py examples/CheckoutBefore.java examples/CheckoutAfter.java --json checkout.json
```

Dùng tệp .java UTF-8, chấp nhận BOM. Tên tệp không nhất thiết giống tên lớp. Để thử cặp khác, thay hai đường dẫn bằng tệp Before và After theo đúng thứ tự. Chỉ định tên JSON mới vì lệnh ghi đè tệp đầu ra đã chọn. Khi lỗi cú pháp hoặc trùng chữ ký, chương trình báo lỗi với mã thoát khác 0. Dữ liệu từ lần chạy cũ không phải kết quả của lần chạy bị lỗi.

## Phạm vi xử lý

1. src/JavaTree.java dùng JavaParser ở mức ngôn ngữ Java 21, tắt gắn chú thích. Cây giữ loại nút, thuộc tính theo vai trò, thứ tự các danh sách và vùng mã. Khoảng trắng định dạng, ghi chú và Javadoc nằm ngoài khóa so sánh. Khoảng trắng trong chuỗi được giữ lại.
2. extract.py ghép theo đường dẫn lớp trong tệp, tên phương thức và kiểu tham số theo cú pháp. Constructor có tên <init>. Dấu hiệu $enum$ và $field$ chỉ chủ sở hữu hằng enum và lớp ẩn danh khởi tạo trực tiếp cho trường. Hàm cục bộ trong thân hàm bao được quy về hàm bao. Đổi tên hoặc đổi kiểu tham số thường tạo một xóa và một thêm. Đổi thứ tự các phương thức không tạo sửa đổi thân hàm.
3. So sánh đệ quy theo vai trò. Căn danh sách câu lệnh bằng SequenceMatcher trên cây đã bỏ vị trí. Ghép đối số cùng độ dài theo vị trí. Khối thay thế ghép theo thứ tự, không tìm chuỗi sửa đổi tối thiểu. Biểu thức nối dài có thể tạo một vùng sửa thay vì nhiều thao tác lá. Một thay đổi thật có thể sinh nhiều dòng edits. Các sửa trong thân lớp ẩn danh gắn với trường cũng có thể được ghi ở cấp trường.
4. input_slice truy ngược tên qua khởi tạo biến cục bộ, gán và điều kiện bao. Đây là xấp xỉ theo tên, chưa xét thứ tự định nghĩa, che tên, bí danh, tham số truyền qua nhiều hàm hoặc các đường đi điều khiển. callers giới hạn trong cùng lớp với tên và số đối số tương thích, receiver rỗng, this hoặc tên lớp. Các overload cùng số đối số còn nghi ngờ đi vào ambiguous_callers. Chưa giải quyết kiểu thật, kế thừa, liên kết động, lời gọi xuyên tệp hoặc thư viện.
5. Chỉ nhận các cặp tệp riêng lẻ. So sánh tên lớp trong tệp, không dùng tên gói để ghép hàm. Thay đổi import, khai báo kiểu, khối khởi tạo hoặc siêu dữ liệu ngoài hàm được báo riêng trong other_changes. Không diễn giải mảng changed_functions rỗng thành kết luận tương đương ngữ nghĩa. Không gửi đầu ra trực tiếp tới các prompt pytest của P1.

## Hợp đồng JSON

schema.json dùng JSON Schema Draft 2020-12 cho phần chung với hàm to_json của delta_ast.py. Giữ các trường bổ sung.

| Trường | Ý nghĩa |
|---|---|
| changed_functions | Chữ ký hàm hoặc constructor có sửa trực tiếp |
| changed_globals | Tên trường sửa trong Java |
| input_slice | Tên tham số và biến trung gian theo hàm |
| callers | Ứng viên gọi trực tiếp không mơ hồ theo quy tắc cú pháp |
| edits | Thao tác, loại nút, đường dẫn, hàm, vùng mã, mã trước và sau, chi tiết |
| methods | Thông tin Before và After riêng về tham số, toán tử, vị trí, lời gọi và ứng viên chưa phân giải |
| other_changes | Nhãn thay đổi ngoài phạm vi phương thức |

Các trường tóm tắt dùng After khi còn hàm, dùng Before nếu xóa hàm. Xem methods để so sánh cả hai phía. Dòng và cột bắt đầu từ 1, gồm hai đầu. Cột đếm đơn vị UTF-16, tab tính một đơn vị. Với toán tử có token xác định, trả vị trí toán tử. Ở trường hợp còn lại trả vùng nút. Cờ elif_ được giữ để đọc cùng lược đồ, phần Java dùng đường dẫn nút. Lược đồ chung cho phép hai ngôn ngữ biểu diễn một sửa đổi ở độ chi tiết khác nhau. Đầu ra không bảo đảm quan hệ nhân quả hay tính đúng nghiệp vụ.

## Tái lập và bằng chứng

- kiem_tra.py đọc SHA256SUMS.txt và đối chiếu bằng chứng đã lưu. --run chạy 40 fixture cùng hai cặp minh họa. Kết quả mới nằm ở runs/check, không sửa bản ghi tại evidence. Dùng phân tích trên mã tin cậy với quyền người dùng thông thường.
- Để tái chạy 20 cặp thật, dùng hai lệnh sau. Lệnh đầu tải 40 tệp ở commit cố định qua raw.githubusercontent.com vào local và kiểm tra SHA-256. Lệnh sau chạy ngoại tuyến bằng JavaParser và bộ đọc JDK cũ. Cần mạng cho bước tải. Nếu không tải được, báo cáo và kiểm tra mặc định vẫn dùng được.

```powershell
py fetch.py
py kiem_tra.py --real
```

- real.json có đường dẫn, SHA cha duy nhất và SHA con, hash hai tệp, chữ ký cùng dòng và đoạn neo đã chọn từ bản vá. Đã đối chiếu từng bản vá với nguồn Git, sau đó tải lại độc lập. Có thể chạy py tools/check_git.py PATH_TO_BARE_REPOS git_check.csv nếu có các kho Git bare đặt theo tên cuối của slug ở cùng thư mục. Chỉ đọc đối tượng Git, áp bản vá trong thư mục tạm. Kiểm tra nguồn gốc được lưu ở evidence/git.csv.
- Bộ so sánh cũ là ChangeSlice.java của bản JDK. JdkBatch.java và jdk_reference.py ghép mã trong thư mục tạm để chạy theo lô. Hai lỗi J19, J20 nằm ở bản cũ. Cột jdk_diagnostic lưu thông báo trùng chữ ký. Bản mới không cần visitor cũ khi chạy extract.py.
- So chữ ký kỳ vọng và thực tế sau khi bỏ khoảng trắng. Một vị trí khớp nếu thuộc đúng chữ ký và có vùng sửa ở đúng phía bao phủ dòng neo. Đếm 22 dòng neo trên 19 cặp có đổi mã, J08 đổi Javadoc. Không chấm mọi token, toán tử, cạnh gọi hay độ tối thiểu của bản sửa bằng 22 dòng này. Bộ ví dụ chọn thủ công trong quá trình phát triển, có dùng để sửa công cụ. Không phải tập kiểm định độc lập. Mỗi cặp đại diện một đường dẫn, không đại diện toàn commit.
- Có thể kiểm tra lại phần lược đồ nếu có thư viện Python jsonschema. Trong thư mục java-extractor đặt cạnh tv3_astdiff và experiments của repo, chạy các lệnh dưới đây. Công cụ chỉ nhập bộ trích xuất Python của nhóm từ đường dẫn đã chọn.

```powershell
py validate.py --real --schema
py tools/check_python.py ../tv3_astdiff/src/delta_ast.py ../experiments/p0/extraction/llm_inputs.jsonl runs/python
```

evidence/python_check.json ghi hash của phiên bản Python dùng để kiểm tra. Cặp minh họa Checkout được chuyển thủ công từ P01 để so ngưỡng 12 giờ. Không xác lập tương đương Python và Java về phép chia số âm, tràn số hoặc hành vi toàn hàm.

## Đưa lên GitHub sau khi An duyệt

Thêm thư mục java-extractor tại gốc repo, cùng cấp với tv3_astdiff. Không ghi đè mã thử cũ hoặc bộ kết quả P0, P1. Bản đóng gói đã có JAR, giấy phép, mã kiểm tra và bảng đối chiếu. Kiểm tra quy ước quản lý tệp nhị phân của nhóm khi tích hợp. Nếu lưu phụ thuộc bên ngoài Git, khôi phục đúng JAR từ địa chỉ tại lib/NOTICE.txt và đối chiếu SHA-256 trước khi chạy. Không đưa local, runs, môi trường Python hay khóa API lên Git. File PAPER_TASK06.md là đoạn nháp phụ lục kỹ thuật riêng, chưa chèn vào bản Word.
