import numpy as np


def parse_coefficients(text: str) -> list[float]:
    """공백 또는 쉼표로 구분된 계수 문자열을 float 리스트로 변환."""
    text = text.replace(",", " ")
    tokens = text.split()
    if not tokens:
        raise ValueError("계수를 입력하세요.")
    try:
        return [float(t) for t in tokens]
    except ValueError:
        raise ValueError(f"숫자가 아닌 값이 포함되어 있습니다: '{text}'")


def validate_tf(num: list[float], den: list[float]) -> None:
    if len(den) == 0:
        raise ValueError("분모 계수가 비어 있습니다.")
    if den[0] == 0:
        raise ValueError("분모 최고차 계수는 0이 될 수 없습니다.")
    if len(num) == 0:
        raise ValueError("분자 계수가 비어 있습니다.")


def compute_poles_zeros(num: list[float], den: list[float]):
    poles = np.roots(den)
    zeros = np.roots(num) if len(num) > 1 else np.array([])
    return poles, zeros


def stability_label(poles) -> str:
    real_parts = poles.real
    if np.all(real_parts < 0):
        return "Stable"
    elif np.any(real_parts > 0):
        return "Unstable"
    else:
        return "Marginally Stable"
