"""Codificacao base62 (0-9, a-z, A-Z): converte o id numerico interno de
uma URL encurtada no codigo curto que aparece no link."""
from __future__ import annotations

_ALPHABET = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"
_BASE = len(_ALPHABET)
_INDEX = {char: i for i, char in enumerate(_ALPHABET)}


def encode(number: int) -> str:
    if number < 0:
        raise ValueError("numero deve ser nao-negativo")
    if number == 0:
        return _ALPHABET[0]
    digits = []
    while number > 0:
        number, remainder = divmod(number, _BASE)
        digits.append(_ALPHABET[remainder])
    return "".join(reversed(digits))


def decode(code: str) -> int:
    number = 0
    for char in code:
        if char not in _INDEX:
            raise ValueError(f"caractere invalido para base62: '{char}'")
        number = number * _BASE + _INDEX[char]
    return number
