from interpreter.dsl_runtime import DSLRuntime
from interpreter.dsl_parser import DSLBlock

def test_run():
    b = [DSLBlock("Test", "OK")]
    rt = DSLRuntime(b)
    res = rt.run_intent("Test")
    assert res["reply"] == "OK"
