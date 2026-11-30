"""Scoring arithmetic for the PIT replay (Worker B).

Faithful reimplementation of ``forecast_book.score()`` / ``rps()`` from
``~/workspace/stocks-page/forecast_book.py``.  That module is NOT imported at
runtime (its path is outside the build root); the arithmetic is copied here:

- bucket via cross-multiplied thresholds: ``thresholds = [spot * cut for cut
  in cutsPct]`` and ``bucket = bisect_right(thresholds, (close - spot) * 100)``
  using :class:`decimal.Decimal` values built with ``Decimal(str(value))``.
  A price landing exactly on a cut therefore falls in the UPPER bucket.
- five-bucket RPS: mean over the first four cumulative probabilities of
  ``(cum - int(i >= bucket)) ** 2``.
- Brier: ``(pUp - up) ** 2`` with ``up = int(close > spot)``.
- interval80: ``(hi - lo) + 10 * max(lo - close, close - hi, 0)``.
- covered: ``lo <= close <= hi``.

Prices may be given in any consistent unit (dollars or integer micro-USD);
the arithmetic is unit-invariant because thresholds are cross-multiplied.
"""
from bisect import bisect_right
from decimal import Decimal
from fractions import Fraction

BUCKETS = ("Tail-down", "Bear", "Base", "Bull", "Tail-up")
DEFAULT_CUTS_PCT = (-6, -2, 2, 6)


def _num(value, label="value"):
    """Mirror forecast_book.number(): Decimal(str(value)), finite only."""
    if isinstance(value, Decimal):
        result = value
    elif isinstance(value, Fraction):
        result = Decimal(value.numerator) / Decimal(value.denominator)
    elif type(value) in (float, int, str):
        result = Decimal(str(value))
    else:
        raise ValueError(f"{label} must be a finite JSON number")
    if not result.is_finite():
        raise ValueError(f"{label} must be a finite JSON number")
    return result


def _vector(values, length, label):
    if not isinstance(values, (list, tuple)) or len(values) != length:
        raise ValueError(f"{label} requires {length} numbers")
    return [_num(v, label) for v in values]


def distribution(values):
    probs = _vector(values, 5, "probabilities")
    if min(probs) < 0 or sum(probs) != 1:
        raise ValueError("five nonnegative probabilities must sum to one")
    return probs


def rps(probabilities, bucket):
    """Ranked probability score over the first four cumulative masses."""
    cumulative = Decimal(0)
    penalties = []
    for i, p in enumerate(distribution(probabilities)[:-1]):
        cumulative += p
        penalties.append((cumulative - int(i >= bucket)) ** 2)
    return float(sum(penalties) / 4)


def bucket_index(spot, close, cuts_pct=DEFAULT_CUTS_PCT):
    """Bucket index for a close, via cross-multiplied thresholds.

    Exactly the forecast_book rule: a close landing precisely on a cut is
    assigned to the upper bucket (bisect_right semantics).
    """
    spot_d = _num(spot, "spot")
    price_d = _num(close, "close")
    thresholds = [spot_d * n for n in _vector(cuts_pct, 4, "cutsPct")]
    return bisect_right(thresholds, (price_d - spot_d) * 100)


def bucket_index_from_return(ret, cuts_pct=DEFAULT_CUTS_PCT):
    """Bucket index from a return (Fraction/Decimal/float), on-cut -> upper."""
    if not isinstance(ret, Fraction):
        ret = Fraction(_num(ret, "return"))
    cuts = [Fraction(_num(c, "cut")) / 100 for c in cuts_pct]
    return bisect_right(cuts, ret)


def score(spot, cuts_pct, probabilities, p_up, band80, close):
    """Reimplementation of forecast_book.score(edition, leg, close).

    Returns the same keys/values: bucket (name), up, brier (Decimal),
    rps (float), covered (bool), interval80 (float).
    """
    spot_d = _num(spot, "spot")
    price_d = _num(close, "close")
    bucket = bucket_index(spot_d, price_d, cuts_pct)
    up = int(price_d > spot_d)
    lo, hi = _vector(band80, 2, "band80")
    p_up_d = _num(p_up, "pUp")
    return dict(
        bucket=BUCKETS[bucket],
        bucket_index=bucket,
        up=up,
        brier=(p_up_d - up) ** 2,
        rps=rps(probabilities, bucket),
        covered=lo <= price_d <= hi,
        interval80=float(hi - lo + 10 * max(lo - price_d, price_d - hi, 0)),
    )


# Alias matching the forecast_book name for drop-in comparison in tests.
score_forecast = score
