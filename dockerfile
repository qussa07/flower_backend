FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt ./
RUN python -m pip install --no-cache-dir -r requirements.txt

COPY database.py db_async_.py main.py pagination.py utils.py ./
COPY app/ ./app/
COPY lib/ ./lib/

RUN useradd --system --uid 10001 --user-group flowers \
    && mkdir -p uploads/tmp uploads/product uploads/category uploads/products \
    && chown -R flowers:flowers uploads

USER flowers

EXPOSE 8000

CMD ["python", "-m", "uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]