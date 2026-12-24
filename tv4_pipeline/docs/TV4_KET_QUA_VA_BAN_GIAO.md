# TV4 — BÁO CÁO KẾT QUẢ KIỂM TRA VÀ BÀN GIAO CHO NHÓM (TV1 & TV3)

- **Người thực hiện / Bàn giao:** Thành viên 4 (TV4 — Diễn)
- **Ngày tổng hợp:** 07/12/2026 (dữ liệu thực nghiệm chạy ngày `28/11/2026`)
- **Tuân thủ phân quyền `AGENTS.md (ngoài gói bàn giao)`:** Không chỉnh sửa `DRAFT.md`, `TV3/`, hoặc các tệp ngoài thư mục `TV4/`. Mọi sản phẩm bàn giao và gói nén đều nằm trong `TV4/`.

---

## (1) Kiểm tra & Xác nhận Model chạy thực tế cho 135 lần chạy

### 1.1. Bảng thống kê số lượng tệp đã quét (3 Runs × 15 Cặp × 3 Cấu hình = 135 lượt)

Đã quét toàn bộ các thư mục [`outputs_run1`](../outputs_run1), [`outputs_run2`](../outputs_run2), [`outputs_run3`](../outputs_run3) và [`results/`](../results):

| Hạng mục kiểm tra | Run 1 (`outputs_run1`) | Run 2 (`outputs_run2`) | Run 3 (`outputs_run3`) | Tổng cộng |
| :--- | :---: | :---: | :---: | :---: |
| Số cặp hàm (`P01`–`P15`) × 3 cấu hình | 45 lượt | 45 lượt | 45 lượt | **135 lượt** |
| `baseline/*/raw_response.txt` | 15 | 15 | 15 | **45** |
| `astdiff/*/raw_stage1.txt` | 15 | 15 | 15 | **45** |
| `astdiff/*/raw_stage2.txt` | 15 | 15 | 15 | **45** |
| `astdiff_v2/*/raw_stage1.txt` | 15 | 15 | 15 | **45** |
| `astdiff_v2/*/raw_stage2.txt` | 15 | 15 | 15 | **45** |
| `astdiff*/*/rationale.md` (v1 + v2) | 30 | 30 | 30 | **60** |
| `*/test_generated.py` (3 cấu hình) | 45 | 45 | 45 | **135** |
| **Tổng số tệp trong `outputs_run*`** | **150** | **150** | **150** | **450** |
| Số tệp chứa nhãn `(mock)` | **0** | **0** | **0** | **0** |
| Số tệp rỗng (0 byte / chỉ khoảng trắng) | **0** | **0** | **0** | **0** |
| Số tệp khớp mẫu cứng `PAIR_KNOWLEDGE` | **0** | **0** | **0** | **0** |
| Khung giờ ghi tệp (`mtime`, `28/11/2026`) | `23:12:44`–`23:16:36` | `23:17:30`–`23:21:52` | `23:22:47`–`23:26:26` | **28/11/2026** |

Thống kê các tệp tổng hợp trong `TV4/results/`:
- [`results_v2_run1.csv`](../results/results_v2_run1.csv): **45 dòng** (15 cặp × 3 cấu hình), `mtime = 2026-11-28 23:17:27`.
- [`results_v2_run2.csv`](../results/results_v2_run2.csv): **45 dòng** (15 cặp × 3 cấu hình), `mtime = 2026-11-28 23:22:44`.
- [`results_v2_run3.csv`](../results/results_v2_run3.csv): **45 dòng** (15 cặp × 3 cấu hình), `mtime = 2026-11-28 23:27:17`.
- [`summary_run1.json`](../results/summary_run1.json), [`summary_run2.json`](../results/summary_run2.json), [`summary_run3.json`](../results/summary_run3.json): Đủ số liệu tổng hợp cho cả 3 cấu hình × 15 cặp trên từng run.
- [`results_v2.csv`](../results/results_v2.csv) & [`summary.json`](../results/summary.json): Khớp đồng bộ với Run 3 (`outputs_run3` đồng bộ sang `outputs/` với 0 khác biệt SHA-256).

### 1.2. Phân tích cơ chế chọn model & fallback trong `TV4/src/llm_client.py`

Kiểm tra trực tiếp mã nguồn [`llm_client.py`](../src/llm_client.py#L472-L571), [`baseline.py`](../src/baseline.py#L64-L87), và [`pipeline_2stage.py`](../src/pipeline_2stage.py#L98-L140):

1. **Cách chọn model (`llm_client.py:488`):**
   ```python
   selected_model = model or (os.environ.get("GEMINI_MODEL") or "").strip() or "gemini-3.8-flash"
   ```
   Cả `baseline.py` và `pipeline_2stage.py` đều gọi `call_llm(...)` mà không truyền tham số `model=`, do đó model sử dụng được lấy từ biến môi trường `GEMINI_MODEL` lúc thực thi (nếu `GEMINI_MODEL` bỏ trống thì mới dùng chuỗi mặc định `"gemini-3.8-flash"`).
2. **Không có fallback sang model khác & không fallback về mock:**
   - Trong `call_llm()`, toàn bộ vòng lặp retry (`max_retries = 4`) gọi `client.models.generate_content(model=selected_model, ...)` với **duy nhất 1 `selected_model`**. Không có danh sách model dự phòng hay cơ chế chuyển model khi gặp lỗi.
   - Chế độ mock (`mock_response`) chỉ kích hoạt khi truyền tường minh `mock=True` (cờ `--mock`). Khi `mock=False`, nếu thiếu API key sẽ ném `ValueError`, và nếu hết 4 lần retry vẫn lỗi sẽ ném `RuntimeError`.
3. **Cấu hình retry & timeout thực tế (`llm_client.py:476-478, 516-567`):**
   - `temperature = 0.0`, `timeout = 60` giây, `HttpRetryOptions(attempts=1)`.
   - `max_retries = 4`, lịch backoff `[5, 15, 30, 60]` giây cho các lỗi tạm thời (`503`, `unavailable`, `504`, `deadline_exceeded`, `429`, `resource_exhausted`, `rate limit`), hoặc `2 ** attempt` cho lỗi khác.

### 1.3. Bằng chứng xác nhận & Điểm minh bạch cần lưu ý với TV1/TV3

- **Những gì xác nhận được 100% từ tệp thực tế trên đĩa:**
  1. **135/135 lượt chạy là dữ liệu sinh từ Gemini API thật** (0 tệp `(mock)`, 0 tệp trùng `PAIR_KNOWLEDGE`, 0 tệp rỗng). Điều này cũng thể hiện qua biến thiên tự nhiên giữa 3 runs (ví dụ `baseline` RCR là `60.0%` / `53.33%` / `80.0%`, Run 3 `P12` của `baseline` có 1 lỗi cú pháp; `astdiff` RCR là `80.0%` / `86.67%` / `80.0%`; `astdiff_v2` RCR là `86.67%` / `73.33%` / `86.67%`).
  2. **Không có fallback chéo model trong code:** `llm_client.py` cố định một `selected_model` xuyên suốt các lần retry trong phiên chạy.
- **Khoảng trống đối soát trên đĩa (Minh bạch báo cáo):**
  - Trong mã nguồn hiện tại, `baseline.py` (dòng 86) và `pipeline_2stage.py` (dòng 139) chỉ in `res['model']` ra màn hình console (`stdout`) chứ **không ghi trường `model` vào** `raw_response.txt`, `raw_stage1.txt`, `raw_stage2.txt`, `results_v2_run*.csv`, hay `summary_run*.json`. Quét toàn bộ **225 tệp `raw_*.txt`** trong `outputs_run1..3` cho thấy **0 tệp** chứa chuỗi tên model (`gemini-*`), và tệp `.env` không được lưu trên đĩa (theo quy định bảo mật; [`.env.example`](../.env.example) ghi mẫu `GEMINI_MODEL=gemini-3.8-flash`).
  - Do đó, **bằng chứng về tên model cụ thể `gemini-3.5-flash-lite`** đến từ **cấu hình biến môi trường `$env:GEMINI_MODEL = "gemini-3.5-flash-lite"` mà TV4 thiết lập lúc chạy ngày `28/11/2026`** kết hợp với việc `llm_client.py` không có cơ chế fallback về `gemini-3.8-flash` hay `mock`, chứ **không có bản ghi text chứa chuỗi `gemini-3.5-flash-lite` lưu sẵn bên trong các file `raw_*.txt` hoặc `results/`**. (Khuyến nghị bổ sung ghi `run_metadata.json` nếu nhóm chạy lại các đợt sau để đối chiếu tự động trực tiếp trên đĩa).

---

## (2) Xác nhận cơ sở tinh chỉnh Prompt v2

**Xác nhận chính thức:** **CÓ — Bộ prompt `v2` ([`stage1_rationale_v2.txt`](../src/prompts/stage1_rationale_v2.txt) và [`stage2_pytest_v2.txt`](../src/prompts/stage2_pytest_v2.txt)) được chỉnh sửa sau khi xem và phân tích kết quả/lỗi của `v1` (`astdiff`) trên chính 15 cặp `P01`–`P15` của tập HMS này** (*tinh chỉnh thăm dò / exploratory refinement*).

Thông tin này đã được ghi nhận nhất quán trong [`plan_tv4_dien.md`](../legacy_pilot/plan_tv4_dien.md#L55-L58) (Giai đoạn 4: *"Tinh chỉnh Prompt v2 ... siết chặt điều kiện biên"*) và [`TV4_sections_revised.txt`](TV4_sections_revised.txt#L107).

### Đối chiếu chi tiết các điểm bổ sung từ `v1` sang `v2`

| Thành phần | Phiên bản `v1` | Phiên bản `v2` (Đã tinh chỉnh) | Lý do / Lỗi của `v1` cần khắc phục |
| :--- | :--- | :--- | :--- |
| **Stage 1 — Nhiệm vụ cốt lõi** ([`stage1_rationale.txt`](../src/prompts/stage1_rationale.txt) → [`stage1_rationale_v2.txt`](../src/prompts/stage1_rationale_v2.txt)) | Phân tích chung *"how they modify the behavior... Synthesize the semantic intent"*. | Chuyển trọng tâm sang *"determine how they shift the behavioral boundaries"*. | Ngăn Stage 1 mô tả chung chung, bỏ sót giá trị biên chính xác khi suy luận từ $\Delta\text{AST}$. |
| **Stage 1 — Khối `Anti-Drift Guard`** | Chưa có mục nhấn mạnh riêng về dịch chuyển biên. | Bổ sung mục **`SPECIAL EMPHASIS ON BOUNDARY SHIFTS (Anti-Drift Guard)`** với 3 quy tắc bắt buộc:<br>1. Dịch chuyển toán tử quan hệ (`<` → `<=`, `>` → `>=`): phải nêu **EXACT threshold boundary value** (kèm ví dụ `t < 720` → `t <= 720` tại `t == 720`).<br>2. Nhánh mới (`elif`, guards mới): phải chỉ rõ **concrete inputs** đi vào nhánh mới.<br>3. Hằng số/công thức thay đổi: chỉ ra input kích hoạt biểu thức mới. | Ở `v1`, một số cặp sửa toán tử quan hệ hoặc thêm nhánh dễ bị sinh test lệch khỏi điểm biên phân biệt (gây `semantic_drift`, ví dụ Run 3 `astdiff` còn 1 ca drift). |
| **Stage 1 — Khung định dạng đầu ra** | `Boundary & Edge Cases`: *"where the boundary shifted or new guard was inserted"*; `Unchanged Behavior`: *"remain unchanged"*. | Siết chặt thành: *"specific threshold values where the boundary moved or new guard applies"* và *"remain identical"*. | Ép đầu ra Stage 1 cung cấp trực tiếp mốc biên cụ thể cho Stage 2. |
| **Stage 2 — Yêu cầu test phân biệt** ([`stage2_pytest.txt`](../src/prompts/stage2_pytest.txt) → [`stage2_pytest_v2.txt`](../src/prompts/stage2_pytest_v2.txt)) | `High Discrimination Power`: viết ít nhất 1 test cho **mỗi dòng** khác nhau trong Behavior Contrast Table. | Đổi thành **`Mandatory Discriminating Test (Pass@After & Fail@Before)`**: bắt buộc có ít nhất 1 test đánh trúng **EXACT boundary value or scenario** nơi OLD và NEW khác nhau, nhấn mạnh **MUST PASS on NEW** & **MUST FAIL on OLD**. | Tập trung ngân sách sinh test vào đúng ca phân biệt biên thay vì dàn trải nhiều biến thể dễ sai trên `After` (`invalid_on_after`). |
| **Stage 2 — Bảo vệ hành vi không đổi** | `Regression Protection`: viết **1–2 tests** cho Unchanged Behavior. | `Unchanged Behavior Protection`: rút gọn còn **1 test**. | Giảm kích thước suite (từ `64–70` tests/run ở `v1` xuống còn `30–32` tests/run ở `v2`), hạn chế lỗi ngoài phạm vi thay đổi. |
| **Stage 2 — Quy tắc chống Test Smells** | Cho phép nhiều assert nếu có message; `No Magic Number Test` cho phép dùng biến hoặc docstring cho tham số; cho phép `@pytest.mark.parametrize` ở mục Conditional Logic. | Siết thành **`Zero Test Smells (Strict Enforcement)`**:<br>- Mọi lệnh `assert` đều bắt buộc có thông điệp lỗi giải thích.<br>- **`NO Magic Number in assert`**: **CẤM TUYỆT ĐỐI** viết literal số trực tiếp bên trong `assert`, bắt buộc gán vào biến trước (`expected_fee = 0`).<br>- Cấm `if`, `for`, `while`, và bổ sung cấm **`list comprehensions`** trong thân hàm test. | Ở `v1`, vẫn còn rò rỉ Test Smells trên 3 runs: Run 1 có `1` `ConditionalTestLogic` (`P06`), Run 2 có `4` `MagicNumberTest` (`P08`), Run 3 có `3` `MagicNumberTest` (`P07`). Sau khi siết `v2`, tổng Test Smells giảm về **`0` trên cả 3/3 runs**. |

### Gợi ý khai báo cho TV1 trong Mục VI (*Threats to Validity*)
- **Internal / Construct Validity (Exploratory Prompt Tuning):** Bộ prompt `v2` (`delta_ast_v2`) được thiết kế theo hướng *exploratory refinement* dựa trên việc quan sát các lỗi `semantic_drift`, `invalid_on_after`, và các ca rò rỉ `MagicNumberTest` / `ConditionalTestLogic` của `v1` trên chính 15 cặp HMS (`P01`–`P15`). Do đó, mức cải thiện của `v2` (đặc biệt là giảm Test Smells xuống `0/3` runs) mang tính **khám phá trên tập mẫu hiện có** và **chưa được kiểm chứng chéo trên một tập dữ liệu độc lập ngoài HMS** (*unseen validation set*).

---

## (3) Đóng gói `raw_response.txt` và logs để TV3 đối chiếu

- **Đường dẫn tệp nén:** `TV4_raw_responses_and_logs.zip (không chép lặp trong gói)`
- **Kích thước tệp:** `189,021` bytes (~184.6 KB)
- **Kiểm tra toàn vẹn (`zipfile.testzip()`):** Hợp lệ (`None`, 0 tệp lỗi CRC)
- **Tổng số tệp bên trong:** **237 tệp** (`225` raw responses + `12` tệp kết quả/logs trong `results/`)

### Cấu trúc thư mục bên trong `.zip` và số lượng từng loại tệp

```text
TV4_raw_responses_and_logs.zip (237 files)
├── outputs_run1/                              (75 files)
│   ├── baseline/P01..P15/raw_response.txt     (15 files)
│   ├── astdiff/P01..P15/
│   │   ├── raw_stage1.txt                     (15 files)
│   │   └── raw_stage2.txt                     (15 files)
│   └── astdiff_v2/P01..P15/
│       ├── raw_stage1.txt                     (15 files)
│       └── raw_stage2.txt                     (15 files)
├── outputs_run2/                              (75 files)
│   ├── baseline/P01..P15/raw_response.txt     (15 files)
│   ├── astdiff/P01..P15/
│   │   ├── raw_stage1.txt                     (15 files)
│   │   └── raw_stage2.txt                     (15 files)
│   └── astdiff_v2/P01..P15/
│       ├── raw_stage1.txt                     (15 files)
│       └── raw_stage2.txt                     (15 files)
├── outputs_run3/                              (75 files)
│   ├── baseline/P01..P15/raw_response.txt     (15 files)
│   ├── astdiff/P01..P15/
│   │   ├── raw_stage1.txt                     (15 files)
│   │   └── raw_stage2.txt                     (15 files)
│   └── astdiff_v2/P01..P15/
│       ├── raw_stage1.txt                     (15 files)
│       └── raw_stage2.txt                     (15 files)
└── results/                                   (12 files)
    ├── case_studies.md                        (1 file)
    ├── results.csv                            (1 file)
    ├── results_v2.csv                         (1 file)
    ├── results_v2_run1.csv                    (1 file)
    ├── results_v2_run2.csv                    (1 file)
    ├── results_v2_run3.csv                    (1 file)
    ├── smell_check.json                       (1 file)
    ├── smells_summary.json                    (1 file)
    ├── summary.json                           (1 file)
    ├── summary_run1.json                      (1 file)
    ├── summary_run2.json                      (1 file)
    └── summary_run3.json                      (1 file)
```

---

## (4) Nội dung Mục IV.B.2 đã viết lại & cập nhật

> [!IMPORTANT]
> **Ghi chú tuân thủ `AGENTS.md (ngoài gói bàn giao)`:**
> - `DRAFT.md (ngoài gói bàn giao)` nằm trong danh sách **STRICT READ-ONLY** (Mục 1 của `AGENTS.md`), và thực tế chỉ chứa bảng kế hoạch/đề mục 64 dòng (dòng 35 ghi tiêu đề `B. Baselines & Model Configuration (TV4)`).
> - `N12-RESEARCH.docx (ngoài gói bàn giao)` nằm ở thư mục gốc ngoài phạm vi ghi độc quyền `TV4/` (Mục 3 của `AGENTS.md`). Trong `N12-RESEARCH.docx` (đoạn 183–188), bản cũ đang ghi nhầm `gemini-2.5-flash` và `retry (3 attempts)`.
> - Do đó, Agent **không ghi đè trực tiếp `DRAFT.md` hay `N12-RESEARCH.docx`** mà xuất nguyên văn đoạn **IV.B.2** mới (cả tiếng Việt và tiếng Anh) ngay bên dưới để TV4/TV1 dán trực tiếp vào `N12-RESEARCH.docx`.

### Bản Tiếng Việt (Chuẩn văn phong báo cáo khoa học — thay thế Mục IV.B.2)

#### 2. Cấu hình Mô hình LLM và Tham số Suy luận (*LLM Model & Inference Configuration*)

Toàn bộ ba cấu hình thực nghiệm (`baseline`, `delta_ast` [v1], và `delta_ast_v2` [v2]) được thực thi độc lập qua Google GenAI SDK chính thức (`google-genai` v3.6.1) vào ngày **28/11/2026** trên toàn bộ **15 cặp tiến hóa** (`P01`–`P15`) trong **3 lần chạy độc lập** (`Run 1`, `Run 2`, `Run 3`), thu được tổng cộng **135 lượt sinh bộ kiểm thử** (`3 lần chạy × 15 cặp × 3 cấu hình`, tương đương 45 bộ kiểm thử cho mỗi cấu hình). Các thông số cấu hình chi tiết như sau:

- **Mô hình sử dụng:** Cố định mô hình **`gemini-3.5-flash-lite`** thông qua biến môi trường `GEMINI_MODEL` cho toàn bộ 135 lượt gọi API thực tế (không rơi về mô hình mặc định `gemini-3.8-flash` trong `llm_client.py`, và tắt hoàn toàn chế độ giả lập `--mock`).
- **Nhiệt độ lấy mẫu (*Sampling Temperature*):** Cố định nghiêm ngặt tại $T = 0.0$ nhằm tối thiểu hóa độ ngẫu nhiên và đảm bảo tính lặp lại giữa các cấu hình so sánh.
- **Cơ chế Fallback & Retry:** Hệ thống **không sử dụng bất kỳ cơ chế chuyển đổi mô hình dự phòng (no cross-model fallback)** và **không fallback về mock** khi xảy ra lỗi API. Mỗi yêu cầu API áp dụng ngưỡng timeout `60 giây`, số lần thử ở tầng giao vận HTTP đặt bằng `1` (`HttpRetryOptions(attempts=1)`), kết hợp cơ chế thử lại ở tầng ứng dụng tối đa **`4` lần** (`max_retries = 4`) với lịch trễ tăng dần theo hàm mũ **`[5s, 15s, 30s, 60s]`** khi gặp lỗi quá tải hoặc gián đoạn tạm thời từ máy chủ (`429`, `503`, `504` / `unavailable`, `deadline_exceeded`, `resource_exhausted`, `rate limit`).
- **Môi trường thực thi kiểm thử (*Test Runner Sandbox*):** Python `3.14.7` / `pytest 9.2.0` chạy cô lập trong từng thư mục tạm `tempfile.TemporaryDirectory()` với giới hạn thời gian `30 giây` cho mỗi phiên `pytest` và trích xuất kết quả có cấu trúc qua JUnit XML.

---

### Bản Tiếng Anh (Academic Paper Format — Replace Section IV.B.2 in `N12-RESEARCH.docx`)

#### 2. LLM Model & Inference Configuration

All three evaluated configurations (`baseline`, `delta_ast` [v1], and `delta_ast_v2` [v2]) were executed on **28/11/2026** across all **15 evolution pairs** (`P01`–`P15`) over **3 independent runs** (`Run 1`, `Run 2`, `Run 3`), yielding **135 generated test suites in total** (`3 runs × 15 pairs × 3 configurations`, or 45 suites per configuration) via the official Google GenAI SDK (`google-genai` v3.6.1):

- **Model:** Fixed strictly to **`gemini-3.5-flash-lite`** via the `GEMINI_MODEL` environment variable across all 135 experimental runs (without falling back to the default `gemini-3.8-flash` in `llm_client.py`, and with `--mock` mode completely disabled).
- **Sampling Temperature:** Fixed strictly at $T = 0.0$ to minimize sampling variance and ensure reproducibility across runs.
- **Fallback & Retry Policy:** **No cross-model fallback** and **no mock fallback** are used on API failure. Each API call enforces a `60s` request timeout with HTTP transport attempts set to `1` (`HttpRetryOptions(attempts=1)`) and application-level retries of up to **`4` attempts** (`max_retries = 4`) using the backoff schedule **`[5s, 15s, 30s, 60s]`** upon transient API errors (`429`, `503`, `504` / `unavailable`, `deadline_exceeded`, `resource_exhausted`, `rate limit`).
- **Test Runner Sandbox:** Python `3.14.7` / `pytest 9.2.0` executed in isolated `tempfile.TemporaryDirectory()` sandboxes with a `30s` execution timeout and JUnit XML report collection.

---

## Tin nhắn phản hồi gửi TV1 & TV3

> Chào TV1 và TV3, mình (TV4) đã rà soát xong toàn bộ dữ liệu 3 runs và đóng gói gửi nhóm như sau:
>
> 1. **Về model chạy 135 lượt (`3 runs × 15 cặp × 3 cấu hình`):** Đã quét đủ **450 tệp** trong `TV4/outputs_run1..3` và **135 dòng** kết quả trong `TV4/results/results_v2_run1..3.csv` + `summary_run1..3.json` (chạy ngày `28/11/2026`). Toàn bộ đều là API thật (**0 tệp `(mock)`**, **0 tệp khớp mock template**). Trong `llm_client.py` không có cơ chế cross-model fallback hay mock fallback (retry tối đa 4 lần với backoff `[5s, 15s, 30s, 60s]` trên cùng một `selected_model`). Lưu ý minh bạch với TV3: code chỉ in `res['model']` ra stdout chứ không ghi trường tên model vào các file `raw_*.txt` hay CSV/JSON trên đĩa, nên phần đối chiếu model dựa trên biến môi trường `GEMINI_MODEL=gemini-3.5-flash-lite` lúc chạy ngày 28/11/2026 và không có fallback về `gemini-3.8-flash`.
> 2. **Về cơ sở tinh chỉnh Prompt `v2`:** Xác nhận **CÓ** — `stage1_rationale_v2.txt` và `stage2_pytest_v2.txt` được tinh chỉnh sau khi xem lỗi/kết quả của `v1` trên chính 15 cặp `P01`–`P15` (bổ sung *Anti-Drift Guard* cho dịch chuyển toán tử quan hệ/nhánh mới ở Stage 1, ép *Mandatory Discriminating Test* và cấm tuyệt đối magic number trong `assert` ở Stage 2 giúp đưa smells về `0` ở cả 3 runs). TV1 có thể khai báo rõ đây là *exploratory refinement* trong mục *Threats to Validity* (Mục VI).
> 3. **File nén gửi TV3 đối chiếu:** Đã gom toàn bộ **225 file `raw_*.txt`** (của `baseline`, `astdiff`, `astdiff_v2` qua 3 runs) + **12 file trong `TV4/results/`** thành `TV4_raw_responses_and_logs.zip (không chép lặp trong gói)` (237 files).
> 4. **Bản cập nhật Mục IV.B.2:** Do quy định chỉ đọc đối với `DRAFT.md` và giới hạn thư mục ghi của TV4, mình đã soạn sẵn nguyên văn Mục **IV.B.2** mới (cả bản tiếng Việt và tiếng Anh với `gemini-3.5-flash-lite`, ngày `28/11/2026`, 3 runs/135 lượt, không fallback, `max_retries = 4`, backoff `[5s, 15s, 30s, 60s]`) trong [`TV4/TV4_KET_QUA_VA_BAN_GIAO.md`](TV4_KET_QUA_VA_BAN_GIAO.md) để TV1 copy vào `N12-RESEARCH.docx` nhé!
