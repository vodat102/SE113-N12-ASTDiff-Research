# Quy ước dữ liệu giữa TV3 và TV4

## Lịch
plan.jsonl là đầu vào chỉ đọc. order là thứ tự dự kiến, slot_id là khóa rút gọn duy nhất. run là số từ 1 đến 3. pair là id đầy đủ của thư mục trong tv3_astdiff/dataset/pairs. arm là chữ A–G. requested_cases là 3. Thứ tự cặp và cấu hình trong cặp đã xáo trộn độc lập từng lượt với seed 1203. Dùng file đã cung cấp làm chuẩn. Kiểm tra trùng khớp với id trong llm_inputs.jsonl trước khi chạy.

Khi gặp E, F hoặc G đầu tiên trong một cặp và lượt, tạo rationale chung và lưu bằng rationale_id, bất kể nhánh nào đến trước. Nếu hết retry mà không có rationale, ghi rõ ba vị trí bị ảnh hưởng. Các nhánh A–D không có rationale. Không gửi lịch hoặc tên arm cho model.

## Đầu vào
Đạt xuất experiments/p0/extraction/llm_inputs.jsonl với các khóa id, entry, before_code, after_code, line_diff, delta_ast. Diễn dùng id để ghép lịch, entry để điền hàm đích. Chỉ chọn trường code theo protocol.md. E/F/G dùng toàn bộ đầu vào D ở Stage 1. F/G chỉ dùng chữ ký, docstring, rationale và yêu cầu chung ở Stage 2.

## Đầu ra r2
- experiments/p0/generated_tests/run{run}/{arm}/{pair}/test_generated.py
- experiments/p0/rationales/{rationale_id}.md
- experiments/p0/logs/{slot_id}/ cho prompt và phản hồi đã loại dữ liệu nhạy cảm
- experiments/p0/requests.jsonl có slot_id hoặc rationale_id, stage, attempt, model, started_at, elapsed_ms, prompt_hash, response_hash, input_tokens, output_tokens và error
- experiments/p0/evaluation/per_test.csv có slot_id, run, pair, arm, nodeid, before, after, strict_hit, reason và log_path
- experiments/p0/evaluation/per_suite.csv có đủ 315 dòng với slot_id, run, pair, arm, generation_status, outcome, reason, any_hit, n_strict_hits, n_functions, n_cases_after, size_ok, smell_count, smelly_functions, parse_ok và test_path
- experiments/p0/evaluation/summary.csv có run, arm, n_planned, n_generated, detect, broken, neutral, other, n_observed, hit_suites, broken_with_hit, n_size_ok, sd và str
- experiments/p0/evaluation/contrasts.csv có run, arm_x, arm_y, metric, n_pairs, b, c, delta_pp, p_exact và p_holm. Chỉ điền b, c, p_exact khi so sánh kết quả nhị phân phù hợp. SD dùng chênh lệch mật độ, không dùng điểm phần trăm.

- Báo cáo bổ sung gồm primary_d_minus_b.json và tables_p0.md. Dùng đúng thư mục đánh giá đã chọn. Mặc định reproduce_p0.sh xuất ra evaluation_repro, còn evaluation là nơi lưu bảng chuẩn sau rà soát.
- Giữ `run_config.json`, `requests.jsonl` và log gốc ngoài bản công khai cho đến khi đã rà bí mật. Stage 1 ghi vào logs/rationales/{rationale_id}/. Chi phí dùng cả thoughts_tokens nếu có.

## Kiểm thử tối thiểu

- Chỉ P0 tính `Failed: DID NOT RAISE` do kỳ vọng pytest.raises không được thỏa là fail. Ngoại lệ khác với loại mong đợi vẫn là error. Chỉ hit nếu cùng nodeid pass trên After.
- Không có tệp → OTHER, phân biệt generation_error và missing theo log, any_hit = NA.
- fail do assertion sang pass và mọi test qua After cho DETECT, any_hit = 1.
- Một test phân biệt và một test fail trên After cho BROKEN, any_hit = 1.
- pass sang pass ở mọi test cho NEUTRAL, any_hit = 0.
- Chỉ có error ở Before và pass ở After cho OTHER, any_hit = 0.
- pass sang fail cho BROKEN. Ghi chiều sai này riêng.
- Collection lỗi, timeout và không ghép được nodeid cho OTHER, any_hit chưa quan sát được.
- Tệp có hai hoặc bốn case vẫn giữ, size_ok = 0. Test tham số hóa với ba tham số riêng tạo ba nodeid.
- So prompt đã render. B và D chỉ khác khối ΔAST. F/G chỉ khác khối anti_smell. C không lẫn ΔAST. Không có đáp án probe.
