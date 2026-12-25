from app.export_contracts import CONTRACTS_DIR, build_documents, outdated_files


def test_committed_contracts_match_the_code() -> None:
    assert outdated_files(CONTRACTS_DIR, write=False) == []


def test_error_envelope_is_documented_instead_of_the_framework_default() -> None:
    schemas = build_documents()["openapi.json"]["components"]["schemas"]
    assert "ErrorResponse" in schemas
    assert "HTTPValidationError" not in schemas
