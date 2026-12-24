# TV3 + TV4 End-to-End Pipeline (`pipeline_hoan_chinh`)

Gói đóng gói độc lập toàn bộ mã nguồn, dữ liệu `TV3` (chỉ-đọc), 5 tệp prompt, raw log + kết quả **3 lần chạy thật ngày 28/11/2026**, và tài liệu bàn giao phục vụ tái lập thí nghiệm cho đề tài *AST-Diff Augmented Code Comprehension: Mitigating Semantic Drift in AI-Assisted Regression Test Generation* (SE113 N12).

---

## 1. Cấu trúc thư mục

```text
pipeline_hoan_chinh/
├── README.md                    # Tài liệu hướng dẫn này
├── requirements.txt             # Thư viện Python (google-genai, pytest, pytest-timeout, pandas, matplotlib)
├── .env.example                 # Mẫu biến môi trường (KHÔNG chứa API key thật)
├── .gitignore                   # Chặn .env, __pycache__, venv, *.pyc, _tmp_*, _repro_*
├── run_pipeline.py              # Orchestrator Python đa nền tảng (TV3 inputs -> TV4 -> TV3 eval)
├── run_all.ps1                  # Script 1-lệnh trên PowerShell (ghi ra thư mục đầu ra riêng)
├── src/                         # Mã nguồn TV4 (đã chỉnh _resolve_tv3_root() -> tv3_readonly/tv3_astdiff)
│   ├── llm_client.py            # Gemini API wrapper (T=0.0, timeout 60s, max_retries=4, backoff [5,15,30,60]s)
│   ├── baseline.py              # Nhánh baseline (chỉ mã After) -> generated_tests/baseline/
│   ├── pipeline_2stage.py       # Nhánh 2-stage ΔAST v1/v2 -> generated_tests/delta_ast/ & delta_ast_v2/
│   ├── runner.py                # Chạy kiểm thử vi sai Before/After trong TemporaryDirectory
│   ├── metrics.py               # Tổng hợp RCR, SDR và đo Test Smells qua TV3 smell_detector.py
│   └── prompts/                 # 5 tệp prompt (baseline.txt, stage1/2 v1 & v2)
├── tv3_readonly/                # Bản sao CHỈ ĐỌC của TV3 (KHÔNG chỉnh sửa)
│   ├── README_READONLY.md
│   ├── TV3_sections_draft.md
│   └── tv3_astdiff/             # dataset/pairs (15 cặp), src/, outputs/llm_inputs.jsonl, delta_ast/, tests/
├── outputs_run1/                # 150 tệp kết quả thật Run 1 (75 raw_*.txt, 30 rationale.md, 45 test_generated.py)
├── outputs_run2/                # 150 tệp kết quả thật Run 2 (75 raw_*.txt, 30 rationale.md, 45 test_generated.py)
├── outputs_run3/                # 150 tệp kết quả thật Run 3 (75 raw_*.txt, 30 rationale.md, 45 test_generated.py)
├── results/                     # 8 tệp số liệu CHÍNH THỨC của 3 lần chạy thật ngày 28/11/2026
│   ├── results_v2_run1.csv      # 45 dòng (15 cặp × 3 cấu hình) — Run 1
│   ├── results_v2_run2.csv      # 45 dòng (15 cặp × 3 cấu hình) — Run 2
│   ├── results_v2_run3.csv      # 45 dòng (15 cặp × 3 cấu hình) — Run 3
│   ├── summary_run1.json        # Tổng hợp Run 1
│   ├── summary_run2.json        # Tổng hợp Run 2
│   ├── summary_run3.json        # Tổng hợp Run 3
│   ├── results_v2.csv           # Bản đồng bộ từ Run 3 (SHA-256 trùng results_v2_run3.csv)
│   └── summary.json             # Bản đồng bộ giá trị từ Run 3 (chỉ khác thứ tự key JSON)
├── docs/
│   ├── TV4_sections_revised.txt # Bản cập nhật mới nhất các mục TV4 (khuyên dùng)
│   ├── TV4_sections_draft.md    # Bản nháp cũ (tham khảo lịch sử)
│   └── TV4_KET_QUA_VA_BAN_GIAO.md # Báo cáo rà soát 135 lượt chạy, đối chiếu v1→v2 và mục IV.B.2 mới
└── legacy_pilot/                # Tệp cũ / pilot (CHỈ lưu trữ — KHÔNG dùng làm số liệu chính thức)
    ├── README_legacy_pilot.md   # TV4/README.md cũ (chứa số liệu mock)
    ├── BAN_GIAO_NHOM.md         # Biên bản cũ (ghi nhầm gemini-2.5-flash & số liệu pilot)
    ├── plan_tv4_dien.md         # Kế hoạch tiến độ cũ
    ├── results.csv              # Pilot 2 dòng của P01 (28/11 22:01)
    ├── smell_check.json         # Pilot cũ (28/11 22:01, trùng SHA-256 với smells_summary.json)
    ├── smells_summary.json      # Pilot cũ (28/11 22:01, trùng SHA-256 với smell_check.json)
    └── case_studies.md          # Bản minh họa mock/pilot cũ (28/11 22:01, rationale tiếng Việt)
```

---

## 2. Lưu ý minh bạch & Phân biệt số liệu chuẩn

1. **Không chép lặp `TV4/outputs/`:** Đã đối chiếu SHA-256 toàn bộ 150 tệp giữa `TV4/outputs/` và `TV4/outputs_run3/` — **0 khác biệt**. Vì vậy gói này chỉ lưu `outputs_run1/`, `outputs_run2/`, `outputs_run3/` (tổng **450 tệp** / **225 tệp `raw_*.txt`**).
2. **`results_v2.csv` và `summary.json` là Run 3, KHÔNG phải trung bình 3 runs:**
   - Khi chạy `--runs 3`, script đồng bộ lần chạy cuối (`outputs_run3/`) sang `results_v2.csv` và `summary.json`.
   - `summary.json` và `summary_run3.json` có **cùng 100% giá trị** (chỉ khác thứ tự khóa JSON do cơ chế merge dict cũ).
   - Khi thống kê cho bài báo, vui lòng đọc trực tiếp cả 3 tệp `summary_run1.json`, `summary_run2.json`, `summary_run3.json` (hoặc `results_v2_run1..3.csv`).
3. **Thông tin model chạy thực tế (minh bạch):**
   - 3 runs ngày **28/11/2026** (135 lượt sinh test: `3 runs × 15 cặp × 3 cấu hình`) chạy qua biến môi trường `GEMINI_MODEL=gemini-3.5-flash-lite` (không có cross-model fallback và không fallback về mock).
   - Lưu ý: giá trị mặc định trong `src/llm_client.py` và `.env.example` là `gemini-3.8-flash`; tài liệu cũ `legacy_pilot/BAN_GIAO_NHOM.md` ghi nhầm `gemini-2.5-flash`.
   - Giới hạn đối soát trên đĩa: mã nguồn chỉ in `res['model']` ra `stdout`, **không ghi tên model vào trong** `raw_*.txt` hay CSV/JSON.
4. **Dữ liệu `smells_summary.json`, `smell_check.json`, `results.csv`, `case_studies.md`:** Cả 4 tệp đều có dấu thời gian `28/11/2026 22:01:26` (trước đợt chạy thật `23:12–23:27`) và chứa dữ liệu pilot/mock cũ nên đã được tách riêng vào `legacy_pilot/`.

### Bảng tra nhanh file số liệu chính thức

| Mục đích | Tệp cần đọc |
| :--- | :--- |
| Tổng hợp từng run (RCR, SDR, Tests, Smells) | `results/summary_run1.json`, `results/summary_run2.json`, `results/summary_run3.json` |
| Chi tiết 45 lượt mỗi run (tổng 135 dòng) | `results/results_v2_run1.csv`, `results/results_v2_run2.csv`, `results/results_v2_run3.csv` |
| Raw response LLM & test sinh ra | `outputs_run1/`, `outputs_run2/`, `outputs_run3/` |
| Dữ liệu đầu vào TV3 (`ΔAST` + 15 cặp) | `tv3_readonly/tv3_astdiff/outputs/llm_inputs.jsonl`, `tv3_readonly/tv3_astdiff/dataset/pairs/` |
| Nội dung bài báo TV4 cập nhật | `docs/TV4_sections_revised.txt`, `docs/TV4_KET_QUA_VA_BAN_GIAO.md` |

---

## 3. Cài đặt & Cấu hình `.env`

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Chỉnh `.env` hoặc đặt biến môi trường trước khi chạy API thật:
```powershell
$env:GEMINI_API_KEY = "<YOUR_API_KEY>"
$env:GEMINI_MODEL   = "gemini-3.5-flash-lite"
```

> **Bảo mật:** Tuyệt đối **KHÔNG** commit tệp `.env` chứa API key thật lên Git hoặc tải lên Drive chung.

---

## 4. Chạy lại toàn bộ pipeline End-to-End

Luồng liên thông: `tv3_readonly/tv3_astdiff/outputs/llm_inputs.jsonl` → TV4 sinh test (`outputs/` + `generated_tests/baseline`, `generated_tests/delta_ast`, `generated_tests/delta_ast_v2`) → TV4 `runner.py` & `metrics.py` → TV3 `drift_eval.py` & `run_smells.py` (và `plot_results.py` nếu có `matplotlib`).

Mọi lệnh dưới đây đều xuất sang `--output-root` / `-OutputRoot` riêng để **không bao giờ ghi đè** `outputs_run1..3/` hay `results/`.

### (a) Kiểm tra nhanh luồng nối bằng `--mock` (không cần API key)
```powershell
# 1 cặp (nhanh):
python run_pipeline.py --pair P01_late_checkout_fee --mock --output-root _tmp_mock_check --run-tv3-eval

# Toàn bộ 15 cặp bằng PowerShell:
.\run_all.ps1 -Mock -All -OutputRoot _tmp_mock_all
```

### (b) Chạy tái lập đầy đủ bằng Gemini API thật (3 runs × 15 cặp × 3 cấu hình)
```powershell
.\run_all.ps1 -All -Runs 3 -OutputRoot _repro_real
```
Hoặc bằng Python đa nền tảng:
```bash
python run_pipeline.py --all --runs 3 --inputs tv3_readonly/tv3_astdiff/outputs/llm_inputs.jsonl --output-root _repro_real --run-tv3-eval
```

### (c) Chạy kiểm định riêng của TV3 (tùy chọn — xuất CSV ra thư mục tạm để giữ `tv3_readonly/` nguyên vẹn)
```bash
python tv3_readonly/tv3_astdiff/src/validate_dataset.py tv3_readonly/tv3_astdiff/dataset/pairs _tmp_tv3_gt.csv
python -m pytest -q tv3_readonly/tv3_astdiff/tests
```
