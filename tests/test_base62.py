import pytest

from url_shortener.base62 import decode, encode


def test_encode_zero():
    assert encode(0) == "0"


def test_encode_decode_round_trip():
    for n in [1, 61, 62, 63, 1000, 123456789]:
        assert decode(encode(n)) == n


def test_encode_is_shorter_than_decimal_for_large_numbers():
    assert len(encode(1_000_000_000)) < len(str(1_000_000_000))


def test_encode_rejects_negative():
    with pytest.raises(ValueError):
        encode(-1)


def test_decode_rejects_invalid_character():
    with pytest.raises(ValueError):
        decode("abc!")
