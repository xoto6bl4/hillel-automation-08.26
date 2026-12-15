FROM python:3.12-slim-bookworm

WORKDIR /app
RUN python -m pip install --no-cache-dir \
    psycopg2-binary==2.9.11 pytest==8.4.2 allure-pytest==2.16.2
COPY homework_25.py test_app.py ./

CMD ["python", "-m", "pytest", "-v", "--alluredir=/allure-results", "--clean-alluredir"]
