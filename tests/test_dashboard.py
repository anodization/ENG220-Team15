"""Smoke tests for the same entry point used by the hosted dashboard."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]

def test_all_pages():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
    assert not app.error and not app.exception
    pages=["Capital projects","System deficiencies","Agency assistance","Utility finances",
           "Community comparisons","Funding and policy","Financial models","Project milestones","Research sources","Project overview"]
    for page in pages:
        app.button(key="nav_"+page).click().run()
        assert not app.error and not app.exception, page

def test_model_pages():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
    app.button(key="nav_Financial models").click().run()
    assert not app.error and not app.exception
    for name in ["La Loma matching funds","Waterline financing","USDA planning grant","Shared operator costs"]:
        app.radio[0].set_value(name).run()
        assert not app.error and not app.exception, name
        if name=="La Loma matching funds":
            app.radio(key="match_mode").set_value("Presentation initial-increment model").run()
            assert not app.error and not app.exception

def test_empty_filters_and_searches():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
    for page in ["Capital projects","System deficiencies","Agency assistance","Community comparisons","Project milestones"]:
        app.button(key="nav_"+page).click().run()
        for widget in app.multiselect:
            widget.set_value([]).run()
            assert not app.exception and not app.error, page
    app.button(key="nav_Funding and policy").click().run()
    app.selectbox[0].set_value("DFA funding coordination").run()
    assert not app.exception and not app.error
    app.text_input[0].set_value("no-match-test").run()
    assert not app.exception and not app.error
    app.button(key="nav_Research sources").click().run()
    app.text_input[0].set_value("no-match-test").run()
    assert not app.exception and not app.error

def test_dashboard_does_not_cache_data(monkeypatch):
    import streamlit_app
    values=iter([{"version":"old"},{"version":"new"}])
    monkeypatch.setattr(streamlit_app,"load_and_clean",lambda:next(values))
    assert streamlit_app.data()["version"]=="old"
    assert streamlit_app.data()["version"]=="new"
