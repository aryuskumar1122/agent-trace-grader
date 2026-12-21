from streamlit.testing.v1 import AppTest

ui = AppTest.from_file("app.py", default_timeout=30).run()
assert not ui.exception, ui.exception
assert ui.title and len(ui.title) == 1
assert ui.metric[0].value=="1"
