# Data Dictionary --- Predictive Cold-Chain & Fleet Maintenance Agent

**Document:** Phase 1.4 --- Data Dictionary\
**Status:** Initial design\
**Version:** 1.0

## 1. Purpose

This document defines the canonical fields, data types, meanings, units,
and validation rules for the data used by the Predictive Cold-Chain &
Fleet Maintenance Agent.

The dictionary is a logical contract for the IoT simulator, Kafka
events, Bronze archive, Silver processing, Snowflake analytical models,
APIs, and Agentic AI workflows. Physical types may be adjusted to the
capabilities of each storage system, but field meaning and units should
remain consistent.

## 2. Data conventions

-   Timestamps use ISO 8601 in UTC, for example `2026-12-08T10:30:00Z`.
-   Identifiers are strings and are stable across pipeline stages.
-   Temperatures are represented in degrees Celsius (`°C`).
-   Tire pressure is represented in kilopascals (`kPa`) in the canonical
    schema. If a sensor source reports PSI, convert it at ingestion and
    retain the original source unit in ingestion metadata where needed.
-   Latitude and longitude use decimal degrees (WGS 84).
-   Distances are represented in kilometres (`km`) unless an API
    explicitly requires another unit.
-   Missing measurements are null, not zero.
-   Event timestamps describe when the measurement occurred; ingestion
    timestamps describe when the platform received it.
-   Enumerated values should be validated against the values listed
    here. Unknown values should be retained in raw storage and flagged
    during processing rather than silently rewritten.

## 3. IoT telemetry event

**Logical event name:** `vehicle_telemetry`\
**Suggested Kafka topic:** `vehicle.telemetry`

  ---------------------------------------------------------------------------------------------------
  Field                    Type                      Required Unit / format Description and
                                                                            validation
  ------------------------ ------------- -------------------- ------------- -------------------------
  `event_id`               string                         Yes UUID or       Unique identifier for
                                                              stable unique this telemetry event;
                                                              ID            used for deduplication
                                                                            and idempotency.

  `vehicle_id`             string                         Yes Identifier    Stable fleet vehicle
                                                                            identifier; must
                                                                            reference a known vehicle
                                                                            or be flagged as an
                                                                            unknown reference.

  `event_timestamp`        timestamp                      Yes UTC ISO 8601  Time the measurement was
                                                                            produced; must be
                                                                            parseable and checked for
                                                                            unreasonable future
                                                                            timestamps.

  `ingestion_timestamp`    timestamp       Platform-generated UTC ISO 8601  Time the ingestion
                                                                            service received the
                                                                            event.

  `engine_temp_c`          decimal                         No °C            Engine temperature
                                                                            measurement; null is
                                                                            allowed when unavailable.

  `tire_pressure_kpa`      decimal                         No kPa           Tire pressure measurement
                                                                            for the monitored tire or
                                                                            sensor position.

  `refrigeration_temp_c`   decimal                         No °C            Temperature measured in
                                                                            the refrigerated cargo
                                                                            compartment.

  `target_temp_c`          decimal                         No °C            Configured target
                                                                            temperature for the
                                                                            current cargo/load.

  `compressor_status`      string                          No Enum          Suggested values:
                                                                            `RUNNING`, `DEGRADED`,
                                                                            `STOPPED`, `UNKNOWN`.

  `latitude`               decimal                         No WGS 84        Latitude; valid range -90
                                                              decimal       to 90.
                                                              degrees       

  `longitude`              decimal                         No WGS 84        Longitude; valid range
                                                              decimal       -180 to 180.
                                                              degrees       

  `speed_kph`              decimal                         No km/h          Vehicle speed; must not
                                                                            be negative.

  `odometer_km`            decimal                         No km            Cumulative odometer
                                                                            reading; must not be
                                                                            negative and should not
                                                                            unexpectedly decrease.

  `sensor_id`              string                          No Identifier    Source sensor identifier.

  `schema_version`         string                         Yes Version       Version of the event
                                                              string        contract, e.g. `1.0`.

  `source`                 string                         Yes Source label  Originating
                                                                            simulator/device/source
                                                                            identifier.
  ---------------------------------------------------------------------------------------------------

### 3.1 Example event

``` json
{
  "event_id": "EVT_10001",
  "vehicle_id": "TRUCK_001",
  "event_timestamp": "2026-12-08T10:30:00Z",
  "engine_temp_c": 105.0,
  "tire_pressure_kpa": 165.5,
  "refrigeration_temp_c": -12.0,
  "target_temp_c": -18.0,
  "compressor_status": "DEGRADED",
  "latitude": 22.5726,
  "longitude": 88.3639,
  "speed_kph": 54.0,
  "odometer_km": 125430.5,
  "sensor_id": "SENSOR_TRUCK_001_A",
  "schema_version": "1.0",
  "source": "iot_simulator"
}
```

The values above are illustrative examples, not operational safety
thresholds. Actual thresholds must be configured for the vehicle,
sensor, and cargo profile.

## 4. Vehicle master data

**Logical entity:** `vehicle`

  ---------------------------------------------------------------------------------------------
  Field                     Type                          Required Description / validation
  ------------------------- ---------------- --------------------- ----------------------------
  `vehicle_id`              string                             Yes Primary business identifier;
                                                                   unique and stable.

  `registration_number`     string                             Yes Vehicle registration
                                                                   identifier; apply
                                                                   appropriate uniqueness and
                                                                   access controls.

  `vehicle_type`            string                             Yes Vehicle class,
                                                                   e.g. `REFRIGERATED_TRUCK`.

  `manufacturer`            string                              No Vehicle manufacturer.

  `model`                   string                              No Vehicle model.

  `manufacture_year`        integer                             No Four-digit year; validate
                                                                   plausible range.

  `capacity_kg`             decimal                             No Maximum cargo capacity in
                                                                   kilograms; positive when
                                                                   provided.

  `refrigeration_unit_id`   string                              No Identifier of installed
                                                                   refrigeration unit.

  `status`                  string                             Yes Suggested values: `ACTIVE`,
                                                                   `IN_MAINTENANCE`,
                                                                   `INACTIVE`, `RETIRED`.

  `created_at`              timestamp                          Yes UTC record creation time.

  `updated_at`              timestamp                          Yes UTC last update time.
  ---------------------------------------------------------------------------------------------

## 5. Cargo and temperature policy

**Logical entity:** `cargo_load`

  ----------------------------------------------------------------------------------------
  Field                    Type                          Required Description / validation
  ------------------------ ---------------- --------------------- ------------------------
  `cargo_id`               string                             Yes Unique cargo/load
                                                                  identifier.

  `vehicle_id`             string                             Yes Vehicle carrying the
                                                                  load.

  `cargo_type`             string                             Yes Cargo category,
                                                                  e.g. `PHARMACEUTICAL`,
                                                                  `FROZEN_FOOD`, `DAIRY`.

  `cargo_description`      string                              No Human-readable
                                                                  description; avoid
                                                                  sensitive commercial
                                                                  details unless needed.

  `target_temp_c`          decimal                            Yes Target cargo temperature
                                                                  in °C.

  `min_allowed_temp_c`     decimal                            Yes Lower policy boundary in
                                                                  °C.

  `max_allowed_temp_c`     decimal                            Yes Upper policy boundary in
                                                                  °C; must be greater than
                                                                  or equal to minimum.

  `loaded_at`              timestamp                          Yes UTC loading time.

  `expected_delivery_at`   timestamp                           No Expected delivery time
                                                                  in UTC.

  `delivered_at`           timestamp                           No Actual delivery time in
                                                                  UTC.

  `status`                 string                             Yes Suggested values:
                                                                  `PLANNED`, `IN_TRANSIT`,
                                                                  `DELIVERED`,
                                                                  `CANCELLED`.
  ----------------------------------------------------------------------------------------

Temperature boundaries are cargo-policy inputs, not universal constants.
They must be configured from an approved cargo specification. The
platform must not infer certified storage limits.

## 6. Vehicle health assessment

**Logical entity:** `vehicle_health_assessment`

  ---------------------------------------------------------------------------------
  Field                    Type                          Required Description /
                                                                  validation
  ------------------------ ---------------- --------------------- -----------------
  `assessment_id`          string                             Yes Unique assessment
                                                                  identifier.

  `vehicle_id`             string                             Yes Assessed vehicle.

  `assessment_timestamp`   timestamp                          Yes UTC time
                                                                  assessment was
                                                                  produced.

  `health_score`           decimal                            Yes Normalized score
                                                                  on a documented
                                                                  0--100 scale;
                                                                  scoring method
                                                                  and version must
                                                                  be recorded.

  `failure_risk`           decimal                             No Model-estimated
                                                                  risk from 0 to 1,
                                                                  if a calibrated
                                                                  model is
                                                                  available.

  `risk_level`             string                             Yes Suggested values:
                                                                  `LOW`, `MEDIUM`,
                                                                  `HIGH`,
                                                                  `CRITICAL`,
                                                                  `UNKNOWN`.

  `contributing_signals`   array/object                        No Explainable
                                                                  signals used in
                                                                  assessment.

  `model_name`             string                              No Model identifier.

  `model_version`          string                              No Model version
                                                                  used.

  `feature_window_start`   timestamp                           No Start of
                                                                  telemetry window
                                                                  used.

  `feature_window_end`     timestamp                           No End of telemetry
                                                                  window used.
  ---------------------------------------------------------------------------------

A health score is an application-defined indicator, not a certified
mechanical diagnosis. Unknown or insufficient data must be represented
explicitly.

## 7. Cargo exposure and risk assessment

**Logical entity:** `cargo_risk_assessment`

  -----------------------------------------------------------------------------------------
  Field                         Type                          Required Description /
                                                                       validation
  ----------------------------- ---------------- --------------------- --------------------
  `cargo_risk_id`               string                             Yes Unique assessment
                                                                       identifier.

  `cargo_id`                    string                             Yes Cargo load assessed.

  `vehicle_id`                  string                             Yes Vehicle carrying the
                                                                       cargo.

  `assessment_timestamp`        timestamp                          Yes UTC assessment time.

  `observed_temp_c`             decimal                             No Observed compartment
                                                                       temperature.

  `target_temp_c`               decimal                            Yes Target temperature
                                                                       from cargo
                                                                       policy/load.

  `deviation_c`                 decimal                             No Observed minus
                                                                       target temperature.

  `exposure_duration_seconds`   integer                             No Calculated time
                                                                       outside configured
                                                                       limits;
                                                                       non-negative.

  `risk_level`                  string                             Yes Suggested values:
                                                                       `LOW`, `MEDIUM`,
                                                                       `HIGH`, `CRITICAL`,
                                                                       `UNKNOWN`.

  `policy_id`                   string                              No Cargo temperature
                                                                       policy applied.

  `assessment_method_version`   string                              No Version of
                                                                       calculation/model.
  -----------------------------------------------------------------------------------------

Risk must consider both temperature deviation and exposure duration
according to a documented, configurable policy. A single reading outside
a limit should not automatically be treated as confirmed cargo damage.

## 8. Maintenance records and incidents

### 8.1 Maintenance record

**Logical entity:** `maintenance_record`

  ----------------------------------------------------------------------------
  Field                Type                          Required Description /
                                                              validation
  -------------------- ---------------- --------------------- ----------------
  `maintenance_id`     string                             Yes Unique
                                                              maintenance
                                                              record
                                                              identifier.

  `vehicle_id`         string                             Yes Vehicle
                                                              receiving
                                                              maintenance.

  `incident_id`        string                              No Related
                                                              incident, if
                                                              applicable.

  `maintenance_type`   string                             Yes Type of
                                                              maintenance or
                                                              inspection.

  `description`        string                              No Work
                                                              description.

  `scheduled_at`       timestamp                           No Scheduled time
                                                              in UTC.

  `completed_at`       timestamp                           No Completion time
                                                              in UTC.

  `status`             string                             Yes Suggested
                                                              values:
                                                              `RECOMMENDED`,
                                                              `SCHEDULED`,
                                                              `IN_PROGRESS`,
                                                              `COMPLETED`,
                                                              `CANCELLED`.

  `facility_id`        string                              No Facility
                                                              performing work.
  ----------------------------------------------------------------------------

### 8.2 Fleet incident

**Logical entity:** `fleet_incident`

  -------------------------------------------------------------------------------------
  Field               Type                          Required Description / validation
  ------------------- ---------------- --------------------- --------------------------
  `incident_id`       string                             Yes Unique incident
                                                             identifier.

  `vehicle_id`        string                             Yes Vehicle associated with
                                                             incident.

  `cargo_id`          string                              No Associated cargo load, if
                                                             any.

  `incident_type`     string                             Yes E.g. `ENGINE_ANOMALY`,
                                                             `TIRE_PRESSURE_ANOMALY`,
                                                             `REFRIGERATION_ANOMALY`,
                                                             `TEMPERATURE_EXCURSION`.

  `severity`          string                             Yes Suggested values: `LOW`,
                                                             `MEDIUM`, `HIGH`,
                                                             `CRITICAL`, `UNKNOWN`.

  `detected_at`       timestamp                          Yes UTC detection time.

  `status`            string                             Yes Suggested values: `OPEN`,
                                                             `ACKNOWLEDGED`,
                                                             `IN_REVIEW`, `RESOLVED`,
                                                             `CLOSED`.

  `description`       string                              No Evidence-based incident
                                                             summary.

  `source_event_id`   string                              No Telemetry event that
                                                             triggered detection.
  -------------------------------------------------------------------------------------

## 9. Facility and route information

**Logical entity:** `facility`

  ------------------------------------------------------------------------------------
  Field                     Type                          Required Description /
                                                                   validation
  ------------------------- ---------------- --------------------- -------------------
  `facility_id`             string                             Yes Unique facility
                                                                   identifier.

  `facility_name`           string                             Yes Facility name.

  `facility_type`           string                             Yes E.g.
                                                                   `REPAIR_DEPOT`,
                                                                   `COLD_STORAGE`,
                                                                   `SERVICE_CENTER`.

  `latitude`                decimal                            Yes WGS 84 latitude,
                                                                   -90 to 90.

  `longitude`               decimal                            Yes WGS 84 longitude,
                                                                   -180 to 180.

  `address`                 string                              No Verified address.

  `supports_vehicle_type`   array                               No Vehicle types
                                                                   supported.

  `supports_cargo_type`     array                               No Cargo types
                                                                   supported, where
                                                                   relevant.

  `operating_status`        string                              No E.g. `OPEN`,
                                                                   `CLOSED`,
                                                                   `UNKNOWN`; must be
                                                                   based on verified
                                                                   source data.

  `source_name`             string                              No Source/provider of
                                                                   facility data.

  `last_verified_at`        timestamp                           No UTC time facility
                                                                   data was last
                                                                   verified.
  ------------------------------------------------------------------------------------

**Logical entity:** `route_recommendation`

  -----------------------------------------------------------------------------------------
  Field                          Type                          Required Description /
                                                                        validation
  ------------------------------ ---------------- --------------------- -------------------
  `route_recommendation_id`      string                             Yes Unique
                                                                        recommendation
                                                                        identifier.

  `incident_id`                  string                              No Related incident.

  `vehicle_id`                   string                             Yes Vehicle for which
                                                                        route was
                                                                        considered.

  `origin_latitude` /            decimal                            Yes Origin coordinates.
  `origin_longitude`                                                    

  `destination_facility_id`      string                              No Suggested
                                                                        destination
                                                                        facility.

  `route_provider`               string                              No Routing
                                                                        provider/source.

  `distance_km`                  decimal                             No Provider-returned
                                                                        route distance.

  `estimated_duration_seconds`   integer                             No Provider-returned
                                                                        duration.

  `generated_at`                 timestamp                          Yes UTC recommendation
                                                                        time.

  `recommendation_status`        string                             Yes Suggested values:
                                                                        `PROPOSED`,
                                                                        `APPROVED`,
                                                                        `REJECTED`,
                                                                        `EXPIRED`.
  -----------------------------------------------------------------------------------------

Route distance and duration must come from a routing service or verified
source, not be invented by the language model.

## 10. Agent recommendation and human approval

### 10.1 Agent recommendation

**Logical entity:** `agent_recommendation`

  --------------------------------------------------------------------------------------------
  Field                      Type                          Required Description / validation
  -------------------------- ---------------- --------------------- --------------------------
  `recommendation_id`        string                             Yes Unique recommendation
                                                                    identifier.

  `incident_id`              string                              No Related incident.

  `vehicle_id`               string                             Yes Vehicle in context.

  `recommendation_type`      string                             Yes E.g. `INSPECT_VEHICLE`,
                                                                    `VISIT_REPAIR_FACILITY`,
                                                                    `ALTERNATE_ROUTE`.

  `recommendation_text`      string                             Yes Human-readable
                                                                    recommendation grounded in
                                                                    retrieved evidence.

  `evidence_references`      array/object                       Yes IDs of events,
                                                                    assessments, facility
                                                                    results or provider
                                                                    responses used.

  `agent_workflow_version`   string                              No LangGraph workflow
                                                                    version.

  `created_at`               timestamp                          Yes UTC creation time.

  `status`                   string                             Yes Suggested values:
                                                                    `PENDING_APPROVAL`,
                                                                    `APPROVED`, `REJECTED`,
                                                                    `EXPIRED`.
  --------------------------------------------------------------------------------------------

### 10.2 Human approval

**Logical entity:** `human_approval`

  -----------------------------------------------------------------------------
  Field                 Type                          Required Description /
                                                               validation
  --------------------- ---------------- --------------------- ----------------
  `approval_id`         string                             Yes Unique approval
                                                               record
                                                               identifier.

  `recommendation_id`   string                             Yes Recommendation
                                                               being reviewed.

  `reviewer_id`         string                             Yes Authenticated
                                                               human reviewer
                                                               identifier.

  `decision`            string                             Yes `APPROVED` or
                                                               `REJECTED`.

  `comments`            string                              No Reviewer
                                                               comments.

  `decided_at`          timestamp                          Yes UTC decision
                                                               time.
  -----------------------------------------------------------------------------

Approval records must be auditable. The agent may propose actions but
must not independently perform operationally sensitive actions such as
rerouting a live vehicle.

## 11. Data quality and validation rules

1.  Every telemetry event must have a unique `event_id`, `vehicle_id`,
    `event_timestamp`, `schema_version`, and `source`.
2.  Duplicate events must be detected using `event_id`; processing
    should be idempotent.
3.  Missing sensor values must remain null and be accompanied by quality
    flags where appropriate.
4.  Latitude and longitude must be range-checked.
5.  Numeric readings must be checked for parseability, plausible
    configured ranges, and sensor-specific validity. Do not silently
    discard raw values.
6.  Event time and ingestion time must be stored separately.
7.  Unknown vehicle, cargo, and facility references must be flagged for
    investigation.
8.  Cargo risk must use the applicable cargo policy and exposure
    duration, not a universal temperature threshold.
9.  Model outputs must include model/version metadata and must
    distinguish `UNKNOWN` from `LOW` risk.
10. Facility and route recommendations must retain source/provider
    references and verification timestamps where available.
11. Agent recommendations must retain evidence references and human
    approval outcomes.
12. Schema changes must be versioned and backward compatibility
    considered.

## 12. Data lifecycle and platform mapping

  ---------------------------------------------------------------------------------------
  Data domain       Ingestion / source   Bronze         Silver           Gold / serving
  ----------------- -------------------- -------------- ---------------- ----------------
  Vehicle telemetry IoT simulator →      Raw event      Validated,       Analytical
                    Kafka                archive in S3  deduplicated and telemetry facts
                                                        enriched         and aggregates
                                                        telemetry in     in Snowflake
                                                        Delta Lake       

  Vehicle master    Seed/configuration   Raw source     Standardized     `dim_vehicle`
                    or fleet source      snapshot,      vehicle          
                                         where          dimension        
                                         applicable                      

  Cargo loads and   Seed/configuration   Raw source     Standardized     Cargo dimensions
  policies          or cargo source      snapshot,      cargo and policy and exposure
                                         where          records          facts
                                         applicable                      

  Health            PySpark/model        Raw output     Versioned        Vehicle health
  assessments       outputs              archive where  assessment       facts and
                                         required       records          latest-health
                                                                         model

  Incidents         Streaming detection  Raw incident   Standardized     Incident facts
                    / processing         events         incident records and operational
                                                                         metrics

  Facilities and    Verified external    Provider       Normalized       Facility and
  routes            providers            response       facility and     recommendation
                                         archive where  route records    serving models
                                         appropriate                     

  Agent             LangGraph / FastAPI  Audit/event    Structured       Operational
  recommendations                        archive where  recommendation   reporting
  and approvals                          appropriate    and approval     models, subject
                                                        records          to access policy
  ---------------------------------------------------------------------------------------

The exact physical persistence location for operational records and
audit events will be finalized in the database design and technical
design. Snowflake Gold is the analytical serving layer; it is not
automatically the transactional system of record for every API write.

## 13. Naming conventions

-   Use `snake_case` for field and table names.
-   Use suffixes for units, e.g. `_temp_c`, `_pressure_kpa`,
    `_distance_km`.
-   Use `_id` for identifiers and `_at` for timestamps.
-   Use explicit booleans (`is_...`, `has_...`) where appropriate.
-   Version event schemas using `schema_version`.
-   Avoid ambiguous fields such as `temperature`, `value`, or `time`
    when a more specific name is available.

## 14. Open design decisions

The following should be confirmed before implementation:

-   Final canonical tire-pressure unit and sensor-position model.
-   Whether telemetry records contain one tire measurement or an array
    of per-tire measurements.
-   Operational database choice and ownership of vehicle, cargo,
    incident, recommendation and approval writes.
-   Exact cargo-policy source and approval process.
-   Health score calculation and model calibration.
-   Facility data provider and routing provider.
-   Kafka topic partition keys, retention and dead-letter strategy
    (covered in the Kafka design document).
-   Retention, privacy and access-control policies for location and
    driver-related data.
