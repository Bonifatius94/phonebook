FROM python:3.14.2-trixie AS builder

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements_prod.txt requirements.txt
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY --chmod=775 main.py ./

RUN groupadd -g 10001 appuser && \
    useradd -r -u 10001 -g appuser appuser
USER appuser

ENTRYPOINT [ "sh", "-c" ]
CMD [ "fastapi run main.py --host $API_ALLOWED_HOSTS --port $API_HTTP_PORT" ]
