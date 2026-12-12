from agreement import cohen_kappa_by_review

FR = "Privacy-related feature request"
BUG = "Privacy-related bug report"
IRR = "Privacy-irrelevant"


def test_known_value():
    # Po = 0.75; Pe = 0.5*0.25 + 0.5*0.75 = 0.5; kappa = (0.75-0.5)/(1-0.5) = 0.5
    a = {1: FR, 2: FR, 3: BUG, 4: BUG}
    b = {1: FR, 2: BUG, 3: BUG, 4: BUG}
    assert cohen_kappa_by_review(a, b) == 0.5


def test_pairs_by_review_not_by_storage_order():
    # Same labels as above, but annotator B's dict was built in another order.
    a = {1: FR, 2: FR, 3: BUG, 4: BUG}
    b = {4: BUG, 3: BUG, 2: BUG, 1: FR}
    assert cohen_kappa_by_review(a, b) == 0.5


def test_perfect_agreement_three_classes():
    a = {1: FR, 2: BUG, 3: IRR, 4: IRR}
    assert cohen_kappa_by_review(a, dict(a)) == 1.0


def test_only_shared_reviews_are_compared():
    a = {1: FR, 2: BUG, 3: IRR}
    b = {1: FR, 2: BUG, 99: FR}
    assert cohen_kappa_by_review(a, b) == 1.0


def test_single_label_everywhere_is_full_agreement():
    a = {1: IRR, 2: IRR, 3: IRR}
    assert cohen_kappa_by_review(a, dict(a)) == 1.0


def test_too_few_shared_reviews():
    assert cohen_kappa_by_review({1: FR}, {1: FR}) is None
    assert cohen_kappa_by_review({}, {}) is None
