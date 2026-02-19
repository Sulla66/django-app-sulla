FROM python:3.12.4

ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Копируем правильный requirements.txt
COPY import_export/requirements.txt requirements.txt

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

# Копируем весь проект
COPY import_export/mysite/ .

WORKDIR /app