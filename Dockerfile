FROM python:3.12.4

ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install poetry==1.8.2

COPY pyproject.toml poetry.lock* ./

RUN poetry config virtualenvs.create false \
    && poetry export -f requirements.txt -o requirements.txt --without-hashes


RUN pip install --upgrade pip
RUN pip install -r requirements.txt

COPY prod/mysite .

CMD ["gunicorn", "mysite.wsgi:application", "--bind", "0.0.0.0:8000"]