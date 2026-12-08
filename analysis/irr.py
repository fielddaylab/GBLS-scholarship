"""Reliability statistics for the GBLS reviewer study.

Pure standard library -- no numpy/pandas, so it runs anywhere python3 does.

Implements, for incomplete rating designs (raters do not all rate every item):

  * Krippendorff's alpha  -- nominal, ordinal, interval and set-distance metrics
  * Gwet's AC1            -- chance-corrected agreement that does not collapse
                             under skewed marginals (the paradox that makes
                             alpha useless when ~85% of ratings are one value)
  * ICC(1) / ICC(1,k)     -- one-way random effects, raters nested in targets
  * article-level bootstrap confidence intervals

Why both alpha and AC1: Krippendorff's alpha estimates expected agreement from
the observed marginal distribution, so when one category dominates, expected
agreement approaches observed agreement and alpha collapses toward zero even
when raters almost never disagree.  Gwet's AC1 estimates chance agreement from
the propensity to make a *random* choice instead, which is stable under skew.
For the GBLS summary scores (83% of ratings are 4 or 5) AC1 is the defensible
statistic and alpha is reported only for completeness.

Usage:
    from irr import kripp, ac1, icc1, bootstrap_ci, D_NOMINAL, ordinal_metric
"""

from __future__ import annotations

import itertools
import math
import random
import statistics
from collections import Counter

# --------------------------------------------------------------------------
# distance metrics -- delta(a, b) -> squared distance, delta(a, a) == 0
# --------------------------------------------------------------------------


def D_NOMINAL(a, b):
    """Categories are unordered: any disagreement counts the same."""
    return 0.0 if a == b else 1.0


def D_INTERVAL(a, b):
    """Numeric scores on an equal-interval scale."""
    return (float(a) - float(b)) ** 2


def D_JACCARD(a, b):
    """Set distance for multi-select answers.

    Credits partial overlap: two coders who both picked 'learning_and_literacy'
    but disagreed about a second value are closer than two who share nothing.
    Required for the GBLS taxonomy, where several facets allow multiple values.
    """
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 1.0
    return 1.0 - len(sa & sb) / len(sa | sb)


def ordinal_metric(all_values):
    """Build Krippendorff's ordinal delta from the observed value frequencies.

    The distance between two ranks is the squared sum of the frequencies of the
    categories between them (half-weighting the endpoints), so a 1-vs-2
    disagreement in a sparsely used region of the scale is not treated as
    identical to a 1-vs-2 disagreement in a crowded region.
    """
    freq = Counter(all_values)
    order = sorted(freq)
    index = {v: i for i, v in enumerate(order)}
    counts = [freq[v] for v in order]

    def delta(a, b):
        i, j = index[a], index[b]
        if i > j:
            i, j = j, i
        s = sum(counts[i : j + 1]) - (counts[i] + counts[j]) / 2.0
        return s * s

    return delta


# --------------------------------------------------------------------------
# Krippendorff's alpha
# --------------------------------------------------------------------------


def kripp(units, delta):
    """Krippendorff's alpha for an incomplete design.

    units: iterable of per-item rating lists, e.g. [[4, 5], [3, 3, 4], ...].
           Items rated by fewer than two raters carry no information about
           agreement and are dropped.
    delta: a distance function from this module.

    Returns (alpha, n_units_used, n_ratings_used).
    """
    used = [list(u) for u in units if len(u) >= 2]
    if not used:
        return float("nan"), 0, 0

    n_ratings = sum(len(u) for u in used)

    # observed disagreement: within-item pairwise, weighted 1/(m_u - 1) so that
    # heavily rated items do not dominate
    observed = 0.0
    for u in used:
        pairwise = sum(delta(a, b) for a, b in itertools.permutations(u, 2))
        observed += pairwise / (len(u) - 1)
    observed /= n_ratings

    # expected disagreement: all pairs across the pooled marginal distribution
    pool = [v for u in used for v in u]
    expected = sum(delta(a, b) for a, b in itertools.permutations(pool, 2))
    expected /= n_ratings * (n_ratings - 1)

    alpha = 1.0 - observed / expected if expected else float("nan")
    return alpha, len(used), n_ratings


# --------------------------------------------------------------------------
# Gwet's AC1
# --------------------------------------------------------------------------


def ac1(units, categories):
    """Gwet's AC1 for an incomplete nominal design.

    Returns (ac1, percent_agreement, chance_agreement, n_units_used).
    """
    used = [list(u) for u in units if len(u) >= 2]
    if not used:
        return float("nan"), float("nan"), float("nan"), 0

    n = len(used)
    q = len(categories)
    if q < 2:
        return float("nan"), float("nan"), float("nan"), n

    # observed percent agreement, averaged over items
    pa = 0.0
    for u in used:
        r = len(u)
        counts = Counter(u)
        pa += sum(c * (c - 1) for c in counts.values()) / (r * (r - 1))
    pa /= n

    # chance agreement from category propensities
    pi = {
        k: statistics.mean([sum(1 for v in u if v == k) / len(u) for u in used])
        for k in categories
    }
    pe = sum(p * (1.0 - p) for p in pi.values()) / (q - 1)

    coefficient = (pa - pe) / (1.0 - pe) if pe < 1 else float("nan")
    return coefficient, pa, pe, n


# --------------------------------------------------------------------------
# intraclass correlation, one-way random effects
# --------------------------------------------------------------------------


def icc1(units):
    """ICC(1) and ICC(1,k) for raters nested within targets.

    ICC(1)   = reliability of a single rating.
    ICC(1,k) = reliability of the mean of k ratings, at the observed mean k.

    Returns a dict; ICC(1) can be negative when within-item variance exceeds
    between-item variance, which is itself the finding worth reporting.
    """
    used = [[float(v) for v in u] for u in units if len(u) >= 2]
    k = len(used)
    n_total = sum(len(u) for u in used)
    if k < 2 or n_total == k:
        return {"icc1": float("nan"), "icc1k": float("nan"), "n_units": k}

    grand = sum(v for u in used for v in u) / n_total
    ms_between = sum(len(u) * (statistics.mean(u) - grand) ** 2 for u in used) / (k - 1)
    ms_within = sum(
        (v - statistics.mean(u)) ** 2 for u in used for v in u
    ) / (n_total - k)
    k_bar = statistics.mean([len(u) for u in used])

    denom = ms_between + (k_bar - 1) * ms_within
    return {
        "icc1": (ms_between - ms_within) / denom if denom else float("nan"),
        "icc1k": (ms_between - ms_within) / ms_between if ms_between else float("nan"),
        "k_bar": k_bar,
        "ms_between": ms_between,
        "ms_within": ms_within,
        "n_units": k,
        "n_ratings": n_total,
    }


def variance_split(units):
    """Share of total variance that is between-item rather than within-item.

    A value near 0.5 means half the variation in a score is the rater, not the
    thing being rated.
    """
    used = [[float(v) for v in u] for u in units if len(u) >= 2]
    flat = [v for u in used for v in u]
    if not flat:
        return float("nan")
    grand = statistics.mean(flat)
    within = sum((v - statistics.mean(u)) ** 2 for u in used for v in u) / len(flat)
    between = sum(len(u) * (statistics.mean(u) - grand) ** 2 for u in used) / len(flat)
    total = between + within
    return between / total if total else float("nan")


# --------------------------------------------------------------------------
# bootstrap
# --------------------------------------------------------------------------


def bootstrap_ci(units, estimator, n_boot=2000, seed=7, alpha_level=0.05):
    """Percentile CI by resampling whole items (articles), not single ratings.

    Resampling items preserves the within-item rating dependence, which
    resampling ratings would destroy.
    """
    units = [list(u) for u in units if len(u) >= 2]
    if len(units) < 3:
        return float("nan"), float("nan")

    rnd = random.Random(seed)
    estimates = []
    for _ in range(n_boot):
        sample = [units[rnd.randrange(len(units))] for _ in range(len(units))]
        try:
            value = estimator(sample)
        except (ZeroDivisionError, ValueError, statistics.StatisticsError):
            continue
        if value is not None and not math.isnan(value):
            estimates.append(value)

    if len(estimates) < 50:
        return float("nan"), float("nan")

    estimates.sort()
    lo = estimates[int((alpha_level / 2) * len(estimates))]
    hi = estimates[min(len(estimates) - 1, int((1 - alpha_level / 2) * len(estimates)))]
    return lo, hi


# --------------------------------------------------------------------------
# significance testing by permutation
# --------------------------------------------------------------------------


def permutation_diff_test(group_a, group_b, n_perm=20000, seed=3):
    """Two-sided permutation test on a difference of means.

    Used instead of a t-test because the 1-5 ratings are ordinal, bounded and
    heavily skewed, so normality does not hold at these sample sizes.
    """
    a, b = [float(v) for v in group_a], [float(v) for v in group_b]
    if not a or not b:
        return float("nan"), float("nan")

    observed = statistics.mean(a) - statistics.mean(b)
    pool = a + b
    rnd = random.Random(seed)
    extreme = 0
    for _ in range(n_perm):
        rnd.shuffle(pool)
        diff = statistics.mean(pool[: len(a)]) - statistics.mean(pool[len(a) :])
        if abs(diff) >= abs(observed):
            extreme += 1
    return observed, (extreme + 1) / (n_perm + 1)


def permutation_subset_test(subset, population, n_perm=20000, seed=11):
    """Two-sided test of whether a subset's mean departs from its population."""
    subset = [float(v) for v in subset]
    population = [float(v) for v in population]
    if not subset or len(population) <= len(subset):
        return float("nan"), float("nan")

    observed = statistics.mean(subset)
    rnd = random.Random(seed)
    at_or_below = 0
    for _ in range(n_perm):
        if statistics.mean(rnd.sample(population, len(subset))) <= observed:
            at_or_below += 1
    p_low = (at_or_below + 1) / (n_perm + 1)
    p_high = (n_perm - at_or_below + 1) / (n_perm + 1)
    return observed, min(1.0, 2 * min(p_low, p_high))


def spearman_brown_raters_needed(icc_single, target):
    """How many raters per item are needed to reach a target reliability."""
    if icc_single <= 0 or target >= 1:
        return float("inf")
    return target * (1 - icc_single) / (icc_single * (1 - target))


def pearson(xs, ys):
    mx, my = statistics.mean(xs), statistics.mean(ys)
    num = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    den = math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys))
    return num / den if den else float("nan")
