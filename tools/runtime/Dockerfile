# Throwaway image for the scanner and runtime tests. Nothing is installed on the host.
# Packages go into a virtual environment inside the image; versions are recorded in
# /opt/venv/freeze.txt so the tested stack can be named exactly.
FROM python:3.12-slim
RUN apt-get update \
 && apt-get install -y --no-install-recommends strace \
 && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/venv
ENV VIRTUAL_ENV=/opt/venv PATH=/opt/venv/bin:$PATH PIP_NO_CACHE_DIR=1
RUN pip install --index-url https://download.pytorch.org/whl/cpu torch torchvision
RUN pip install docling docling-graph modelaudit pip-audit
RUN pip freeze > /opt/venv/freeze.txt
