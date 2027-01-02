FROM python:3.12.16-slim
WORKDIR /app
COPY design/requirements.txt requirements.txt
RUN python -m pip install --no-cache-dir -r requirements.txt
COPY engine engine
COPY offline offline
COPY design design
COPY docs/protocol.md docs/protocol.md
COPY p1.py freeze.json ./
COPY local/pairs local/pairs
ENV REQUIRE_OFFLINE=1 PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 HOME=/tmp
USER 10001:10001
ENTRYPOINT ["python","-B","offline/score.py","/input.zip","/out/results"]
