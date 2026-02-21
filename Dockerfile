FROM python:3.12.4

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY import_export/requirements.txt requirements.txt

RUN pip install --upgrade pip
RUN pip install -r requirements.txt

COPY mysite .

CMD ["python", "manage.py", "runserver"]