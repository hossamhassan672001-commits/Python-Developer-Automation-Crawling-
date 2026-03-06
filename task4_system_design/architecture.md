# Task 4: System Architecture Design

This document describes the high-level architecture for a scalable automation system, including task distribution, worker scaling, persistence, and monitoring.

## Architecture Diagram

```mermaid
graph TD
    subgraph "External Load Balancer"
        LB[Load Balancer / Ingress]
    end

    subgraph "API Tier"
        API1[API Service A]
        API2[API Service B]
    end

    subgraph "Messaging Layer"
        MQ[(RabbitMQ Cluster)]
    end

    subgraph "Worker Tier (Horizontal Scaling)"
        W1[Worker Node 1]
        W2[Worker Node 2]
        W_N[Worker Node N]
    end

    subgraph "Persistence Layer"
        DB[(SQL Primary)]
        DB_R[(SQL Replica)]
    end

    subgraph "Monitoring & Logging Stack"
        Prom[Prometheus/Grafana]
        ELK[ELK Stack / Centralized Logging]
        Health[System Health Monitor]
    end

    %% Flow
    LB --> API1
    LB --> API2
    API1 --> MQ
    API2 --> MQ
    MQ --> W1
    MQ --> W2
    MQ --> W_N
    W1 --> DB
    W2 --> DB
    W_N --> DB
    DB -.-> DB_R

    %% Monitoring Connections
    W1 -- Telemetry --> Prom
    W2 -- Telemetry --> Prom
    W_N -- Telemetry --> Prom
    API1 -- Logs --> ELK
    API2 -- Logs --> ELK
    W1 -- Errors --> ELK
    Health -- Checks --> LB
    Health -- Checks --> MQ
    Health -- Checks --> DB
```

## Component Descriptions

### 1. Message Queue (RabbitMQ)
- **Role**: Serves as the backbone for task distribution.
- **Why RabbitMQ?**: Reliable message delivery, supports multiple protocols (AMQP), and provides robust queuing patterns (Exchange/Binding).
- **Functionality**: API services push crawling or automation tasks into a queue. Workers subscribe to these queues and process tasks asynchronously.

### 2. Worker Node Architecture
- **Horizontal Scaling**: Workers are stateless and can be scaled horizontally (e.g., via Kubernetes HPA or Docker Swarm) based on the depth of the RabbitMQ queue.
- **Process Isolation**: Each worker runs independent Playwright instances, often in a containerized environment to ensure clean state and resource management.

### 3. SQL Database
- **Role**: Persistent storage for results, user data, and system configurations.
- **High Availability**: Uses a Primary-Replica setup for failover and read scaling.

### 4. Monitoring Stack
- **System Health**: Prometheus pulls metrics from all microservices and workers. Grafana visualizes the uptime and health.
- **System Current Load**: Tracks queue depth in RabbitMQ and CPU/Memory usage across nodes.
- **System Error Logging**: Centralized logging (ELK or similar) captures all tracebacks and automation failures for debugging.

### 5. Failover and Recovery
- **Dead Letter Exchanges (DLX)**: RabbitMQ handles failed tasks by moving them to a DLX for retry or investigation.
- **Database Failover**: Automatic promotion of replicas if the primary SQL node fails.
- **Worker Auto-Restart**: Orchestrators (like K8s) automatically restart crashed worker pods.
