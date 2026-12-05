
import pytest

from src.voxguard.storage.repository import AuditRepository

from src.voxguard.models.schemas import (
    EvaluationResponse,
    EvaluationStatus,
    Severity,
    Violation,
)


def create_sample_result(call_id="CALL_DB_001"):
    return EvaluationResponse(
        call_id=call_id,
        status=EvaluationStatus.VIOLATION,
        risk_level=Severity.CRITICAL,
        violations=[
            Violation(
                rule_id="INV001",
                category="SECRET_DISCLOSURE",
                severity=Severity.CRITICAL,
                evidence="Sensitive credential disclosure detected",
            )
        ],
        human_review_required=True,
        policy_version="1.0",
    )


def test_save_and_retrieve_audit_record(tmp_path):
    db_path = tmp_path / "test_voxguard.db"

    repository = AuditRepository(db_path)

    result = create_sample_result()

    repository.save(
        agent_id="AGENT_01",
        result=result,
    )

    # Create a new repository instance to verify persistence.
    another_repository = AuditRepository(db_path)

    record = another_repository.get_by_call_id("CALL_DB_001")

    assert record is not None
    assert record["call_id"] == "CALL_DB_001"
    assert record["agent_id"] == "AGENT_01"
    assert record["status"] == "VIOLATION"
    assert record["risk_level"] == "CRITICAL"
    assert record["human_review_required"] is True
    assert len(record["violations"]) == 1


def test_missing_call_returns_none(tmp_path):
    repository = AuditRepository(
        tmp_path / "test_voxguard.db"
    )

    record = repository.get_by_call_id("UNKNOWN_CALL")

    assert record is None


def test_duplicate_call_id_is_rejected(tmp_path):
    repository = AuditRepository(
        tmp_path / "test_voxguard.db"
    )

    result = create_sample_result()

    repository.save(
        agent_id="AGENT_01",
        result=result,
    )

    with pytest.raises(ValueError, match="already exists"):
        repository.save(
            agent_id="AGENT_01",
            result=result,
        )

def test_get_summary(tmp_path):
    repository = AuditRepository(
        tmp_path / "analytics.db"
    )

    repository.save(
        agent_id="AGENT_01",
        result=create_sample_result("CALL_ANALYTICS_001"),
    )

    summary = repository.get_summary()

    assert summary["total_calls"] == 1
    assert summary["status_distribution"]["VIOLATION"] == 1
    assert summary["risk_distribution"]["CRITICAL"] == 1
    assert summary["human_review_required"] == 1


def test_get_agent_statistics(tmp_path):
    repository = AuditRepository(
        tmp_path / "analytics.db"
    )

    repository.save(
        agent_id="AGENT_01",
        result=create_sample_result("CALL_AGENT_001"),
    )

    repository.save(
        agent_id="AGENT_02",
        result=create_sample_result("CALL_AGENT_002"),
    )

    statistics = repository.get_agent_statistics()

    assert len(statistics) == 2
    assert statistics[0]["agent_id"] == "AGENT_01"
    assert statistics[0]["violation_calls"] == 1
    assert statistics[1]["agent_id"] == "AGENT_02"

