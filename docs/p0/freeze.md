# Biên bản khóa thiết kế P0 • r2 • 27/12/2026

**ĐÃ KHÓA ngày 27/12/2026, trước lần gọi API chính thức đầu tiên.** Bản r2 thay r1. Mọi thay đổi sau dòng này ghi ở mục 9. Mọi hash trong bảng ở mục 5 tính theo LF.

## 1. Kiểm trước khi gọi API

Mốc nền TV3 lúc 15:23 ngày 26/12/2026 là `29bbdf16e78402d58318b9b5cd33f1f65aa1e2cb` trên main của vodat102/SE113-N12-ASTDiff-Research. TV3 báo 19/19 test ở mốc này. r2 thay đầu vào, mã trích xuất, chấm và chạy. Chỉ dùng hash r2 bên dưới. Mã nền không phải commit của bản ghép.

- [x] Commit mã, dữ liệu, prompt và protocol: `1a2a6c4d149257d2078d20b4517df3560ef8f7e8`, nhánh `p0-tv4`.
- [x] `python docs/p0/check_freeze.py` trên commit trên, máy Windows của Đạt, 27/12/2026: 22/22 tệp kỹ thuật và 3/3 tài liệu.
- [x] Model `gemini-3.5-flash-lite`, `thinking_level=minimal`. API trả về `model_version = gemini-3.5-flash-lite` ở cả 4 lượt chạy thử. Cấm đổi model ngầm. [Model](https://ai.google.dev/gemini-api/docs/models/gemini-3.5-flash-lite) · [thinking](https://ai.google.dev/gemini-api/docs/thinking)
- [x] Gói miễn phí, nên chi phí thực trả dự kiến là 0. Giá tham khảo để quy đổi: 0,30 USD / 1 triệu token vào và 2,50 USD / 1 triệu token ra gồm suy luận (Standard trả phí, 27/12/2026, [bảng Google](https://ai.google.dev/gemini-api/docs/pricing)).
- [x] Đạt chạy thay Diễn theo thống nhất trong nhóm, dùng project riêng trên Google AI Studio. Quota Đạt xem lúc 12:13 ngày 27/12/2026: 15 lượt/phút, 500 lượt/ngày, 250K token/phút. Cần 360 lượt cộng retry; đã dùng 4 lượt chạy thử.
- [x] Trên máy chạy, cùng commit, 27/12/2026: `68 passed`; dry-run `generated=315 failed=0`, `stage1_calls=45 stage1_reused=90 stage1_failed=0`. Python 3.14.7, pytest 9.2.0, google-genai 3.6.1, Windows 11 (10.0.26300).
- [x] Chấm trên máy Đạt với mạng đã ngắt (cách 2 của [evaluation_env.md](evaluation_env.md)), trong bản clone riêng, cửa sổ không có API key. Python 3.14.7, pytest 9.2.0. Tập chấm bằng 315 suite giả ngày 27/12/2026: `[0/4] Network: not reachable (offline)`, `slots=315 NEUTRAL=315`, 22 test của TV3 đạt. Log chính thức ghi riêng sau chạy.
- [x] Vy đồng ý prompt r2, rubric và giữ mã BR trong chú thích nguồn (Đạt chuyển lời).
- [x] Bốn người đồng ý với commit `1a2a6c4`. Xác nhận của An, Vy và Diễn do Đạt chuyển lời lúc 13:03 ngày 27/12/2026 (UTC+7); tin nhắn gốc nhóm tự lưu.

| Người | Phạm vi duyệt | Xác nhận và thời điểm |
|---|---|---|
| An Thùy | Protocol, chỉ số, ranh giới pilot và P0 | Đồng ý. Đạt chuyển lời, 27/12/2026 13:03 |
| Vy | Prompt hiển thị, rubric, mẫu rà lỗi | Đồng ý. Đạt chuyển lời, 27/12/2026 13:03 |
| Đạt | Đầu vào, chấm, cô lập, thống kê | Đồng ý, 27/12/2026 13:03 |
| Diễn | Nhánh ghép, model, quota và kiểm thử | Đồng ý, giao Đạt chạy thay. Đạt chuyển lời, 27/12/2026 13:03 |

## 2. Thiết kế

- Đối chiếu chính: D − B. Chỉ số chính: DETECT cấp suite. Báo đủ cả 3 lượt.
- 7 nhánh × 15 cặp × 3 lượt = 315 vị trí, thêm 45 rationale dùng chung cho E/F/G.
- Khối anti-smell có ở A–F, chỉ G bỏ (protocol mục 5).
- Seed lịch: 1203. Bootstrap: 10.000 lần, seed 1203, lấy mẫu theo cặp (mặc định của `aggregate_p0.py`).

## 3. Tham số chạy

| Tham số | Giá trị |
|---|---|
| Nhiệt độ | 0.0 |
| Mức suy luận (thinking level) | `minimal`, gửi tường minh |
| Giới hạn token đầu ra | 2048 cho mỗi stage |
| Timeout mỗi lượt gọi | 60 giây, tắt retry ẩn của SDK |
| Số lần thử | tối đa 4, chờ 5, 15, 30 giây |
| Giãn nhịp gọi | tối thiểu 4,5 giây giữa hai lần bắt đầu gọi (dưới 15 lượt/phút). Không đổi prompt hay cấu hình model |
| Timeout chạy test | 60 giây mỗi phiên bản |
| Môi trường chấm | Không API key, không mạng, theo `docs/p0/evaluation_env.md` |

## 4. Quy tắc lỗi và thiếu dữ liệu

- Thử lại lỗi máy chủ, kết nối, timeout, giới hạn tốc độ ngắn hạn và phản hồi rỗng. Hết quota ngày thì dừng ngay. HTTP 429 khác dừng sau khi hết lượt thử.
- Kết quả cuối, không sinh lại: phản hồi bị cắt, bị chặn, không có khối code, hoặc vẫn rỗng sau 4 lần.
- Dừng cả đợt: hết quota, sai khóa/model/yêu cầu, hoặc 3 vị trí liên tiếp lỗi tạm thời. Chạy tiếp bằng `--resume` với đúng cấu hình cũ.
- Không có suite → OTHER. Ghi `generation_error` khi requests.jsonl có lỗi tương ứng, còn lại ghi `missing`. Cả hai có `any_hit=NA`.
- Suite không đủ hoặc thừa 3 case vẫn giữ, `size_ok = 0`.
- Lấy mẫu rà lỗi: theo mục 6 của `failure_rubric.md` (bản của Vy).

## 5. Hash SHA-256 (LF)

| Prompt | SHA-256 |
|---|---|
| `tv4_pipeline/src/prompts/p0/test_base.txt` | `9f218f1cbc67598ed0b91ad4f1260ff849520b54ad84050cc961bca274a33794` |
| `tv4_pipeline/src/prompts/p0/rationale.txt` | `63c67307a3667ac2803db8c4bb9e51e33a6ef37ee19dfe7c0634ee8eda11a74b` |
| `tv4_pipeline/src/prompts/p0/anti_smell.txt` | `0b2590595edfb7306e5de155cf1a746977dd51270b1f1e6fba5967768e7e1727` |

| Dữ liệu | SHA-256 |
|---|---|
| `experiments/p0/plan.jsonl` | `f471f4f4495efe897e7451930c1f9a602f737af915105e709ce647b8c049bd2d` |
| `experiments/p0/extraction/llm_inputs.jsonl` | `c152e47a7e485bad50138e69fdc6cdc2218895d74c0393d62e70ed6d64a2d24c` |

| Mã sinh test | SHA-256 |
|---|---|
| `tv4_pipeline/run_p0.py` | `93ed839a0351751aae1013f4296e3bc74ace59c666d2b59be34a79f12b12a6d7` |
| `tv4_pipeline/summarize_requests.py` | `6d7a7a79372457e02c4fbd098fec85495878a3eb8d7e43916a37e5fdaf749bec` |
| `tv4_pipeline/src/llm_client.py` | `9549288412e111adb97a33a108599ece228e9b7aa4ef6d2800b9355227f6430a` |
| `tv4_pipeline/src/p0_arms.py` | `976074cbf8aef1e0bf5dd290381c69548fa412385a16aeb62d1c66299a26c358` |
| `tv4_pipeline/src/pipeline_2stage.py` | `f8a5a7fce596138fce3d0451b74ad73a640755583e38abc52fc468c140fb0d64` |

| Mã trích xuất và chấm | SHA-256 |
|---|---|
| `tv3_astdiff/src/run_extraction.py` | `0ec83e4f5021f5592e8c21adbb3029f9d30a6f6060df7748285622d1a7ee77cd` |
| `tv3_astdiff/src/delta_ast.py` | `639b27f1dddbcff29f3adea2489c43d6ea6f0adffe84ab74660c7685905e0aac` |
| `tv3_astdiff/src/p0_eval.py` | `3a34e55cadf24560663f2263aa18c29827127cd6dbcb2e0c2ba4472989c8043f` |
| `tv3_astdiff/src/drift_eval.py` | `beace42d4710ab51712547a8f5ccd22c5d133594f5c9f7fdf83e5d45780b72a6` |
| `tv3_astdiff/src/smell_detector.py` | `8bb2b4f8dc17e88f4947756f5c40da8eb5d93085d679f9574beaa92328cd21ba` |
| `tv3_astdiff/src/aggregate_p0.py` | `e43d4c971784fe8b255da2df97a32f5ba0816135dece78cc04b399ffd2aad7a2` |
| `tv3_astdiff/src/aggregate_runs.py` | `4b787c9a0ca9ad753651bcb9d9b0467a043234eff5fe1df5d15d7f8c52f24e0c` |
| `reproduce_p0.sh` | `783a64b9de2dc14911f8832e5a857a4299a818ed79113d2a8bb3808a60dbbed8` |
| `docs/p0/Dockerfile.eval` | `53c2d297754ec9e1d6adac07d18f7ed938063ef6fc6ce2f2b169ea8f76137946` |

| Test | SHA-256 |
|---|---|
| `tv4_pipeline/tests/test_p0_arms.py` | `89472831e6669edb6bc890cb272c2d24370e36d6a56d7fb31ff5461945f1707c` |
| `tv4_pipeline/tests/test_p0_end_to_end.py` | `8c9b05e306e80f1281ce371e81dac2c2d6fbe61fe7b12f5c23466964ba424e96` |
| `tv3_astdiff/tests/test_p0_eval.py` | `faf505dc84ae385ff54db453dac5a16e3c40881f6e6ab0cbd8382ccd12bb43d9` |


### Tài liệu điều phối của TV2

Ngoài 22 tệp kỹ thuật, đối chiếu ba tài liệu sau theo LF.

- `docs/p0/protocol.md` → `deec6ca2f91b0d66af8399e6f37331bb1cba4b0868aab4b9c0cb67f072752ab5`
- `docs/p0/handshake.md` → `db2c26c0fd77431af87e4e77124779f7754838f7a7033b841762987da25d9bd9`
- `docs/p0/failure_rubric.md` → `2eaa715421c3b6c80c3e12811a37a8d0fae3002b5cbb8efc344458f1cf0cebfe`

## 6. Thay đổi so với gói r1, trước khi khóa

| Thay đổi | Lý do | Quyết định |
|---|---|---|
| Bỏ dòng `### ΔAST <mã cặp>` khỏi `delta_ast` của P0 | Mã cặp mô tả nội dung thay đổi, chỉ lộ ở D, E và Stage 1 | Đạt và An đồng ý, 26/12/2026 |
| Bỏ câu "If a change is described…" khỏi `test_base.txt` | Dễ kích hoạt ở C–G hơn B, không có trong khung prompt của protocol | Đạt và An đồng ý, 26/12/2026 |
| P0 tính `pytest.raises` không được thỏa trên Before ("DID NOT RAISE") là một check fail, nên có thể là hit. Protocol gốc chỉ nêu assertion | Before chạy xong nhưng không ném ngoại lệ như test mong đợi, nên test phân biệt được hai bản. Ngoại lệ khác trên Before vẫn là lỗi runtime | Đã đưa vào protocol §6. Nhóm đồng ý, 27/12/2026, trước kết quả |
| Khóa thinking level `minimal`, vá quy tắc chạy của `run_p0.py` | Tránh ghi đè, trộn cấu hình, sinh lại mẫu | Nhóm đồng ý, 27/12/2026 |
| Thêm giãn nhịp gọi API trong `run_p0.py` | Gói miễn phí giới hạn 15 lượt/phút, gọi liên tục dễ gặp lỗi 429 và dừng giữa chừng | Nhóm đồng ý, 27/12/2026 |

Nhãn pilot giữ nguyên theo cách chấm cũ.

## 7. Kiểm thử ngoại tuyến do nhóm r2 báo cáo

Đây là kết quả trong biên bản bàn giao. Phải kiểm lại trên commit ghép.

- `pytest`: 68/68 passed (22 của TV3, 46 của TV4), chạy trên Python 3.14.6, pytest 9.2.0, google-genai 3.6.1, Linux.
- Chưa gọi API thật lần nào.
- `reproduce_p0.sh` chạy trọn 315 suite giả trong môi trường không có mạng trên Linux, 0 lỗi. Image Docker chưa được build thử.
- `--dry-run`:

```
out_root       : experiments/p0/_dry_run
  plan slots     : 315
  selected slots : 315
  generated=315 skipped_resume=0 failed=0 skipped_response_failure=0
  stage1_calls=45 stage1_reused=90 stage1_failed=0
  Stage 1 prompt chars: n=45 min=1038 mean=1449.1 max=2016
  Stage 2 prompt chars by arm:
    Arm A: n=45 min= 729 mean= 951.4 max=1175
    Arm B: n=45 min= 844 mean=1270.9 max=1720
    Arm C: n=45 min=1081 mean=1619.3 max=2171
    Arm D: n=45 min=1295 mean=1705.5 max=2272
    Arm E: n=45 min=1660 mean=2073.8 max=2640
    Arm F: n=45 min=1009 mean=1098.8 max=1182
    Arm G: n=45 min= 749 mean= 838.8 max= 922
```

### Chạy thử API ngày 27/12/2026 (không tính vào P0)

3 vị trí đầu của lịch (r1-P14-E, B, D) và 1 rationale, ghi ở thư mục riêng ngoài Git, chạy trên commit `ebe51ea`. Commit `1a2a6c4` chỉ thêm giãn nhịp gọi, không đổi prompt hay cấu hình model. Prompt không bị sửa sau khi xem kết quả. Các vị trí này được sinh lại trong đợt chính thức.

| Lượt gọi | finish_reason | Token vào | Token ra | Thời gian (ms) |
|---|---|---:|---:|---:|
| Stage 1, r1-P14 | STOP | 615 | 541 | 3128 |
| r1-P14-E | STOP | 1212 | 294 | 2413 |
| r1-P14-B | STOP | 474 | 289 | 1662 |
| r1-P14-D | STOP | 665 | 296 | 1452 |

Không có retry. API không trả số token suy luận. Môi trường: Python 3.14.7, pytest 9.2.0, google-genai 3.6.1, Windows 11 (10.0.26300).

## 8. Bằng chứng bổ sung sau chạy

Ghi ngày giờ, model và phiên bản trả về, các lượt gọi/thử lại, token, chi phí, sai kích thước, lỗi và vị trí thiếu. Lưu log `[0/4] Network` kèm cách cô lập thực tế. Ghi hash kết quả và đường dẫn đến bảng do Đạt chấm. Không ghi đè hồ sơ đã ký.

### Đợt chạy chính thức ngày 27/12/2026

- Commit khóa `918dc8d` lên GitHub lúc 13:08:50, lượt gọi đầu tiên lúc 13:10:37, lượt cuối bắt đầu lúc 13:50:56 (UTC+7).
- 315/315 vị trí và 45/45 rationale, mỗi vị trí có đúng một phản hồi thành công. Mọi phản hồi thành công có `finish_reason = STOP`, `model_version = gemini-3.5-flash-lite`. Đầu ra dài nhất 1.468 token.
- 376 lượt gọi: 360 thành công, 16 lỗi (12 mất mạng, 4 lỗi 503), 13 lần thử lại. 220.215 token vào, 121.997 token ra. API không trả số token suy luận. Quy đổi 0,37 USD theo giá ở mục 1.
- Cả 315 suite có đúng 3 case.
- Kiểm độc lập: prompt dựng lại từ đầu vào đã khóa khớp `prompt_hash`, phản hồi khớp `response_hash`, tệp test khớp khối code trong phản hồi ở cả 315 vị trí. E/F/G dùng chung đúng rationale.
- Chấm trên máy Đạt, `[0/4] Network: not reachable (offline)`. Chấm lại trên Linux, Python 3.14.6, không mạng: sáu tệp trong `experiments/p0/evaluation/` giống hệt khi bỏ qua khác biệt CRLF/LF.

## 9. Sai lệch sau khi khóa

| Thời điểm | Phạm vi | Lý do | Quyết định |
|---|---|---|---|
| 27/12/2026, khoảng 13:30 | 184 vị trí còn lại | Mất mạng sau 131 vị trí, chương trình tự dừng. 2 vị trí và 1 rationale bị lỗi kết nối, chưa có phản hồi | Chạy tiếp bằng `--resume` cùng cấu hình. Không vị trí nào đã có phản hồi bị sinh lại |
| 27/12/2026, sau khi chấm xong | `tv4_pipeline/src/llm_client.py` | Commit `1a2a6c4` thiếu import `Callable`, nên mã sinh test không nạp được trên Python dưới 3.14. Đợt chạy dùng 3.14.7 nên không bị ảnh hưởng | Thêm import, không đổi hành vi. Hash lúc chạy: `f549fd2256395048953882c29616d3911b15cc1773b1ff746b1267423324b212` |
