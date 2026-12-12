"""Inter-rater agreement for human annotations."""
import math
import warnings

from sklearn.metrics import cohen_kappa_score


def cohen_kappa_by_review(labels_a, labels_b):
    """Cohen's kappa between two annotators.

    labels_a and labels_b map review_id -> label. Only reviews labelled by
    both annotators are compared, and each review is paired with itself, so
    the order in which annotations were stored does not matter.

    Returns None when fewer than two reviews are shared. When both annotators
    used a single, identical label for every review, kappa is undefined; this
    returns 1.0 in that case, since they agree on everything.
    """
    shared = sorted(set(labels_a) & set(labels_b))
    if len(shared) < 2:
        return None

    a = [labels_a[r] for r in shared]
    b = [labels_b[r] for r in shared]

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        kappa = cohen_kappa_score(a, b)

    if math.isnan(kappa):
        return 1.0 if a == b else None
    return round(float(kappa), 4)
