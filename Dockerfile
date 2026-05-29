FROM python:3.11-alpine

# Install build dependencies
RUN apk add --no-cache \
    gcc \
    g++ \
    make \
    cmake \
    git \
    curl \
    bash \
    openssl-dev \
    musl-dev \
    zlib-dev \
    python3-dev \
    postgresql-libs \
    mariadb-connector-c-dev

RUN apk add --no-cache --virtual build-deps gcc musl-dev pkgconf mariadb-dev postgresql-dev

# Install librdkafka v2.11.0 from source
RUN curl -L https://github.com/confluentinc/librdkafka/archive/refs/tags/v2.11.0.tar.gz | tar xz && \
    cd librdkafka-2.11.0 && \
    ./configure && \
    make && \
    make install && \
    cd .. && \
    rm -rf librdkafka-2.11.0

COPY ./source/requirements.txt /
WORKDIR /

# Install confluent-kafka Python binding
RUN pip install --no-cache-dir -r requirements.txt --trusted-host 192.168.20.26 --index-url http://192.168.20.26:6060/simple/ && \
    apk del build-deps

# Confirm installation
RUN python -c "import confluent_kafka; print(confluent_kafka.libversion())"

COPY ./source /app
WORKDIR /app

ENTRYPOINT ["python", "main.py"]