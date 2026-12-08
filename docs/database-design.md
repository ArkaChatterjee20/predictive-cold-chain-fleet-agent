# Database Design --- Predictive Cold-Chain & Fleet Maintenance Agent

**Document:** Phase 1.4 --- Database Design\
**Status:** Initial logical design\
**Version:** 1.0

## 1. Purpose

This document defines the logical persistence model for fleet
operations, telemetry processing, analytical reporting, and Agentic AI
recommendations.

The design separates high-volume streaming telemetry, analytical data,
and transactional operational records. It avoids treating one database
as the storage solution for every workload.

## 2. Architecture and storage responsibilities

  -----------------------------------------------------------------------
  Store / service         Responsibility          Data ownership
  ----------------------- ----------------------- -----------------------
  Apache Kafka            Durable short-term      In-flight telemetry and
                          event streaming and     event streams
                          decoupling              

  AWS S3 Bronze           Immutable/raw           Original telemetry and
                          replayable archive      selected source
                                                  snapshots

  Delta Lake Silver on    Cleaned, deduplicated,  Curated event and
  Databricks              validated and enriched  feature data
                          datasets                

  Snowflake               Analytical warehouse    Gold dimensions, facts,
                          and serving             aggregates and dbt
                                                  models

  Operational relational  Transactional           Vehicles, cargo
  database                application records and loads/policies,
                          API writes              incidents, maintenance,
                                                  recommendations and
                                                  approvals

  External                Verified geospatial and Provider-owned source
  facility/routing        route information       data; selected
  providers                                       responses may be cached
                                                  with provenance
  -----------------------------------------------------------------------

**Important:** Snowflake Gold is the analytical serving layer. It should
not automatically be used as the transactional system of record for
every FastAPI write. The operational relational database is a separate
logical component. Its exact engine and hosting choice remain an
implementation decision.

## 3. Logical entity relationship model

The following ER model describes the proposed operational entities. It
is a logical design; physical SQL types and constraints will be
finalized during implementation.

``` mermaid
erDiagram
    VEHICLE ||--o{ CARGO_LOAD : carries
    VEHICLE ||--o{ MAINTENANCE_RECORD : receives
    VEHICLE ||--o{ FLEET_INCIDENT : has
    CARGO_LOAD ||--o{ FLEET_INCIDENT : associated_with
    FLEET_INCIDENT ||--o{ MAINTENANCE_RECORD : may_trigger
    FACILITY ||--o{ MAINTENANCE_RECORD : performs
    FLEET_INCIDENT ||--o{ AGENT_RECOMMENDATION : informs
    VEHICLE ||--o{ AGENT_RECOMMENDATION : subject_of
    AGENT_RECOMMENDATION ||--o{ HUMAN_APPROVAL : reviewed_by
    FACILITY ||--o{ ROUTE_RECOMMENDATION : destination_for
    FLEET_INCIDENT ||--o{ ROUTE_RECOMMENDATION : may_require
    VEHICLE ||--o{ ROUTE_RECOMMENDATION : considered_for
```

Telemetry and analytical assessment data are intentionally represented
separately from this operational ER model because they are high-volume
event/analytical datasets.

## 4. Operational relational entities

### 4.1 `vehicles`

  Column                    Suggested type             Constraints
  ------------------------- -------------------------- --------------------
  `vehicle_id`              VARCHAR(64)                Primary key
  `registration_number`     VARCHAR(32)                Unique, not null
  `vehicle_type`            VARCHAR(64)                Not null
  `manufacturer`            VARCHAR(100)               Nullable
  `model`                   VARCHAR(100)               Nullable
  `manufacture_year`        SMALLINT                   Nullable
  `capacity_kg`             NUMERIC(12,2)              Nullable, positive
  `refrigeration_unit_id`   VARCHAR(64)                Nullable
  `status`                  VARCHAR(32)                Not null
  `created_at`              TIMESTAMP WITH TIME ZONE   Not null
  `updated_at`              TIMESTAMP WITH TIME ZONE   Not null

### 4.2 `cargo_loads`

  Column                   Suggested type             Constraints
  ------------------------ -------------------------- -------------------------------------
  `cargo_id`               VARCHAR(64)                Primary key
  `vehicle_id`             VARCHAR(64)                Foreign key → `vehicles.vehicle_id`
  `cargo_type`             VARCHAR(64)                Not null
  `cargo_description`      TEXT                       Nullable
  `target_temp_c`          NUMERIC(6,2)               Not null
  `min_allowed_temp_c`     NUMERIC(6,2)               Not null
  `max_allowed_temp_c`     NUMERIC(6,2)               Not null
  `loaded_at`              TIMESTAMP WITH TIME ZONE   Not null
  `expected_delivery_at`   TIMESTAMP WITH TIME ZONE   Nullable
  `delivered_at`           TIMESTAMP WITH TIME ZONE   Nullable
  `status`                 VARCHAR(32)                Not null

Check constraint: `min_allowed_temp_c <= max_allowed_temp_c`.

### 4.3 `facilities`

  Column                     Suggested type             Constraints
  -------------------------- -------------------------- -----------------------------
  `facility_id`              VARCHAR(64)                Primary key
  `facility_name`            VARCHAR(200)               Not null
  `facility_type`            VARCHAR(64)                Not null
  `latitude`                 NUMERIC(9,6)               Nullable; range -90 to 90
  `longitude`                NUMERIC(9,6)               Nullable; range -180 to 180
  `address`                  TEXT                       Nullable
  `supports_vehicle_types`   JSON / JSONB               Nullable
  `supports_cargo_types`     JSON / JSONB               Nullable
  `operating_status`         VARCHAR(32)                Nullable
  `source_name`              VARCHAR(100)               Nullable
  `last_verified_at`         TIMESTAMP WITH TIME ZONE   Nullable
  `created_at`               TIMESTAMP WITH TIME ZONE   Not null
  `updated_at`               TIMESTAMP WITH TIME ZONE   Not null

Facility availability and compatibility must be based on verified
provider or facility data. Unknown values must remain unknown, not be
assumed available.

### 4.4 `fleet_incidents`

  -------------------------------------------------------------------------
  Column                  Suggested type          Constraints
  ----------------------- ----------------------- -------------------------
  `incident_id`           VARCHAR(64)             Primary key

  `vehicle_id`            VARCHAR(64)             Foreign key →
                                                  `vehicles.vehicle_id`,
                                                  not null

  `cargo_id`              VARCHAR(64)             Foreign key →
                                                  `cargo_loads.cargo_id`,
                                                  nullable

  `incident_type`         VARCHAR(64)             Not null

  `severity`              VARCHAR(32)             Not null

  `detected_at`           TIMESTAMP WITH TIME     Not null
                          ZONE                    

  `status`                VARCHAR(32)             Not null

  `description`           TEXT                    Nullable

  `source_event_id`       VARCHAR(128)            Nullable; reference to
                                                  event identity, not
                                                  necessarily an FK

  `created_at`            TIMESTAMP WITH TIME     Not null
                          ZONE                    

  `updated_at`            TIMESTAMP WITH TIME     Not null
                          ZONE                    
  -------------------------------------------------------------------------

Recommended index: `(vehicle_id, detected_at DESC)` and
`(status, severity)`.

### 4.5 `maintenance_records`

  --------------------------------------------------------------------------------
  Column                  Suggested type          Constraints
  ----------------------- ----------------------- --------------------------------
  `maintenance_id`        VARCHAR(64)             Primary key

  `vehicle_id`            VARCHAR(64)             Foreign key →
                                                  `vehicles.vehicle_id`, not null

  `incident_id`           VARCHAR(64)             Foreign key →
                                                  `fleet_incidents.incident_id`,
                                                  nullable

  `facility_id`           VARCHAR(64)             Foreign key →
                                                  `facilities.facility_id`,
                                                  nullable

  `maintenance_type`      VARCHAR(64)             Not null

  `description`           TEXT                    Nullable

  `scheduled_at`          TIMESTAMP WITH TIME     Nullable
                          ZONE                    

  `completed_at`          TIMESTAMP WITH TIME     Nullable
                          ZONE                    

  `status`                VARCHAR(32)             Not null

  `created_at`            TIMESTAMP WITH TIME     Not null
                          ZONE                    

  `updated_at`            TIMESTAMP WITH TIME     Not null
                          ZONE                    
  --------------------------------------------------------------------------------

### 4.6 `agent_recommendations`

  -----------------------------------------------------------------------------------
  Column                     Suggested type          Constraints
  -------------------------- ----------------------- --------------------------------
  `recommendation_id`        VARCHAR(64)             Primary key

  `incident_id`              VARCHAR(64)             Foreign key →
                                                     `fleet_incidents.incident_id`,
                                                     nullable

  `vehicle_id`               VARCHAR(64)             Foreign key →
                                                     `vehicles.vehicle_id`, not null

  `recommendation_type`      VARCHAR(64)             Not null

  `recommendation_text`      TEXT                    Not null

  `evidence_references`      JSON / JSONB            Not null

  `agent_workflow_version`   VARCHAR(64)             Nullable

  `status`                   VARCHAR(32)             Not null

  `created_at`               TIMESTAMP WITH TIME     Not null
                             ZONE                    

  `expires_at`               TIMESTAMP WITH TIME     Nullable
                             ZONE                    
  -----------------------------------------------------------------------------------

Recommended index: `(vehicle_id, created_at DESC)` and
`(status, created_at)`.

### 4.7 `human_approvals`

  --------------------------------------------------------------------------------------------
  Column                  Suggested type          Constraints
  ----------------------- ----------------------- --------------------------------------------
  `approval_id`           VARCHAR(64)             Primary key

  `recommendation_id`     VARCHAR(64)             Foreign key →
                                                  `agent_recommendations.recommendation_id`,
                                                  not null

  `reviewer_id`           VARCHAR(128)            Not null; authenticated user identity

  `decision`              VARCHAR(16)             Not null; `APPROVED` or `REJECTED`

  `comments`              TEXT                    Nullable

  `decided_at`            TIMESTAMP WITH TIME     Not null
                          ZONE                    
  --------------------------------------------------------------------------------------------

Approvals are append-only audit records. If a decision must be changed,
create a new approval record or an explicit superseding event rather
than silently overwriting the prior decision.

### 4.8 `route_recommendations`

  ---------------------------------------------------------------------------------------
  Column                         Suggested type          Constraints
  ------------------------------ ----------------------- --------------------------------
  `route_recommendation_id`      VARCHAR(64)             Primary key

  `incident_id`                  VARCHAR(64)             Foreign key →
                                                         `fleet_incidents.incident_id`,
                                                         nullable

  `vehicle_id`                   VARCHAR(64)             Foreign key →
                                                         `vehicles.vehicle_id`, not null

  `destination_facility_id`      VARCHAR(64)             Foreign key →
                                                         `facilities.facility_id`,
                                                         nullable

  `origin_latitude`              NUMERIC(9,6)            Nullable; range -90 to 90

  `origin_longitude`             NUMERIC(9,6)            Nullable; range -180 to 180

  `route_provider`               VARCHAR(100)            Nullable

  `distance_km`                  NUMERIC(10,2)           Nullable, non-negative

  `estimated_duration_seconds`   BIGINT                  Nullable, non-negative

  `recommendation_status`        VARCHAR(32)             Not null

  `generated_at`                 TIMESTAMP WITH TIME     Not null
                                 ZONE                    

  `provider_reference`           VARCHAR(256)            Nullable
  ---------------------------------------------------------------------------------------

Route metrics must be sourced from a routing provider. The AI agent may
explain returned route options but must not fabricate distance,
duration, road conditions, or facility availability.

## 5. Streaming and analytical data models

These datasets are not required to be stored as row-by-row operational
tables in the transactional database.

### 5.1 Kafka event

-   Topic: `vehicle.telemetry`
-   Key: `vehicle_id` (recommended to preserve per-vehicle ordering
    within a partition)
-   Value: versioned JSON or Avro/Protobuf event contract
-   Required event identity: `event_id`
-   Consumer responsibilities: validation, idempotency, raw archival,
    incident signal generation and dead-letter handling

Topic partition count, replication, retention, schema registry choice
and dead-letter topic are defined in the Kafka design document.

### 5.2 S3 Bronze

Suggested logical path:

``` text
s3://<bucket>/bronze/vehicle_telemetry/
    event_date=YYYY-MM-DD/
    hour=HH/
```

Store original event payloads and ingestion metadata. Use a suitable
file format and compaction strategy for downstream processing. Raw
records should remain replayable subject to retention and privacy
policy.

### 5.3 Delta Lake Silver

Suggested logical tables:

-   `silver_vehicle_telemetry`
-   `silver_vehicle_latest_state`
-   `silver_vehicle_health_features`
-   `silver_cargo_temperature_exposure`
-   `silver_fleet_incidents`
-   `silver_facilities`
-   `silver_route_observations`

Silver processing performs schema validation, type normalization,
deduplication, quality flagging, enrichment and feature calculation.
Preserve source event identity and event time.

### 5.4 Snowflake Gold

Suggested dbt-managed models:

**Dimensions** - `dim_vehicle` - `dim_cargo` - `dim_facility` -
`dim_date`

**Facts** - `fct_vehicle_telemetry` - `fct_vehicle_health_assessment` -
`fct_cargo_risk_assessment` - `fct_fleet_incident` - `fct_maintenance` -
`fct_route_recommendation`

**Serving / aggregate models** - `mart_fleet_vehicle_health` -
`mart_cargo_risk` - `mart_maintenance_overview` -
`mart_fleet_incident_summary`

Gold models should be optimized for analytical queries and read-oriented
agent context. Operational writes and approval transactions remain in
the operational database.

## 6. Data ownership and write paths

  -----------------------------------------------------------------------
  Operation               System of record /      Downstream flow
                          write target            
  ----------------------- ----------------------- -----------------------
  Receive telemetry       Kafka                   S3 Bronze → Silver →
                                                  Snowflake Gold

  Register/update vehicle Operational relational  CDC or
                          database                scheduled/incremental
                                                  replication to
                                                  analytics, if
                                                  implemented

  Create/update cargo     Operational relational  Replicate curated cargo
  load                    database                data to analytics

  Detect streaming        Incident processing     Silver/Gold analytical
  anomaly                 service; publish        models
                          incident event and      
                          persist operational     
                          incident                

  Produce health          Processing/model        Snowflake Gold
  assessment              service; retain         
                          versioned output in     
                          curated analytical      
                          storage; persist        
                          operational summary if  
                          required by API         

  Create agent            Operational relational  Audit stream and
  recommendation          database                analytical reporting

  Record human approval   Operational relational  Audit stream and
                          database                analytical reporting

  Discover facility /     External provider       Optional curated
  route                   response; cache         analytics
                          selected response with  
                          source and verification 
                          metadata as appropriate 
  -----------------------------------------------------------------------

The final mechanism for synchronizing operational records into
Silver/Gold (CDC, event-driven replication, or scheduled extraction) is
an implementation decision.

## 7. Keys, constraints and indexes

-   Use stable business IDs or generated UUIDs for primary keys.
-   Enforce foreign keys for operational relationships where records are
    owned by the same transactional database.
-   Do not create a relational foreign key from an operational database
    to a Kafka event, S3 object or Snowflake row; store the source event
    ID or analytical reference instead.
-   Enforce uniqueness for vehicle registration where the business rules
    require it.
-   Index foreign-key columns used in joins and frequently filtered
    status/time fields.
-   For time-based operational queries, consider composite indexes such
    as `(vehicle_id, detected_at)` and `(vehicle_id, created_at)`.
-   For geospatial proximity queries, consider a spatial index and a
    database/provider with suitable geospatial support if facility
    lookup is hosted locally.
-   Partition high-volume analytical telemetry by event date/time where
    supported and justified by query patterns.
-   Avoid premature partitioning of small operational tables.

## 8. Transaction and consistency considerations

-   Operational updates such as approvals and incident status changes
    require transactional consistency.
-   Telemetry ingestion and analytics use at-least-once delivery with
    idempotent processing rather than assuming exactly-once end-to-end
    delivery.
-   Deduplicate telemetry by `event_id`.
-   Preserve both event time and ingestion time to support late-arriving
    events.
-   Use incremental/merge processing in Silver and Gold with stable
    keys.
-   Keep agent recommendation creation separate from approval and
    execution.
-   A human approval is an auditable decision; approval does not itself
    prove that an external operational action succeeded.

## 9. Security and access control

-   Keep credentials out of source control and container images.
-   Use least-privilege identities for applications, pipeline jobs and
    CI/CD.
-   Restrict access to precise vehicle location and reviewer identity
    data.
-   Separate read access for analytical agent context from write access
    to operational records.
-   Require authenticated and authorized users for approval endpoints.
-   Record who made a decision, when it was made, and which
    recommendation was reviewed.
-   Encrypt data in transit and at rest using platform-supported
    controls.
-   Apply retention and deletion policies to location and operational
    data.

## 10. Kubernetes and deployment considerations

Kubernetes is the application deployment/orchestration layer; it is not
the database layer.

-   FastAPI, LangGraph workers and supporting application services may
    run as Kubernetes Deployments.
-   Use Kubernetes Secrets or an external secrets integration for
    runtime secret references; do not store plaintext secrets in Git.
-   Use ConfigMaps for non-sensitive configuration.
-   Use readiness and liveness probes for application health.
-   Use persistent storage only for workloads that genuinely require it;
    prefer managed data services for production persistence.
-   Do not deploy Snowflake, S3 or Databricks inside the application
    cluster.
-   Amazon EKS is the planned cloud Kubernetes target; local development
    may use kind or Minikube.

## 11. Open decisions before implementation

1.  Select the operational relational database engine and hosting model.
2.  Decide whether operational data is PostgreSQL or another relational
    platform.
3.  Decide whether telemetry per tire is represented as separate events,
    a nested collection, or one sensor-specific event per measurement.
4.  Select the event serialization format and schema evolution strategy.
5.  Define the Kafka partitioning, retention, retry and dead-letter
    design.
6.  Define S3 object format, compression, partitioning and retention.
7.  Define the operational-to-analytical synchronization mechanism.
8.  Define cargo policy ownership and versioning.
9.  Define the health score and failure-risk model contracts.
10. Select facility and routing data providers and their provenance
    requirements.
11. Define role-based access, audit retention and location-data privacy
    requirements.

## 12. Implementation sequence

1.  Finalize canonical telemetry schema and event version.
2.  Select the operational database and implement migrations for
    operational entities.
3.  Implement vehicle and cargo seed data.
4.  Implement the IoT simulator and Kafka event contract.
5.  Archive raw events to S3 Bronze.
6.  Build Silver transformations and data quality checks.
7.  Build Snowflake Gold models with dbt tests.
8.  Implement API read/write paths against the appropriate systems.
9.  Implement LangGraph tools with read/write boundaries and human
    approval.
10. Add integration tests for event idempotency, operational
    transactions and analytical consistency.
