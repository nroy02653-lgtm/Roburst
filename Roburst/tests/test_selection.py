import random
import pytest
from src.algorithms.sort_select import sort_select
from src.algorithms.randomized_select import randomized_select
from src.algorithms.median_of_medians import median_of_medians_select

SELECT_ALGORITHMS = [
    ("Sort-Select", lambda d, k: sort_select(d, k)),
    ("Randomized-Select", lambda d, k: randomized_select(d, k, seed=42)),
    ("Median-of-Medians", lambda d, k: median_of_medians_select(d, k)),
]


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_empty_dataset(name, algo):
    with pytest.raises(ValueError, match="Cannot select from an empty dataset"):
        algo([], 1)


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_invalid_k(name, algo):
    data = [1.0, 2.0, 3.0]
    with pytest.raises(ValueError):
        algo(data, 0)
    with pytest.raises(ValueError):
        algo(data, 4)


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_single_element(name, algo):
    assert algo([42.5], 1) == 42.5


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_known_small_array(name, algo):
    data = [7.0, 2.0, 9.0, 1.0, 5.0, 3.0, 8.0]
    # Sorted: [1.0, 2.0, 3.0, 5.0, 7.0, 8.0, 9.0]
    for k in range(1, len(data) + 1):
        assert algo(data, k) == sorted(data)[k - 1]


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_negative_and_floats(name, algo):
    data = [-10.5, 3.2, -0.7, 100.0, -50.1, 0.0]
    expected = sorted(data)
    for k in range(1, len(data) + 1):
        assert algo(data, k) == expected[k - 1]


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_all_equal(name, algo):
    data = [5.5] * 25
    for k in [1, 5, 13, 25]:
        assert algo(data, k) == 5.5


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_duplicate_heavy(name, algo):
    data = [1.0, 2.0, 1.0, 3.0, 2.0, 1.0, 2.0, 3.0, 1.0] * 5
    expected = sorted(data)
    for k in range(1, len(data) + 1, 3):
        assert algo(data, k) == expected[k - 1]


@pytest.mark.parametrize("name, algo", SELECT_ALGORITHMS)
def test_sorted_and_reverse_sorted(name, algo):
    data_asc = list(range(1, 51))
    data_desc = list(range(50, 0, -1))
    for k in [1, 25, 50]:
        assert algo(data_asc, k) == float(k)
        assert algo(data_desc, k) == float(k)


def test_random_large_cross_validation():
    rng = random.Random(1337)
    for trial in range(5):
        n = 500
        data = [rng.uniform(-1000.0, 1000.0) for _ in range(n)]
        expected = sorted(data)

        # Test first, median, and last elements, plus random k
        test_ks = [1, n // 2, (n + 1) // 2, n, rng.randint(1, n)]

        for k in test_ks:
            res_sort = sort_select(data, k)
            res_rand = randomized_select(data, k, seed=trial)
            res_mom = median_of_medians_select(data, k)

            assert res_sort == expected[k - 1]
            assert res_rand == expected[k - 1]
            assert res_mom == expected[k - 1]


def test_original_data_immutability():
    original = [5.0, 2.0, 8.0, 1.0, 9.0]
    data_copy = list(original)

    sort_select(data_copy, 3)
    assert data_copy == original

    randomized_select(data_copy, 3, seed=123)
    assert data_copy == original

    median_of_medians_select(data_copy, 3)
    assert data_copy == original
