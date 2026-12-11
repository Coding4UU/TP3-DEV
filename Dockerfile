# TP4 - container image of the DevOps API
FROM python:3.10-alpine

WORKDIR /code

# 1) dependencies first: this layer stays cached while only the code changes
#    requirements-docker.txt = runtime + tests (no pylint / pytest-cov)
COPY requirements-docker.txt /code/requirements-docker.txt
RUN pip install --no-cache-dir --retries 10 --timeout 60 -r /code/requirements-docker.txt

# 2) then the code and the tests (so "docker run --rm <img> pytest" works)
COPY ./app /code/app
COPY ./test_main.py /code/test_main.py

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD wget -qO- http://127.0.0.1:8000/ || exit 1

# --host 0.0.0.0: 127.0.0.1 inside the container is unreachable from the host
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
