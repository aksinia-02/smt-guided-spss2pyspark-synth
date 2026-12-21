from SPSSDateParamDecoder import SPSSDateParamDecoder
from SPSSExpressionParser import SPSSExpressionParser
from EGraphSynthesizer import EGraphSynthesizer
from SemanticMatcher import SemanticMatcher
from enums.smt_types import PrimitiveType

import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent


def test_re_expressions(file_paths, file_arg=None, n=1):

    raw_path = Path(file_arg or "examples.json")
    
    json_path = raw_path if raw_path.is_absolute() else PROJECT_ROOT / raw_path

    with json_path.open("r", encoding="utf-8") as f:
        items = json.load(f)

    for index, item in enumerate(items):
        if index != n:
            continue

        expression, available_columns = item[0], item[1]
        print(expression)
        print(available_columns)

        parser = SPSSExpressionParser(expression)
        ast = parser.parse()
        parser.print_ast(ast)

        synthesizer = EGraphSynthesizer(SPSSDateParamDecoder(), SemanticMatcher())
        result = synthesizer.synthesize(ast, PrimitiveType.get_type_by_value(expression), available_columns, max_iterations=2)
    return