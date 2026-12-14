FROM python:3.12-slim
WORKDIR /opt/vulnminer
COPY . .
RUN pip install --no-cache-dir .
ENTRYPOINT ["vulnminer"]
