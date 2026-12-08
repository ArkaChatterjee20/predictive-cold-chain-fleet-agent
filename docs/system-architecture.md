# System Architecture Document
## Predictive Cold-Chain & Fleet Maintenance Agent

## 1. Introduction

This document describes the overall system architecture of the Predictive Cold-Chain & Fleet Maintenance Agent.

The platform integrates real-time IoT data ingestion, cloud data storage, distributed processing, analytical data modelling, workflow orchestration and Agentic AI.

The architecture is designed to monitor refrigerated vehicles, detect potential equipment failures, assess cargo risks and generate intelligent fleet operation recommendations.

## 2. Architecture Objectives

The architecture must support:

1. Continuous ingestion of vehicle telemetry.
2. Scalable processing of IoT sensor data.
3. Reliable raw event storage and recovery.
4. Distributed data transformation.
5. Analytical vehicle health and cargo risk modelling.
6. Automated data pipeline orchestration.
7. Intelligent incident investigation.
8. Facility discovery and route recommendations.
9. Secure API-based application access.
10. Local and cloud deployment.

## 3. Architectural Layers

| Layer | Technology | Responsibility |
|---|---|---|
| Data Generation | Python | Simulate IoT sensor events |
| Streaming Ingestion | Apache Kafka | Capture real-time telemetry |
| Raw Data Storage | AWS S3 | Preserve original telemetry |
| Big Data Processing | Databricks + PySpark | Clean and enrich telemetry |
| Lakehouse Storage | Delta Lake | Store processed Silver datasets |
| Data Warehouse | Snowflake | Store analytical datasets |
| Analytics Engineering | dbt Core | Create Gold models and data tests |
| Orchestration | Apache Airflow | Coordinate data workflows |
| Agent Orchestration | LangGraph | Coordinate AI agent workflows |
| Backend | FastAPI | Expose application APIs |
| Containerization | Docker | Package application services |
| CI/CD | GitHub Actions | Automate testing and deployment |
| Cloud Deployment | AWS ECS | Host containerized application |

## 4. High-Level Architecture

### 4.1 Data Engineering Flow

Python IoT Simulator
→ Apache Kafka
→ Kafka Consumer / S3 Sink Connector
→ AWS S3 Bronze
→ Databricks + PySpark
→ Delta Lake Silver
→ Snowflake
→ dbt Core
→ Snowflake Gold

### 4.2 Orchestration Flow

Apache Airflow coordinates:

- Databricks processing jobs.
- Silver data availability checks.
- Snowflake loading operations.
- dbt model execution.
- dbt data quality tests.
- Pipeline monitoring and failure handling.

Kafka ingestion and urgent incident detection operate continuously and are not dependent on Airflow scheduling.

### 4.3 Agentic AI Flow

Snowflake Gold Data
→ Fleet Operations Agent
→ Vehicle Health Analysis
→ Cargo Risk Assessment
→ Facility Discovery
→ Route Recommendation
→ Human Approval
→ FastAPI

External geospatial and routing services will provide verified facility and route information.

## 5. Medallion Data Architecture

The platform follows a three-layer Medallion architecture.

### 5.1 Bronze Layer

**Storage:** AWS S3

Purpose:

- Store original IoT events.
- Preserve incoming telemetry.
- Maintain ingestion metadata.
- Support historical replay.
- Enable recovery and auditing.

Example datasets:

- vehicle_telemetry
- refrigeration_telemetry
- gps_location
- cargo_telemetry
- maintenance_events

### 5.2 Silver Layer

**Technology:** Databricks, PySpark and Delta Lake

Purpose:

- Validate incoming schemas.
- Handle missing and invalid readings.
- Remove duplicate events.
- Detect sensor drift.
- Enrich telemetry.
- Calculate vehicle health features.
- Maintain processed Delta tables.

Example datasets:

- silver_vehicle_telemetry
- silver_refrigeration_telemetry
- silver_gps_location
- silver_cargo_telemetry
- silver_vehicle_health_features

### 5.3 Gold Layer

**Technology:** Snowflake and dbt Core

Purpose:

- Create business-oriented analytical datasets.
- Calculate vehicle health scores.
- Assess cargo risks.
- Maintain fleet performance metrics.
- Provide trusted information for AI applications.

Example models:

- dim_vehicle
- dim_driver
- dim_cargo
- dim_maintenance_facility
- fact_vehicle_telemetry
- fact_maintenance_events
- vehicle_health_score
- cargo_risk_assessment
- fleet_performance_summary

## 6. Technology Responsibilities

### Apache Kafka

Kafka is responsible for:

- Receiving continuous IoT events.
- Managing event topics.
- Supporting multiple consumers.
- Handling partitions and offsets.
- Supporting reliable event delivery.

### AWS S3

S3 is responsible for:

- Raw telemetry storage.
- Partitioned event archives.
- Historical data retention.
- Processing recovery support.

### Databricks and PySpark

Databricks is responsible for distributed processing and Delta Lake management.

PySpark performs:

- Schema validation.
- Data cleaning.
- Deduplication.
- Window-based calculations.
- Sensor drift detection.
- Anomaly detection.
- Feature engineering.

### Snowflake and dbt

Snowflake stores analytical datasets.

dbt performs:

- SQL transformations.
- Dimensional modelling.
- Incremental model processing.
- Data quality testing.
- Documentation and lineage generation.

### Apache Airflow

Airflow manages:

- Workflow scheduling.
- Task dependencies.
- Databricks job execution.
- Snowflake loading dependencies.
- dbt execution and testing.
- Retries and failure notifications.

### LangGraph

LangGraph coordinates the Fleet Operations Agent.

It manages:

- Agent state.
- Conditional workflows.
- Tool execution.
- Incident investigation.
- Decision coordination.
- Human approval workflows.

### FastAPI

FastAPI exposes:

- Vehicle telemetry endpoints.
- Vehicle health endpoints.
- Cargo risk endpoints.
- Incident analysis endpoints.
- Facility discovery endpoints.
- Route recommendation endpoints.
- Approval management endpoints.

## 7. Data Processing Execution Patterns

The system uses two complementary execution patterns.

### 7.1 Continuous Streaming

Kafka receives telemetry continuously.

A streaming consumer or processing service handles:

- Event ingestion.
- Urgent anomaly detection.
- Incident generation.
- Operational alerts.

This pathway is designed to avoid waiting for scheduled analytical processing when urgent incidents occur.

### 7.2 Orchestrated Analytical Processing

Apache Airflow coordinates scheduled or event-triggered workflows.

The analytical workflow includes:

1. Verify raw data availability.
2. Trigger Databricks processing.
3. Validate Silver datasets.
4. Load processed data into Snowflake.
5. Execute dbt transformations.
6. Execute dbt tests.
7. Publish successful Gold models.
8. Record pipeline execution status.

## 8. Agentic AI Data Access

The Fleet Operations Agent will use controlled tools to retrieve:

- Vehicle health information.
- Latest telemetry.
- Cargo details.
- Cargo risk assessments.
- Maintenance history.
- Nearby facility information.
- Alternative route information.

The agent will use analytical data from Snowflake and verified information from external facility and routing services.

Urgent incidents may use a separate fresh-data access path so that the agent does not need to wait for the scheduled Gold transformation workflow.

Operationally sensitive actions require human authorization.

## 9. Deployment Architecture

### 9.1 Local Deployment
- Docker for containerization.
- Docker Compose for local multi-container development.
- Minikube or kind for local Kubernetes deployment.
- Kubernetes manifests for application services.

### 9.2 Cloud Deployment
- AWS ECR for Docker image storage.
- Amazon EKS for Kubernetes orchestration.
- GitHub Actions for CI/CD.
- AWS IAM for access control.
- AWS Secrets Manager for sensitive configuration.
- Amazon CloudWatch for infrastructure and application monitoring.

### 9.3 Kubernetes Components
- Pods
- Deployments
- Services
- ConfigMaps
- Secrets
- Ingress
- Horizontal Pod Autoscaler
- Liveness and Readiness Probes

## 10. Reliability and Data Quality

The platform will incorporate:

- Unique event IDs.
- Idempotent processing.
- Kafka offset management.
- Retry mechanisms.
- Dead-letter event handling.
- Schema validation.
- Incremental data processing.
- Data quality tests.
- Pipeline monitoring.
- Incident audit logs.

## 11. Security Considerations

- Credentials must not be committed to GitHub.
- API access must be authenticated.
- Service permissions must follow least privilege.
- Sensitive information must be protected.
- AI tools must have restricted data access.
- Operational actions must be authorized.
- Incident decisions must be auditable.

## 12. Future Architecture Enhancements

Potential future enhancements include:

- Advanced predictive maintenance models.
- Real-time feature serving.
- Fleet-wide route optimization.
- Multi-agent coordination.
- Integration with physical IoT devices.
- Advanced operational dashboards.
- Automated model monitoring.

## 13. Conclusion

The proposed architecture provides an integrated Data Engineering and Agentic AI platform for predictive cold-chain and fleet maintenance operations.

The architecture separates streaming ingestion, raw storage, distributed processing, analytical modelling, orchestration and AI-driven operational assistance.

This modular design supports incremental development, testing, deployment and future expansion.
