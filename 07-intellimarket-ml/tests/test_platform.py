from unittest.mock import patch
import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest
from src import ai_insights as ai
from src.data_prep import CUTOFF, DATA, ROOT, MODELS, PRICE, products, snapshot
from src.predict import load

x, y, dates = snapshot()
metrics, models = load()


def test_catalog():
    assert products().shape == (400, 9)
    assert "cost" not in PRICE and "mrp" not in PRICE


def test_customers():
    assert x.shape == (4532, 14)
    assert x.index.is_unique and y.index.equals(x.index)


def test_dates():
    assert dates.max() < CUTOFF
    assert x.recency.min() > 0


def test_labels():
    d = pd.read_parquet(DATA / "smart_retail_clean.parquet")
    next_orders = d[d.order_date.between(CUTOFF, CUTOFF + pd.Timedelta(days=119))]
    assert (y.eq(0) == x.index.isin(next_orders.customer_id)).all()


def test_future_changes():
    d = pd.read_parquet(DATA / "smart_retail_clean.parquet")
    d.loc[d.order_date >= CUTOFF, "gross_sales"] = 999999
    d.loc[d.return_recorded_date >= CUTOFF, "return_recorded_date"] = pd.NaT
    with patch("pandas.read_parquet", return_value=d):
        pd.testing.assert_frame_equal(x, snapshot()[0])


def test_price():
    assert models["price"].predict(products()[PRICE].head()).min() > 0


def test_churn():
    assert models["churn"].predict_proba(x.head()).shape == (5, 2)


def test_segments():
    model = models["segments"]
    assert set(model.predict(x[model.feature_names_in_])) == {0, 1, 2}


def test_bundle():
    for path in MODELS.glob("*.joblib"):
        assert path.stat().st_size < 25_000_000
        assert path.read_bytes() == (ROOT / "app/models" / path.name).read_bytes()


def test_offline():
    with patch.object(ai, "key", return_value=None):
        assert "120 days" in ai.explain_prediction(.6, {})[0]
        assert "Dormant" in ai.segment_strategy(metrics["segments"]["profiles"])[0]
        assert ai.model_report_summary(metrics)[1] == "Offline mode"


def test_error(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fixture")
    with patch("google.genai.Client", side_effect=RuntimeError):
        assert ai.respond("brief", "local") == ("local", "Offline mode")


@pytest.mark.parametrize("online", [False, True])
def test_app(monkeypatch, online):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    if online:
        monkeypatch.setenv("GEMINI_API_KEY", "fixture")
    with patch("google.genai.Client") as client:
        api = client.return_value.__enter__.return_value.models
        api.generate_content.return_value.text = "Remote response"
        app = AppTest.from_file(str(ROOT / "app/app.py"), default_timeout=30).run()
        assert len(app.tabs) == 6 and not app.exception
        app.selectbox[2].select_index(2).run()
        for index in range(4):
            app.button[index].click().run()
            assert not app.exception
            if index:
                assert app.session_state["mode"] == ("Gemini" if online else "Offline mode")
        assert api.generate_content.call_count == (3 if online else 0)


def test_secret_precedence(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "environment")
    with patch("streamlit.secrets", {"GEMINI_API_KEY": "cloud"}):
        assert ai.key() == "cloud"
    with patch("streamlit.secrets", {}):
        assert ai.key() == "environment"


def test_root_launch(monkeypatch):
    monkeypatch.chdir(ROOT.parent)
    app = AppTest.from_file(str(ROOT / "app/app.py"), default_timeout=30).run()
    assert not app.exception
    assert len(app.tabs) == 6
    assert all(tab.children for tab in app.tabs)
