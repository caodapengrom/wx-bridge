FROM python:3.11-slim
WORKDIR /app
RUN pip install --no-cache-dir flask requests
COPY wx_bridge.py /app/wx_bridge.py
EXPOSE 5006
CMD ["python3", "/app/wx_bridge.py"]
