# Môi trường chấm P0

Test do model sinh là mã chưa được rà. Chấm chúng ở nơi không có API key và không có mạng, tách khỏi môi trường gọi API.

`drift_eval.py` đã bỏ các biến môi trường chứa API key, token và secret trước khi chạy test. Phần mạng làm theo một trong hai cách dưới đây.

## Cách 1: Docker (nên dùng)

Từ gốc repo:

```bash
docker build -t p0-eval -f docs/p0/Dockerfile.eval docs/p0
docker run --rm --network none -e REQUIRE_OFFLINE=1 -v "$PWD:/repo" p0-eval
```

- Trên PowerShell, thay `$PWD` bằng `${PWD}`. Trên Git Bash, thêm `MSYS_NO_PATHCONV=1` trước lệnh `docker run`.
- Không truyền `.env` hay `-e GEMINI_API_KEY`. Chuyển `.env` ra ngoài repo trước khi chạy, vì thư mục repo được gắn vào container.

## Cách 2: ngắt mạng

Cài thư viện trước khi còn mạng: `python -m pip install pytest==9.2.0 "matplotlib>=3.7"`. Sau đó tắt Wi-Fi và rút cáp mạng, mở cửa sổ dòng lệnh mới không có API key, rồi chạy:

```bash
REQUIRE_OFFLINE=1 bash reproduce_p0.sh
```

`REQUIRE_OFFLINE=1` làm script dừng nếu máy vẫn có mạng. Dòng `[0/4] Network` cho biết trạng thái đo được; lưu dòng này cùng log chấm.

## Ghi vào bài

Chỉ viết "executed without network access" nếu lần chấm chính thức in `not reachable (offline)`. Dùng cùng một môi trường cho cả 315 vị trí và ghi phiên bản Python, pytest vào `freeze.md`.
