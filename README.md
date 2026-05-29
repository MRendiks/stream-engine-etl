# 🚀 Stream ETL Engine

[![Status](https://img.shields.io/badge/Status-Active-success?style=flat-square)](https://github.com/MRendiks/stream-etl-engine) [![License](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

**🛠️ Tech Stack:**<br>
[![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white) ![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white) ![Elasticsearch](https://img.shields.io/badge/Elasticsearch-005571?style=flat-square&logo=elasticsearch&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-DC382D?style=flat-square&logo=redis&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square&logo=pandas&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white) ![Alpine](https://img.shields.io/badge/Alpine_Linux-0D597F?style=flat-square&logo=alpinelinux&logoColor=white)

**📥 Supported Inputs:**<br>
![Kafka](https://img.shields.io/badge/Kafka-231F20?style=flat-square&logo=apachekafka) ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white) ![Elasticsearch](https://img.shields.io/badge/Elasticsearch-005571?style=flat-square&logo=elasticsearch&logoColor=white) ![Beanstalkd](https://img.shields.io/badge/Beanstalkd-F57046?style=flat-square) ![CSV/File](https://img.shields.io/badge/CSV_or_File-gray?style=flat-square)

**📤 Supported Outputs:**<br>
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=flat-square&logo=postgresql&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-4479A1?style=flat-square&logo=mysql&logoColor=white) ![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=flat-square&logo=mongodb&logoColor=white) ![Elasticsearch](https://img.shields.io/badge/Elasticsearch-005571?style=flat-square&logo=elasticsearch&logoColor=white) ![Kafka](https://img.shields.io/badge/Kafka-231F20?style=flat-square&logo=apachekafka) ![AWS S3](https://img.shields.io/badge/AWS_S3-569A31?style=flat-square&logo=amazons3&logoColor=white) ![Beanstalkd](https://img.shields.io/badge/Beanstalkd-F57046?style=flat-square) ![File/Std](https://img.shields.io/badge/File_or_Stdout-gray?style=flat-square)

> **Stream ETL Engine** is a modular, configuration-driven ETL (Extract, Transform, Load) data processing framework built for high-throughput, event-driven data pipelines. It solves the problem of building and managing multiple parallel data ingestion pipelines—from Kafka streams, Beanstalkd queues, and databases—without writing a new service from scratch each time. Engineers define pipelines declaratively in JSON (stored in MongoDB or locally), wiring together pluggable **Input**, **Filter**, **Process**, and **Output** driver components. The engine supports advanced capabilities including dynamic relational PostgreSQL mapping with FK resolution, complex JSON transformations, and atomic batch upserts.

---

## ✨ Core Features

| Feature | Description |
|---|---|
| **Configuration-Driven Pipelines** | Entire pipeline topology (input → filter → process → output) is defined via JSON. No code changes needed for new pipeline variants. |
| **Pluggable Driver Architecture** | Factory pattern with 8 input drivers, 2 filter drivers, 4 process drivers, and 12 output drivers. All hot-swappable via config `type` key. |
| **Dynamic Relational Mapping** | `mapping_relational` process driver maps arbitrary JSON events to multi-table PostgreSQL schemas with automatic FK resolution, array expansion (one-to-many), and conditional `skip_if` table logic. |
| **Atomic Batch Upserts to PostgreSQL** | `postgresql_relational` output driver uses SQLAlchemy with `ON CONFLICT DO UPDATE`, executes all tables in a single atomic transaction, and rolls back on failure. |
| **Custom JMESPath Functions** | 20+ built-in custom JMESPath functions (`md5`, `to_point_pg`, `combine_text`, `conditions`, `ensure_list`, `json_loads`, etc.) for complex field transformations without code. |
| **Multi-Source Ingestion** | Simultaneously consume from Kafka (kafka-python & confluent-kafka), Beanstalkd, Elasticsearch, PostgreSQL, MySQL, CSV, and flat files. |
| **Multi-Sink Output** | Write to PostgreSQL, MySQL, MongoDB, Elasticsearch (v7 & v6), Kafka, Beanstalkd, S3, and local files in the same pipeline. |
| **Singleton Service Connections** | All service clients (PostgreSQL engine pool, Kafka producer, Redis, SSDB, Elasticsearch) use singleton/keyed patterns to prevent connection exhaustion. |
| **Graceful Error Handling** | Per-message try/except with Beanstalkd `bury`/`release`/`delete` ACK semantics. `BrokenPipeError` and `KeyboardInterrupt` propagate for clean shutdown. |
| **Sentry Integration** | Automatic exception capture via `sentry-sdk` configured from `SENTRY_DSN` environment variable. |
| **Containerized Deployment** | Production-ready `Dockerfile` with Alpine Linux, `librdkafka` compiled from source, and `docker-compose.yml` for one-command local deployment. |

---

## 🏗️ Architecture & Data Flow

The engine is built around a **4-stage linear pipeline**: data is pulled from a source by an **Input** driver, conditionally dropped by **Filter** drivers, transformed/enriched by a chain of **Process** drivers, and finally written to one or more sinks by **Output** drivers. All stages are composed at runtime from a single JSON configuration document.

```mermaid
flowchart TD
    classDef source fill:#dbeafe,stroke:#1d4ed8,stroke-width:2px,color:#1e3a8a
    classDef filter fill:#fef9c3,stroke:#ca8a04,stroke-width:2px,color:#713f12
    classDef process fill:#dcfce7,stroke:#16a34a,stroke-width:2px,color:#14532d
    classDef output fill:#fce7f3,stroke:#db2777,stroke-width:2px,color:#831843
    classDef config fill:#f3f4f6,stroke:#6b7280,stroke-width:2px,color:#111827
    classDef service fill:#ede9fe,stroke:#7c3aed,stroke-width:2px,color:#4c1d95

    subgraph CONFIG ["⚙️ Config Layer (JSON via MongoDB or local file)"]
        C1[("MongoDB<br/>Config Store")]:::config
        C2[("Local .json<br/>Config File")]:::config
    end

    C1 --> INIT
    C2 --> INIT
    INIT["🔧 Wrapper.__init__<br/>(Init all Drivers)"]:::config

    subgraph INPUT ["📥 Input Stage"]
        I1["kafka / kafka_confluent<br/>(Confluent & kafka-python)"]:::source
        I2["beanstalk<br/>(Greenstalk)"]:::source
        I3["elasticsearch<br/>(Scroll API)"]:::source
        I4["postgres / mysql<br/>(SQL query)"]:::source
        I5["csv / file<br/>(Local files)"]:::source
    end

    INIT --> INPUT

    subgraph FILTER ["🔽 Filter Stage (optional, chained)"]
        F1["value / date / is_exists<br/>(Field value assertion)"]:::filter
        F2["ssdb<br/>(Distributed dedup cache)"]:::filter
    end

    INPUT -->|"yield datum"| FILTER

    subgraph PROCESS ["⚙️ Process Stage (chained, sequential)"]
        P1["mapping / mapping_relational<br/>(JMESPath field mapping)"]:::process
    end

    FILTER -->|"pass"| PROCESS
    FILTER -->|"drop"| DISCARD["🗑️ Discarded"]

    subgraph SERVICES ["🔌 Shared Services (Singleton Pattern)"]
        S1[("PostgreSQL<br/>SQLAlchemy Pool")]:::service
        S2[("Kafka Producer<br/>kafka-python")]:::service
        S3[("Elasticsearch 7/8")]:::service
        S4[("Redis / SSDB<br/>Dedup Cache")]:::service
        S7[("MongoDB<br/>Config & Storage")]:::service
    end

    PROCESS <--> SERVICES

    subgraph OUTPUT ["📤 Output Stage (multi-sink, parallel)"]
        O1["postgresql_relational<br/>(Atomic multi-table upsert)"]:::output
        O2["postgres / postgresql<br/>(Single-table upsert)"]:::output
        O3["elasticsearch / elasticsearch6<br/>(Index document)"]:::output
        O4["kafka<br/>(Produce message)"]:::output
        O5["mongo<br/>(Insert document)"]:::output
        O6["s3<br/>(Upload object)"]:::output
        O7["beanstalk<br/>(Enqueue job)"]:::output
        O8["file / std<br/>(Write to disk / stdout)"]:::output
    end

    PROCESS -->|"transformed datum"| OUTPUT
```

### Key Architectural Decisions

| Decision | Rationale |
|---|---|
| **Factory Pattern per Stage** | `InputDriverFactory`, `ProcessDriverFactory`, etc. resolve driver class from config `type` key. Zero coupling between stages. |
| **Generator-based Input** | All input drivers implement `__iter__` as a `yield` generator, enabling infinite polling loops with minimal memory footprint. |
| **Sequential Process Chaining** | Each process driver receives the output of the previous one, enabling composable enrichment pipelines (e.g., `mapping → percolator → relational_mapping`). |
| **Buffered Batch Output** | `postgresql_relational` driver buffers records and flushes in configurable `batch_size` chunks within a single transaction to maximize PostgreSQL write throughput. |
| **JMESPath + Custom Functions** | All field transformations use JMESPath expressions, avoiding hardcoded field names in Python. Custom functions extend JMESPath with domain-specific operations. |

---

## ⚙️ Engine Workflow & Execution Logic

The core execution lifecycle is implemented in `source/component/__init__.py` inside the `Wrapper` class. Below is the exact internal state machine derived from the source code.

```mermaid
sequenceDiagram
    autonumber
    participant CLI as CLI (main.py)
    participant CFG as Config Source (MongoDB / JSON)
    participant W as Wrapper
    participant IN as Input Driver
    participant FLT as Filter Driver(s)
    participant PRC as Process Driver(s)
    participant OUT as Output Driver(s)
    participant ERR as Error Handler

    CLI->>CFG: load_dotenv() + argparse (-c, --is-file, -l)
    CFG-->>CLI: pipeline config dict
    CLI->>W: Wrapper(**config)
    W->>IN: InputDriverFactory.create(type=...)
    W->>FLT: FilterDriverFactory.create(type=...) x N
    W->>PRC: ProcessDriverFactory.create(type=...) x N
    W->>OUT: OutputDriverFactory.create(type=...) x N
    Note over W: All drivers initialized. Engine ready.

    W->>IN: iter(input_driver) — start polling loop
    loop Infinite polling (until KeyboardInterrupt or BrokenPipeError)
        IN-->>W: yield datum (single record or batch)
        W->>W: ensure_list(datum)

        loop For each Filter driver
            W->>FLT: filter_driver.filter(datum)
            alt Filter PASS
                FLT-->>W: datum (pass-through)
            else Filter DROP
                FLT-->>W: None
                Note over W: Item discarded. Skip to next datum.
            end
        end

        loop For each Process driver (sequential)
            W->>PRC: process_driver.process(datum)
            PRC-->>W: transformed datum
            W->>W: ensure_list(result) — flatten to list
        end

        loop For each Output driver
            W->>OUT: output_driver.put(datum)
            OUT-->>W: ack (write successful)
        end

        W->>IN: exception_handler(action='success') — ACK / delete job

        alt Exception: QueueFull
            W->>IN: exception_handler(action='waiting')
            Note over W: Back-pressure. Status=WAITING.
        else Exception: General
            W->>ERR: print(traceback) + logger.error(e)
            W->>IN: exception_handler() — bury / release job
            Note over W: Status=ERROR. Continue to next datum.
        end
    end

    Note over W: KeyboardInterrupt — graceful shutdown
    loop For each Output driver
        W->>OUT: output_driver.before_exit() — flush buffer
    end
    W->>IN: input_driver.close()
    Note over W: Engine stopped cleanly.
```

### Execution State Machine

```mermaid
flowchart LR
    S([START]) --> INIT["App Init<br/>Load Config"]
    INIT --> POLL["Polling Loop<br/>Input Driver"]
    POLL --> FILTER{"Filter<br/>Check"}
    FILTER -->|Pass| PROCESS["Process Chain<br/>Transform + Enrich"]
    FILTER -->|Drop| POLL
    PROCESS --> OUTPUT["Write to<br/>Output Sink"]
    OUTPUT --> ACK["ACK / Delete<br/>Input Job"]
    ACK --> POLL
    OUTPUT -->|Error| ERRH["Error Handler<br/>Bury + Log + Sentry"]
    ERRH --> POLL
    POLL -->|KeyboardInterrupt| SHUTDOWN["Graceful Shutdown<br/>before_exit + close"]
    SHUTDOWN --> E([END])

    style S fill:#22c55e,color:#fff
    style E fill:#ef4444,color:#fff
    style POLL fill:#3b82f6,color:#fff
    style PROCESS fill:#8b5cf6,color:#fff
    style OUTPUT fill:#ec4899,color:#fff
    style ERRH fill:#f97316,color:#fff
    style SHUTDOWN fill:#6b7280,color:#fff
```

### Beanstalkd Job ACK Semantics

| Outcome | Action | Beanstalkd Effect |
|---|---|---|
| Success | `exception_handler(action='success')` | `delete(job)` — job removed permanently |
| `QueueFull` error | `exception_handler(action='waiting')` | `release(job, delay=30)` — re-queued after 30s |
| Any other exception | `exception_handler()` (default) | `bury(job)` — moved to buried state for inspection |

---

## 🛠️ Tech Stack & Prerequisites

| Technology | Version | Role |
|---|---|---|
| **Python** | `3.11` (Dockerfile) | Runtime language |
| **confluent-kafka** | `2.5.3` | High-performance Kafka consumer (librdkafka-based) |
| **kafka-python** | `2.0.2` | Kafka producer (singleton service) |
| **SQLAlchemy** | `2.0.43` | PostgreSQL ORM / query builder |
| **psycopg2-binary** | `2.9.9` | PostgreSQL driver |
| **GeoAlchemy2** | `0.18.0` | Geospatial `Geography` type support for PostgreSQL |
| **pymongo** | `4.11.1` | MongoDB driver (config store + output) |
| **elasticsearch** | `8.15.1` | Elasticsearch 8.x client |
| **elasticsearch7** | `7.17.12` | Elasticsearch 7.x client (legacy pipelines) |
| **jmespath** | `1.0.1` | JMESPath field extraction (core of all mapping drivers) |
| **pydantic** | `2.10.6` | Settings management via `BaseSetting` |
| **python-dotenv** | `1.0.1` | `.env` file loader |
| **loguru** | `0.7.2` | Structured logging |
| **sentry-sdk** | `2.14.0` | Exception tracking |
| **greenstalk** | `2.0.2` | Beanstalkd client (input & output) |
| **redis** | `5.2.0` | Redis cache service |
| **dateparser** | `1.2.0` | Flexible date string parsing |
| **pandas** | `2.2.3` | Tabular data operations |
| **s3fs** | `2024.12.0` | S3 filesystem access |
| **librdkafka** | `2.11.0` (compiled from source) | C library backing confluent-kafka |

### System Requirements

- **Python** ≥ 3.11
- **Docker** & **Docker Compose** (for containerized deployment)
- **Network access** to MongoDB (config store), Kafka broker, PostgreSQL/Elasticsearch (pipeline-dependent)

---

## 📁 Project Structure

```text
base-engine-team-relay/
│
├── Dockerfile                          # Alpine + librdkafka 2.11.0 + pip install
├── docker-compose.yml                  # One-command local deployment
├── pyproject.toml                      # Modern Python packaging configuration (Hatch/uv)
├── .dockerignore
├── .gitignore
├── README.md
│
└── source/                             # All application source code
    │
    ├── main.py                         # CLI entry point — argparse, config load, Wrapper.run()
    ├── config.py                       # Pydantic BaseSetting — reads .env for MongoDB creds
    ├── example.env                     # Template for .env file (all required vars)
    ├── event.sql                       # SQL DDL for event-related PostgreSQL tables (example schema)
    │
    ├── component/                      # ── PIPELINE STAGE IMPLEMENTATIONS ──
    │   ├── __init__.py                 # Wrapper: main run loop + error handling
    │   │
    │   ├── input/driver/
    │   │   ├── factory/__init__.py     # InputDriverFactory (resolves type → class)
    │   │   ├── kafka.py                # kafka-python consumer
    │   │   ├── kafka_confluent.py      # confluent-kafka consumer (high-perf)
    │   │   ├── beanstalk.py            # Beanstalkd consumer with ACK semantics
    │   │   ├── elasticsearch.py        # Elasticsearch scroll reader
    │   │   ├── postgres.py             # PostgreSQL query reader
    │   │   ├── mysql.py                # MySQL query reader
    │   │   ├── csv.py                  # CSV file reader
    │   │   └── file.py                 # JSONL / flat file reader
    │   │
    │   ├── filter/driver/
    │   │   ├── factory/__init__.py     # FilterDriverFactory
    │   │   ├── value.py                # Value / Date / IsExists assertions
    │   │   ├── ssdb.py                 # SSDB-based distributed deduplication
    │   │
    │   ├── process/driver/
    │   │   ├── factory/__init__.py     # ProcessDriverFactory (50+ registered drivers)
    │   │   ├── mapping.py              # General JMESPath field mapping
    │   │   ├── general_process.py      # General Proccess mapping
    │   │   └── ...                     # 2+ additional specialized process drivers
    │   │
    │   └── output/driver/
    │       ├── factory/__init__.py     # OutputDriverFactory (13 registered drivers)
    │       ├── postgresql_relational.py # Atomic multi-table upsert (buffered batch)
    │       ├── postgres.py             # Single-table PostgreSQL upsert
    │       ├── elasticsearch.py        # Elasticsearch 8.x index writer
    │       ├── elasticsearch_6.py      # Elasticsearch 6.x writer (legacy)
    │       ├── kafka.py                # Kafka producer output
    │       ├── mongo.py                # MongoDB insert output
    │       ├── mysql.py                # MySQL insert output
    │       ├── s3.py                   # AWS S3 object upload
    │       ├── beanstalk.py            # Beanstalkd enqueue output
    │       ├── file.py                 # Local file write output
    │       └── std.py                  # stdout print output (debug/dev)
    │
    ├── service/                        # ── SHARED SERVICE CLIENTS (Singleton) ──
    │   ├── __init__.py                 # Service registry — static factory methods
    │   ├── postgresql.py               # SQLAlchemy engine pool + upsert / insert helpers
    │   ├── postgres.py                 # psycopg2-based PostgreSQL service
    │   ├── kafka.py                    # KafkaProducer singleton
    │   ├── elasticsearch.py            # ElasticSearch 8.x service
    │   ├── mongo.py                    # MongoDB connection service
    │   ├── redis.py                    # Redis cache service
    │   ├── ssdb.py                     # SSDB (Redis-compatible) service
    │   ├── mysql.py                    # MySQL connection service
    │   ├── http_request.py             # Generic HTTP POST service
    │   └── sentry.py                   # Sentry SDK integration
    │
    ├── helper/                         # ── UTILITIES & CUSTOM JMESPATH FUNCTIONS ──
    │   ├── __init__.py                 # CustomFunction class (20+ JMESPath extensions)
    │   └── mapper.py                   # Additional mapping utility functions
    │
    └── resources/                      # Static assets, SQL schemas, config templates
```





---

## 🚀 Getting Started & Installation

### Option A: Local Development (Virtual Environment)

**Step 1 — Clone the repository**

```bash
git clone https://github.com/MRendiks/stream-etl-engine.git
cd stream-etl-engine
```

**Step 2 — Create and activate virtual environment**

```bash
# Create venv
python -m venv .venv

# Activate — Linux/macOS
source .venv/bin/activate

# Activate — Windows (PowerShell)
.venv\Scripts\Activate.ps1
```

**Step 3 — Install the engine**

> ⚠️ Make sure you are using **Python 3.10** or later.

This project uses modern Python packaging via `pyproject.toml` (compatible with `pip` and `uv`).

```bash
# Using standard pip (editable mode)
pip install -e .

# OR using uv (recommended for speed)
uv sync
```

**Step 4 — Configure environment variables**

Copy the example env file and fill in your values:

```bash
cp source/example.env source/.env
```

Edit `source/.env` with your actual credentials:

```env
# ── MongoDB (Pipeline Config Store) ────────────────────────────
MONGO_HOST=your-mongo-host
MONGO_PORT=27017
MONGO_USER=your_mongo_user
MONGO_PASS=your_mongo_password
MONGO_DB=your_database_name
MONGO_COLLECTION=engine_config
# Optional: full URI overrides individual fields above
# MONGO_URI=mongodb://user:pass@host:port

# ── Redis / SSDB (Dedup Cache) ──────────────────────────────────
REDIS_HOST=your_redis_host
REDIS_PORT=6379
REDIS_PASSWORD=your_redis_password
REDIS_DB=0
REDIS_CACHE_SERVICE_HOST=your_redis_cache_host
REDIS_CACHE_SERVICE_PORT=6379

# ── Sentry (Optional: Error Tracking) ──────────────────────────
SENTRY_DSN=https://your-sentry-dsn@sentry.io/project
```

---

### Option B: Docker Compose (Recommended for Deployment)

The `docker-compose.yml` at the project root is ready to use. It builds the image from the local `Dockerfile` and mounts the `source/` directory for development.

**Step 1 — Ensure `source/.env` is configured** (see Step 4 above)

**Step 2 — Build and start the container**

```bash
# Build image and start engine (runs in background)
docker-compose up -d --build
```

**Step 3 — Verify it's running**

```bash
# Check container status
docker-compose ps

# Follow logs in real-time
docker-compose logs -f engine
```

**Step 4 — Stop the engine**

```bash
docker-compose down
```

#### Customizing the Pipeline Config

Edit the `command` field in `docker-compose.yml` to point to your pipeline:

```yaml
services:
  engine:
    # Load config from MongoDB (recommended for production)
    command: ["-c", "your_mongo_config_id", "-l", "INFO"]

    # OR: Load from a local JSON file (for testing)
    command: ["-c", "test", "--is-file", "-l", "DEBUG"]
```

---

### Option C: Manual Docker Build & Run

```bash
# Build image
docker build -t base-engine-de:latest .

# Run with MongoDB config
docker run --rm \
  --env-file ./source/.env \
  -v $(pwd)/source:/app \
  base-engine-de:latest \
  -c your_config_id -l INFO

# Run with local JSON config
docker run --rm \
  --env-file ./source/.env \
  -v $(pwd)/source:/app \
  base-engine-de:latest \
  -c test --is-file -l DEBUG
```

---

## 📖 Usage & Pipeline Execution

### CLI Reference

```bash
cd source
python main.py [OPTIONS]
```

| Argument | Short | Required | Default | Description |
|---|---|---|---|---|
| `--config_name` | `-c` | ✅ Yes | — | MongoDB document `_id` OR local filename (without `.json`) |
| `--is-file` | — | ❌ No | `False` | Load config from a local `.json` file instead of MongoDB |
| `--log-level` | `-l` | ❌ No | `INFO` | Log level: `TRACE`, `DEBUG`, `INFO`, `WARNING`, `ERROR` |

```bash
# Run with MongoDB config (production)
cd source && python main.py -c my_pipeline_id -l INFO

# Run with local JSON config (development/testing)
cd source && python main.py -c test --is-file -l DEBUG

# Trace-level logging for deep debugging
cd source && python main.py -c my_pipeline_id -l TRACE
```

---

### Pipeline Configuration Structure

All pipeline behavior is driven by a single JSON document with top-level keys matching the `Wrapper` constructor:

```json
{
  "input": {
    "type": "kafka_confluent",
    "bootstrap_servers": "kafka-broker:9092",
    "topic": "app-events-raw",
    "group_id": "base-engine-consumer-group",
    "offset": "earliest"
  },
  "filter": [
    {
      "type": "value",
      "field": "raw.event_type",
      "values": ["purchase", "signup", "login"]
    }
  ],
  "process": [
    {
      "type": "mapping_relational",
      "load_custom_functions": true,
      "tables": [
        {
          "table": "events",
          "schema": "public",
          "pk": ["id", "created_at"],
          "mapping": {
            "id": "raw.id",
            "event_type": "raw.event_type",
            "created_at": "to_date_format(raw.created_at, '%Y-%m-%d %H:%M:%S')",
            "user_id": "raw.user_metadata.user_id"
          }
        },
        {
          "table": "purchases",
          "schema": "public",
          "pk": "id",
          "skip_if": {
            "field": "raw.event_type",
            "operator": "not_in",
            "values": ["purchase"]
          },
          "mapping": {
            "id": "raw.id",
            "amount": "raw.transaction.amount",
            "currency": "raw.transaction.currency"
          }
        }
      ]
    }
  ],
  "output": [
    {
      "type": "postgresql_relational",
      "url": "postgresql://app_user:app_pass@db.internal:5432/events_db",
      "schema": "public",
      "batch_size": 100
    }
  ]
}
```

---

### Built-in Custom JMESPath Functions

Available when `"load_custom_functions": true` is set in a process config:

| Function | Signature | Description |
|---|---|---|
| `md5(str)` | `str → str` | MD5 hash of a string |
| `combine_text(a, b, sep)` | `str, str, str → str` | Concatenate two strings with separator |
| `to_date_format(val, fmt)` | `str/int, str → str` | Parse date/timestamp → formatted string |
| `to_point_pg([lat, lon])` | `array → str` | WKT `POINT(lon lat)` for PostgreSQL Geography |
| `conditions(val, op, cmp, true, false)` | `any → any` | Ternary conditional (`==`, `!=`, `in`, `gt`, `lt`) |
| `ensure_list(val)` | `any → list` | Guarantee value is always a list |
| `json_loads(str)` | `str → any` | Parse JSON-encoded string to Python object |
| `json_dumps(val)` | `any → str` | Serialize Python object to JSON string |
| `concat(a, b)` | `list, list → list` | Concatenate two lists |
| `default(val, default)` | `any, str → any` | Return `default` if `val` is falsy |
| `lower(str)` / `upper(str)` / `title(str)` | `str → str` | Case conversion functions |
| `replace(str, old, new)` | `str, str, str → str` | String find-and-replace |
| `split_index(str, sep, idx)` | `str, str, int → str` | Split and get item at index |
| `get_hashtags(data)` | `str/list → list` | Extract hashtags from text |
| `remove_word_in_int(str)` | `str → int` | Parse human numbers (`"1.5K"` → `1500`) |

---

## 🧪 Testing & Quality Assurance

> **Note:** No formal test suite exists yet. Testing is done by running pipelines against local JSON configs and validating database output.

### Functional Testing

```bash
# Run against a local JSON config file
cd source
python main.py -c test --is-file -l DEBUG
```

### Container Verification

```bash
# Verify librdkafka + confluent-kafka installed correctly
docker run --rm base-engine-de:latest python -c \
  "import confluent_kafka; print('librdkafka version:', confluent_kafka.libversion())"

# Check all core imports load without errors
docker run --rm --env-file ./source/.env \
  -v $(pwd)/source:/app base-engine-de:latest \
  python -c "from component import Wrapper; print('Engine imports OK')"
```

### Recommended Linting (for Contributors)

```bash
pip install ruff black isort mypy

# Lint
ruff check source/

# Format
black source/
isort source/

# Type check
mypy source/ --ignore-missing-imports
```

### Debugging Reference

| Scenario | Action |
|---|---|
| Trace all message processing | Use `-l DEBUG` — logs every `Put id {id} into driver` call |
| Inspect buried Beanstalkd jobs | Use `beanstalk-console` web UI |
| Check Kafka consumer lag | `kafka-consumer-groups.sh --describe --group <group_id>` |
| Debug JMESPath expressions | Use [jmespath.org](https://jmespath.org/) playground |

---

## 🤝 Contributing

### Adding a New Process Driver

1. Create `source/component/process/driver/your_driver.py` extending `ProcessDriver`
2. Implement the `process(self, data: Any) -> Any` method
3. Register it in `source/component/process/driver/factory/__init__.py`:

```python
# In create_process_driver():
elif kwargs.get("type") == "your_driver_type":
    return ProcessDriverFactory.create_your_driver(*args, **kwargs)

# New factory method:
@staticmethod
def create_your_driver(*args, **kwargs):
    from component.process.driver.your_driver import YourDriver
    return YourDriver(*args, **kwargs)
```

4. Use it in a JSON pipeline config:

```json
{ "type": "your_driver_type", "your_param": "value" }
```

---

## 📄 License

This project is open-sourced under the [MIT License](LICENSE).

Feel free to use, modify, and distribute — a ⭐ star on GitHub is appreciated!