from interpreter.dsl_parser import parse_dsl

def test_parse():
    blocks = parse_dsl("scripts/faq.dsl")
    assert len(blocks) > 0
    assert blocks[0].intent is not None
