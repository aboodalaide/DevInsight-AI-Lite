from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devinsight_api.security import (
    create_access_token, decode_access_token, hash_password, verify_password,
)


def test_password_hash_is_salted_and_verifiable():
    first = hash_password("A-long-test-password-123")
    second = hash_password("A-long-test-password-123")
    assert first != second
    assert verify_password("A-long-test-password-123", first)
    assert not verify_password("incorrect-password", first)


def test_signed_access_token_round_trip_and_tamper_detection():
    token = create_access_token("reporter.one", "Reporter")
    payload = decode_access_token(token)
    assert payload["sub"] == "reporter.one"
    assert payload["role"] == "Reporter"
    header, payload, signature = token.split(".")
    changed_signature = ("A" if signature[0] != "A" else "B") + signature[1:]
    tampered = header + "." + payload + "." + changed_signature
    try:
        decode_access_token(tampered)
    except ValueError:
        pass
    else:
        raise AssertionError("Tampered token should be rejected.")
