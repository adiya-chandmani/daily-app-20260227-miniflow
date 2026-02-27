from miniflow.util import render_template


def test_render_template_basic():
    assert render_template("hi {{name}}", {"name": "terry"}) == "hi terry"


def test_render_template_missing_kept():
    assert render_template("hi {{missing}}", {}) == "hi {{missing}}"
