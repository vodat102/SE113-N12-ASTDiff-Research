# Cách rà lỗi (Vy-2)

Bản này giữ nguyên bảng mã của repo và bổ sung tiêu chí, ví dụ, cách xử lý bất đồng và quy tắc lấy mẫu.

## 1. Nguyên tắc

**Quy tắc r2 cho P0.** Một check fail gồm assertion hoặc pytest.raises không được thỏa (DID NOT RAISE). Chỉ tính strict_hit nếu cùng test pass ở After. Ngoại lệ sai loại là error. Không đổi nhãn pilot. Trường hợp không có file mà cũng không có lỗi ghi trong log được ghi là missing, chưa đủ bằng chứng gán generation_error.


1. Mỗi dòng `review.csv` gắn một căn cứ với một test. Với lỗi cả suite, để trống `test_id` và ghi lý do.
2. Một suite có thể có nhiều nguyên nhân, ghi mỗi nguyên nhân một dòng. Khi đếm số suite, khử trùng theo (`run`, `pair`, `arm`).
3. Không đổi nhãn kỹ thuật trong CSV gốc. Ghi bất đồng vào `resolution`.
4. Một assertion trái với After chưa đủ để kết luận test sai nghiệp vụ. Chỉ gán `expectation` khi so được với một quy tắc đã xác minh (cột `rule_ref`, ví dụ BR-31 trong HMS Business Rules v1.2).
5. Khi thiếu quy tắc hoặc thiếu dữ liệu, ghi `unknown` và điều còn thiếu. Không đoán nguyên nhân.
6. Rà trước khi biết `arm` nếu có thể: che cột `arm` khi đọc test, mở lại sau khi gán nhãn.

## 2. Bảng mã

| Mã | Điều kiện | Bằng chứng cần ghi | Ví dụ từ pilot |
|---|---|---|---|
| `generation_error` | Hết retry hoặc không có phản hồi thành công, nên không có suite | Log stage, mã lỗi, số lần retry | Chưa có ví dụ ở pilot (không dùng fallback, retry tối đa 4) |
| `collection` | Lỗi cú pháp, pytest không thu thập được, file rỗng, hoặc 0 test | Exit code và thông báo pytest | P12 baseline lượt 3 (pilot): mô hình viết số 1,200,000 có dấu phẩy phân cách nghìn nên file không thu thập được (nhãn pilot OTHER) |
| `import` | Không resolve được module hoặc tên (thiếu import hàm trợ giúp, sai `from target import`) | Traceback `NameError` hoặc `ImportError` và nội dung `target.py` | Ca "thiếu import" ở pilot. Tên cặp cụ thể xem log `KET_QUA_V.A_3RUNS` |
| `argument` | Gọi hàm với đối số sai kiểu hoặc sai cấu trúc so với chữ ký và docstring | Test, hợp đồng API (chữ ký, docstring), traceback `TypeError` hoặc `AttributeError` | P06: test truyền `date` trong khi hàm nhận chuỗi ngày. P10: test truyền chuỗi hoặc dict trong khi hàm nhận số nguyên hoặc tuple |
| `expectation` | Test chạy được nhưng giá trị kỳ vọng trái với quy tắc đã xác minh | Đầu vào, đáp án theo quy tắc, vị trí quy tắc (BR-xx) | P11 (pilot, v1 lượt 3): kỳ vọng `"ADULT"` cho khách đúng 6 tuổi, nhưng BR-31 xếp 6 đến 11 tuổi là trẻ em |
| `neutral` | Test hợp lệ, qua cả hai bản. Ghi riêng test có chủ ý bảo vệ hành vi cần giữ nguyên | Hai kết quả theo `nodeid` | Mọi suite NEUTRAL |
| `non_discriminating` | Suite hợp lệ nhưng mọi test cho kết quả như nhau trên Before và After, dù thay đổi quan sát được ở đầu vào đã chọn | Bảng probe của cặp, danh sách đầu vào mà test đã dùng | Dùng cho NEUTRAL khi probe cho thấy hai bản khác nhau ở biên mà test không chạm tới |
| `unknown` | Thiếu dữ liệu để kết luận | Điều còn thiếu | |

`non_discriminating` là mã bổ sung so với bản khung. Nếu không muốn thêm mã, gộp vào `neutral` và ghi chú trong `resolution`.

## 3. Tiêu chí quyết định giữa các mã dễ nhầm

- **`argument` và `expectation`.** Nếu traceback là `TypeError` hoặc `AttributeError` từ lời gọi hàm thì `argument`. Nếu hàm chạy xong và assertion fail thì xét `expectation`. Test truyền sai kiểu nhưng vẫn chạy xong (ví dụ chuỗi được ép kiểu) thì gán cả hai mã và nêu rõ.
- **`import` và `collection`.** Lỗi import xảy ra khi pytest thu thập thì có thể mang cả hai mã. Lỗi cú pháp chỉ mang `collection`.
- **`expectation` và `unknown`.** Chỉ gán `expectation` khi đã đọc được quy tắc và tính lại đáp án bằng tay. Nếu quy tắc mơ hồ (ví dụ làm tròn, thứ tự ưu tiên giảm giá) thì `unknown` và ghi quy tắc nào mơ hồ.
- **Test fail trên After nhưng cũng fail trên Before cùng assertion.** Đây là test sai ở cả hai bản, thường là `expectation` hoặc `argument`. Không tính là test phân biệt.
- **Chiều ngược (Before pass, After fail).** Ghi riêng với `symptom = reverse_direction`, đọc lại cùng quy tắc, vì có thể là test giữ kỳ vọng cũ. Một quan sát đơn lẻ chưa đủ kết luận mô hình giữ giả định cũ (kế hoạch, ví dụ P11 v2 lượt 2).

## 4. Cách ghi một dòng `review.csv`

Cột: `run, pair, arm, test_id, symptom, cause, evidence_path, rule_ref, reviewer, resolution`

- `symptom`: điều quan sát (`AssertionError`, `TypeError`, `NameError`, `collect_error`, `pass_both`, `reverse_direction`).
- `cause`: một mã ở bảng trên.
- `evidence_path`: đường dẫn tương đối tới file test hoặc log trong repo.
- `rule_ref`: mã quy tắc và phiên bản, ví dụ `BR-31 v1.2`. Để `unknown` nếu không có.
- `reviewer`: tên người rà. `resolution`: `agreed`, hoặc mô tả bất đồng và kết quả cuối.

Ví dụ:

```
run,pair,arm,test_id,symptom,cause,evidence_path,rule_ref,reviewer,resolution
3,P11_guest_age,delta_ast,<nodeid của test>,AssertionError,expectation,<đường dẫn file test>,BR-31 v1.2,Vy,agreed
```

(Dòng ví dụ lấy từ ca pilot P11 để minh họa định dạng. Với P0, dùng tên arm A–G, `nodeid` và đường dẫn thật sau khi chạy.)

## 5. Cách xử lý bất đồng

1. Hai người rà độc lập, mỗi người gán `cause` trước khi xem nhãn của người kia.
2. Khác nhau thì đọc lại cùng quy tắc `rule_ref`. Nếu vẫn khác, gán `unknown` cho tới khi có người thứ ba (An) quyết định. Ghi cả ba ý kiến trong `resolution`.
3. Báo tỷ lệ suite có tập mã nguyên nhân trùng hoàn toàn giữa hai người trước khi phân xử và số suite còn `unknown`.
4. Không tuyên bố đã hoàn thành đánh giá oracle độc lập (A07) chỉ từ bước này.

## 6. Quy tắc lấy mẫu (chốt trước khi mở kết quả P0)

- Mặc định rà toàn bộ suite P0 có `outcome` khác DETECT.
- Nếu không đủ nguồn lực, lấy mẫu phân tầng theo (`arm`, `outcome`): chọn min(3, số suite trong ô) từ danh sách slot_id sắp tăng dần, seed 1205. Duyệt từng ô theo thứ tự (arm, outcome) với một bộ sinh số chung. Ghi số suite đã xem trên tổng số của mỗi ô.
- Bổ sung mọi suite P0 không DETECT ở các cặp ưu tiên sau, loại trùng bằng slot_id. Các lý do trong ngoặc là của pilot: P03 (BROKEN có test phân biệt), P06 (định dạng ngày), P10 (sức chứa theo đêm), P11 (tuổi), P15 (Unicode).
- Không lọc theo kết quả pass hoặc fail của cấu hình nào khi chọn mẫu.
