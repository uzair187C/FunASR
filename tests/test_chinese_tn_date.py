import pytest


@pytest.fixture(scope="module")
def normalizer():
    pytest.importorskip("pynini")
    from fun_text_processing.text_normalization.normalize import Normalizer

    return Normalizer(input_case="cased", lang="zh")


@pytest.mark.parametrize(
    "written,spoken",
    [
        ("2020年12月25日", "二零二零年十二月二十五日"),
        ("2012年10月10日", "二零一二年十月十日"),
        ("98年8月8日", "九八年八月八日"),
        ("成立于1999年", "成立于一九九九年"),
        ("2008年奥运会", "二零零八年奥运会"),
        ("2000年前", "二千年前"),
        ("10年", "十年"),
    ],
)
def test_year_followed_by_a_month_or_nothing(normalizer, written, spoken):
    assert normalizer.normalize(written, verbose=False) == spoken


@pytest.mark.parametrize(
    "written,spoken",
    [
        ("2024-1-2", "二零二四年一月二日"),
        ("2024-01-28", "二零二四年一月二十八日"),
        ("2024.12.31", "二零二四年十二月三十一日"),
        ("2024/12", "二零二四年十二月"),
        ("2024/02", "二零二四年二月"),
        ("2010-2020", "二零一零-二零二零"),
        ("2017-18", "二零一七-一八"),
    ],
)
def test_dates_use_real_months_and_days(normalizer, written, spoken):
    assert normalizer.normalize(written, verbose=False) == spoken
