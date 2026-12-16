FROM python:3.12-slim
ENV TZ=Asia/Shanghai PYTHONUNBUFFERED=1
RUN pip install --no-cache-dir requests tzdata
WORKDIR /app
COPY run.py notify.py ./
COPY signins ./signins
CMD ["python", "run.py"]
