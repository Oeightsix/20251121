from interpreter.llm_intent import detect_intent

def test_intent():
    out = detect_intent("你好")
    assert isinstance(out, str)
