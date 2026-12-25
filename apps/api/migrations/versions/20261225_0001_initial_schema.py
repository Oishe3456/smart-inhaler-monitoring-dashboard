"""initial schema

Revision ID: 0001
Revises: none
"""

from uuid import uuid4

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


# Reference limits. INITIAL values are starting points, not clinically validated.
# DEMO_PLACEHOLDER values exist only to exercise the demo scenarios (docs/DATA_CONTRACTS.md).
REFERENCE_THRESHOLDS = [
    ("TEMPERATURE", 15.0, 30.0, "degC", "INITIAL"),
    ("HUMIDITY", 20.0, 60.0, "percent", "INITIAL"),
    ("PM25", None, 35.0, "ug_m3", "DEMO_PLACEHOLDER"),
    ("RISK_SCORE", None, 0.7, "score", "DEMO_PLACEHOLDER"),
]


def upgrade() -> None:
    op.execute(sa.schema.CreateSequence(sa.Sequence("session_code_seq")))
    op.execute(sa.schema.CreateSequence(sa.Sequence("alert_code_seq")))
    op.create_table(
        "data_sources",
        sa.Column("code", sa.String(length=64), nullable=False),
        sa.Column(
            "type",
            sa.Enum(
                "DEMO",
                "ESP32",
                "ML_MODEL",
                "CV",
                "AIRFLOW",
                name="type",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "domain",
            sa.Enum(
                "RISK",
                "ENVIRONMENT",
                "AIRFLOW",
                "TECHNIQUE",
                name="domain",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("version", sa.String(length=64), nullable=False),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("is_verified", sa.Boolean(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "data_mode <> 'REAL' OR is_verified",
            name=op.f("ck_data_sources_real_requires_verified"),
        ),
        sa.CheckConstraint(
            "type <> 'DEMO' OR data_mode = 'SIMULATED'",
            name=op.f("ck_data_sources_demo_is_simulated"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_data_sources")),
        sa.UniqueConstraint("code", name=op.f("uq_data_sources_code")),
    )
    op.create_table(
        "patients",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("display_name", sa.String(length=120), nullable=False),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_patients")),
        sa.UniqueConstraint("code", name=op.f("uq_patients_code")),
    )
    op.create_table(
        "thresholds",
        sa.Column(
            "metric",
            sa.Enum(
                "TEMPERATURE",
                "HUMIDITY",
                "PM25",
                "PM10",
                "NO2",
                "SO2",
                "CO",
                "AQI",
                "RISK_SCORE",
                name="metric",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("min_value", sa.Double(), nullable=True),
        sa.Column("max_value", sa.Double(), nullable=True),
        sa.Column("unit", sa.String(length=16), nullable=False),
        sa.Column(
            "origin",
            sa.Enum(
                "INITIAL",
                "DEMO_PLACEHOLDER",
                "APPROVED",
                name="origin",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("version", sa.Integer(), nullable=False),
        sa.Column("active", sa.Boolean(), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint("min_value < max_value", name=op.f("ck_thresholds_min_below_max")),
        sa.CheckConstraint(
            "min_value IS NOT NULL OR max_value IS NOT NULL", name=op.f("ck_thresholds_has_a_bound")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_thresholds")),
    )
    op.create_index(
        "uq_thresholds_active_metric_origin",
        "thresholds",
        ["metric", "origin"],
        unique=True,
        postgresql_where=sa.text("active"),
    )
    op.create_table(
        "device_status",
        sa.Column("data_source_id", sa.Uuid(), nullable=False),
        sa.Column(
            "state",
            sa.Enum(
                "ONLINE",
                "OFFLINE",
                "UNKNOWN",
                name="state",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("last_seen_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["data_source_id"],
            ["data_sources.id"],
            name=op.f("fk_device_status_data_source_id_data_sources"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_device_status")),
        sa.UniqueConstraint("data_source_id", name=op.f("uq_device_status_data_source_id")),
    )
    op.create_table(
        "sessions",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("patient_id", sa.Uuid(), nullable=False),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("scenario_key", sa.String(length=64), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "ended_at IS NULL OR ended_at >= started_at", name=op.f("ck_sessions_ends_after_start")
        ),
        sa.ForeignKeyConstraint(
            ["patient_id"], ["patients.id"], name=op.f("fk_sessions_patient_id_patients")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_sessions")),
        sa.UniqueConstraint("code", name=op.f("uq_sessions_code")),
    )
    op.create_index(
        "ix_sessions_patient_id_started_at",
        "sessions",
        ["patient_id", sa.literal_column("started_at DESC")],
        unique=False,
    )
    op.create_table(
        "airflow_readings",
        sa.Column("peak_flow_l_s", sa.Double(), nullable=False),
        sa.Column("duration_s", sa.Double(), nullable=False),
        sa.Column("inhaled_volume_l", sa.Double(), nullable=False),
        sa.Column(
            "samples", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=False
        ),
        sa.Column(
            "rating",
            sa.Enum(
                "GOOD",
                "MODERATE",
                "POOR",
                name="rating",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=True,
        ),
        sa.Column("classification_method", sa.String(length=64), nullable=True),
        sa.Column("classification_version", sa.String(length=64), nullable=True),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("data_source_id", sa.Uuid(), nullable=False),
        sa.Column("source_version", sa.String(length=64), nullable=False),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "validation_status",
            sa.Enum(
                "UNVALIDATED",
                "VALIDATED",
                "SUSPECT",
                name="validation_status",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("measured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "peak_flow_l_s >= 0 AND duration_s >= 0 AND inhaled_volume_l >= 0",
            name=op.f("ck_airflow_readings_values_not_negative"),
        ),
        sa.ForeignKeyConstraint(
            ["data_source_id"],
            ["data_sources.id"],
            name=op.f("fk_airflow_readings_data_source_id_data_sources"),
        ),
        sa.ForeignKeyConstraint(
            ["session_id"], ["sessions.id"], name=op.f("fk_airflow_readings_session_id_sessions")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_airflow_readings")),
        sa.UniqueConstraint(
            "session_id",
            "data_source_id",
            "measured_at",
            name=op.f("uq_airflow_readings_session_id_data_source_id_measured_at"),
        ),
    )
    op.create_table(
        "alerts",
        sa.Column("code", sa.String(length=32), nullable=False),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column(
            "type",
            sa.Enum(
                "RISK",
                "ENVIRONMENT",
                "AIRFLOW",
                "TECHNIQUE",
                name="type",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "source",
            sa.Enum(
                "ESP32",
                "ML",
                "CV",
                "AIRFLOW",
                name="source",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "severity",
            sa.Enum(
                "INFO",
                "WARNING",
                "CRITICAL",
                name="severity",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("rule_id", sa.String(length=16), nullable=False),
        sa.Column(
            "metric",
            sa.Enum(
                "TEMPERATURE",
                "HUMIDITY",
                "PM25",
                "PM10",
                "NO2",
                "SO2",
                "CO",
                "AQI",
                name="metric",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=True,
        ),
        sa.Column(
            "evidence", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=False
        ),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("triggered_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["session_id"], ["sessions.id"], name=op.f("fk_alerts_session_id_sessions")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_alerts")),
        sa.UniqueConstraint("code", name=op.f("uq_alerts_code")),
    )
    op.create_index(
        "ix_alerts_session_id_triggered_at",
        "alerts",
        ["session_id", sa.literal_column("triggered_at DESC")],
        unique=False,
    )
    op.create_index(
        "uq_alerts_open_episode",
        "alerts",
        ["session_id", "type", "metric"],
        unique=True,
        postgresql_where=sa.text("resolved_at IS NULL"),
        postgresql_nulls_not_distinct=True,
    )
    op.create_table(
        "environment_readings",
        sa.Column(
            "metric",
            sa.Enum(
                "TEMPERATURE",
                "HUMIDITY",
                "PM25",
                "PM10",
                "NO2",
                "SO2",
                "CO",
                "AQI",
                name="metric",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("value", sa.Double(), nullable=False),
        sa.Column("unit", sa.String(length=16), nullable=False),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("data_source_id", sa.Uuid(), nullable=False),
        sa.Column("source_version", sa.String(length=64), nullable=False),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "validation_status",
            sa.Enum(
                "UNVALIDATED",
                "VALIDATED",
                "SUSPECT",
                name="validation_status",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("measured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["data_source_id"],
            ["data_sources.id"],
            name=op.f("fk_environment_readings_data_source_id_data_sources"),
        ),
        sa.ForeignKeyConstraint(
            ["session_id"],
            ["sessions.id"],
            name=op.f("fk_environment_readings_session_id_sessions"),
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_environment_readings")),
        sa.UniqueConstraint(
            "session_id",
            "data_source_id",
            "metric",
            "measured_at",
            name="uq_environment_readings_key",
        ),
    )
    op.create_index(
        op.f("ix_environment_readings_session_id_metric_measured_at"),
        "environment_readings",
        ["session_id", "metric", "measured_at"],
        unique=False,
    )
    op.create_table(
        "risk_predictions",
        sa.Column(
            "risk_level",
            sa.Enum(
                "LOW",
                "MEDIUM",
                "HIGH",
                name="risk_level",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "prediction",
            sa.Enum(
                "LOW_RISK",
                "MEDIUM_RISK",
                "HIGH_RISK",
                name="prediction",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("risk_score", sa.Double(), nullable=True),
        sa.Column("confidence", sa.Double(), nullable=False),
        sa.Column("model_name", sa.String(length=120), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=False),
        sa.Column(
            "explanation_kind",
            sa.Enum(
                "ILLUSTRATIVE",
                "SHAP",
                name="explanation_kind",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "top_factors",
            postgresql.JSONB(none_as_null=True, astext_type=sa.Text()),
            nullable=False,
        ),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("data_source_id", sa.Uuid(), nullable=False),
        sa.Column("source_version", sa.String(length=64), nullable=False),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "validation_status",
            sa.Enum(
                "UNVALIDATED",
                "VALIDATED",
                "SUSPECT",
                name="validation_status",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("measured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "confidence BETWEEN 0 AND 1", name=op.f("ck_risk_predictions_confidence_range")
        ),
        sa.CheckConstraint(
            "risk_score BETWEEN 0 AND 1", name=op.f("ck_risk_predictions_risk_score_range")
        ),
        sa.ForeignKeyConstraint(
            ["data_source_id"],
            ["data_sources.id"],
            name=op.f("fk_risk_predictions_data_source_id_data_sources"),
        ),
        sa.ForeignKeyConstraint(
            ["session_id"], ["sessions.id"], name=op.f("fk_risk_predictions_session_id_sessions")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_risk_predictions")),
        sa.UniqueConstraint(
            "session_id",
            "data_source_id",
            "measured_at",
            name=op.f("uq_risk_predictions_session_id_data_source_id_measured_at"),
        ),
    )
    op.create_index(
        "ix_risk_predictions_session_id_measured_at",
        "risk_predictions",
        ["session_id", sa.literal_column("measured_at DESC")],
        unique=False,
    )
    op.create_table(
        "technique_results",
        sa.Column(
            "result",
            sa.Enum(
                "CORRECT",
                "WRONG_MOUTH_POSITION",
                "WRONG_INHALER_POSITION",
                "UNABLE_TO_DETERMINE",
                name="result",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("confidence", sa.Double(), nullable=True),
        sa.Column("distance", sa.Double(), nullable=True),
        sa.Column("distance_unit", sa.String(length=16), nullable=True),
        sa.Column("angle_deg", sa.Double(), nullable=True),
        sa.Column("posture", sa.String(length=64), nullable=True),
        sa.Column("score", sa.Double(), nullable=True),
        sa.Column("score_max", sa.Double(), nullable=True),
        sa.Column(
            "frame", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=True
        ),
        sa.Column(
            "detections", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=False
        ),
        sa.Column(
            "landmarks", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=False
        ),
        sa.Column(
            "issues", postgresql.JSONB(none_as_null=True, astext_type=sa.Text()), nullable=False
        ),
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("data_source_id", sa.Uuid(), nullable=False),
        sa.Column("source_version", sa.String(length=64), nullable=False),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "validation_status",
            sa.Enum(
                "UNVALIDATED",
                "VALIDATED",
                "SUSPECT",
                name="validation_status",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("measured_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.CheckConstraint(
            "confidence BETWEEN 0 AND 1", name=op.f("ck_technique_results_confidence_range")
        ),
        sa.ForeignKeyConstraint(
            ["data_source_id"],
            ["data_sources.id"],
            name=op.f("fk_technique_results_data_source_id_data_sources"),
        ),
        sa.ForeignKeyConstraint(
            ["session_id"], ["sessions.id"], name=op.f("fk_technique_results_session_id_sessions")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_technique_results")),
        sa.UniqueConstraint(
            "session_id",
            "data_source_id",
            "measured_at",
            name=op.f("uq_technique_results_session_id_data_source_id_measured_at"),
        ),
    )
    op.create_index(
        "ix_technique_results_session_id_measured_at",
        "technique_results",
        ["session_id", sa.literal_column("measured_at DESC")],
        unique=False,
    )
    op.create_table(
        "buzzer_events",
        sa.Column("session_id", sa.Uuid(), nullable=False),
        sa.Column("alert_id", sa.Uuid(), nullable=True),
        sa.Column(
            "state",
            sa.Enum(
                "ON", "OFF", name="state", native_enum=False, create_constraint=True, length=40
            ),
            nullable=False,
        ),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("sensor", sa.String(length=64), nullable=True),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["alert_id"], ["alerts.id"], name=op.f("fk_buzzer_events_alert_id_alerts")
        ),
        sa.ForeignKeyConstraint(
            ["session_id"], ["sessions.id"], name=op.f("fk_buzzer_events_session_id_sessions")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_buzzer_events")),
    )
    op.create_index(
        "ix_buzzer_events_session_id_occurred_at",
        "buzzer_events",
        ["session_id", sa.literal_column("occurred_at DESC")],
        unique=False,
    )
    op.create_table(
        "notification_events",
        sa.Column("alert_id", sa.Uuid(), nullable=False),
        sa.Column("channel", sa.String(length=32), nullable=False),
        sa.Column(
            "delivery_status",
            sa.Enum(
                "PENDING",
                "SENT",
                "FAILED",
                name="delivery_status",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column(
            "data_mode",
            sa.Enum(
                "SIMULATED",
                "REAL",
                name="data_mode",
                native_enum=False,
                create_constraint=True,
                length=40,
            ),
            nullable=False,
        ),
        sa.Column("attempted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error", sa.Text(), nullable=True),
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(
            ["alert_id"], ["alerts.id"], name=op.f("fk_notification_events_alert_id_alerts")
        ),
        sa.PrimaryKeyConstraint("id", name=op.f("pk_notification_events")),
    )
    op.create_index(
        op.f("ix_notification_events_alert_id"), "notification_events", ["alert_id"], unique=False
    )
    op.create_index(
        op.f("ix_notification_events_delivery_status"),
        "notification_events",
        ["delivery_status"],
        unique=False,
    )

    thresholds = sa.table(
        "thresholds",
        *(sa.column(name) for name in ("metric", "min_value", "max_value", "unit", "origin")),
        sa.column("id", sa.Uuid()),
        sa.column("version", sa.Integer()),
        sa.column("active", sa.Boolean()),
    )
    op.bulk_insert(
        thresholds,
        [
            {
                "id": uuid4(),
                "metric": metric,
                "min_value": low,
                "max_value": high,
                "unit": unit,
                "origin": origin,
                "version": 1,
                "active": True,
            }
            for metric, low, high, unit, origin in REFERENCE_THRESHOLDS
        ],
    )


def downgrade() -> None:
    op.drop_index(op.f("ix_notification_events_delivery_status"), table_name="notification_events")
    op.drop_index(op.f("ix_notification_events_alert_id"), table_name="notification_events")
    op.drop_table("notification_events")
    op.drop_index("ix_buzzer_events_session_id_occurred_at", table_name="buzzer_events")
    op.drop_table("buzzer_events")
    op.drop_index("ix_technique_results_session_id_measured_at", table_name="technique_results")
    op.drop_table("technique_results")
    op.drop_index("ix_risk_predictions_session_id_measured_at", table_name="risk_predictions")
    op.drop_table("risk_predictions")
    op.drop_index(
        op.f("ix_environment_readings_session_id_metric_measured_at"),
        table_name="environment_readings",
    )
    op.drop_table("environment_readings")
    op.drop_index(
        "uq_alerts_open_episode",
        table_name="alerts",
        postgresql_where=sa.text("resolved_at IS NULL"),
        postgresql_nulls_not_distinct=True,
    )
    op.drop_index("ix_alerts_session_id_triggered_at", table_name="alerts")
    op.drop_table("alerts")
    op.drop_table("airflow_readings")
    op.drop_index("ix_sessions_patient_id_started_at", table_name="sessions")
    op.drop_table("sessions")
    op.drop_table("device_status")
    op.drop_index(
        "uq_thresholds_active_metric_origin",
        table_name="thresholds",
        postgresql_where=sa.text("active"),
    )
    op.drop_table("thresholds")
    op.drop_table("patients")
    op.drop_table("data_sources")
    op.execute(sa.schema.DropSequence(sa.Sequence("alert_code_seq")))
    op.execute(sa.schema.DropSequence(sa.Sequence("session_code_seq")))
