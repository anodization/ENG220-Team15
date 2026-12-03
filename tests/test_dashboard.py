"""Smoke tests for the same entry point used by the hosted dashboard."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from streamlit.testing.v1 import AppTest

ROOT=Path(__file__).resolve().parents[1]

def test_all_pages():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
    assert not app.exception
    pages=["Capital projects","System deficiencies","Agency assistance","Utility finances",
           "Community comparisons","Funding and policy","Financial models","Project milestones","Research sources","Project overview"]
    for page in pages:
        app.button(key="nav_"+page).click().run()
        assert not app.exception, page

def test_model_pages():
    app=AppTest.from_file(str(ROOT/"app.py"),default_timeout=60).run()
    app.button(key="nav_Financial models").click().run()
    assert not app.exception
    for name in ["La Loma matching funds","Waterline financing","USDA planning grant","Shared operator costs"]:
        app.radio[0].set_value(name).run()
        assert not app.exception, name
        if name=="La Loma matching funds":
            app.radio(key="match_mode").set_value("Presentation initial-increment model").run()
            assert not app.exception
