import numpy as np
import pandas as pd
import pytest

from voltarget import data


def test_roll_returns_are_those_of_one_contract():
    assert data.sha256(data.ROLL_RETURNS) == "d5b5e33886e57e9dd1adc37747f4ae3ce0da03dbd1b8b71c5517b343b469cb26"
    table = pd.read_csv(data.ROLL_RETURNS, parse_dates=["date"]).set_index(["date", "market"])
    assert (table[["settlement", "before"]] > 0).all().all() and not table.index.duplicated().any()
    # 1 March 2022: the April ULSD contract went from 2.931 (contract 2 on 28 February) to 3.151 (contract 1)
    day = table.loc[(pd.Timestamp("2022-03-01"), "HO1 Comdty")]
    assert day.kind == "roll" and (day.before, day.settlement) == (2.931, 3.151)
    returns = data.roll_returns()
    assert returns.loc["2022-03-01", "HO1 Comdty"] == pytest.approx(np.log(3.151 / 2.931))
    assert set(returns.columns) <= set(data.MARKETS) and returns.abs().max().max() < 0.2


def test_repeated_prices_are_filled_and_other_returns_kept():
    idx = pd.DatetimeIndex(["2022-02-25", "2022-02-28", "2022-03-01", "2022-03-02"])
    prices = pd.DataFrame({"HO1 Comdty": [100.0, 102.0, 102.0, 110.0], "NG1 Comdty": [50.0, 51.0, 51.0, 52.0], "GC1 Comdty": [10.0, 11.0, 12.0, 13.0]}, index=idx)
    raw = data.log_returns(prices, min_obs=1)
    filled = data.fill_roll_days(raw, data.roll_returns())
    # ULSD rolled on 1 March and the EIA has the contract; gas repeats its price too and stays missing
    assert np.isnan(raw.loc["2022-03-01", "HO1 Comdty"])
    assert filled.loc["2022-03-01", "HO1 Comdty"] == pytest.approx(np.log(3.151 / 2.931))
    assert np.isnan(filled.loc["2022-03-01", "NG1 Comdty"])
    pd.testing.assert_frame_equal(filled.drop(pd.Timestamp("2022-03-01")), raw.drop(pd.Timestamp("2022-03-01")))
    pd.testing.assert_series_equal(filled["GC1 Comdty"], raw["GC1 Comdty"])
