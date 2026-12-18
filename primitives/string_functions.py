from typing import List

from .base_registry import BasePrimitiveRegistry
from enums.smt_types import DateType, PrimitiveType
from enums.categories import Category
from .Semantics import FuncSemantics
from primitives.Primitive import Primitive


class StringFunctionRegistry(BasePrimitiveRegistry):
    """Handles SPSS Modeler to PySpark string manipulation functions."""

    def register_all(self) -> None:
        self.init_string_functions()

    def _register_fn(
        self,
        spss_name: str,
        return_type: tuple[PrimitiveType, bool],
        arg_types: list[tuple[PrimitiveType, bool]],
        pyspark_str: str,
        python_eval=None,
        weight: int = 1000,
    ) -> None:
        semantics = FuncSemantics(
            name=spss_name,
            target_type=return_type[0],
            import_type=return_type[0],
            weight=weight,
        )
        self.add_primitive(
            spss_name,
            return_type,
            arg_types,
            Category.STRING_FUNCTION,
            semantics,
            pyspark_str,
            python_eval=python_eval,
            func=True,
        )

    def init_string_functions(self) -> None:
        # startstring(N, STRING)
        self._register_fn(
            "startstring",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{1}}, 1, {{0}})",
            python_eval=lambda args, _: args[1][: args[0]] if len(args) == 2 and args[1] is not None else None,
        )

        # endstring(LENGTH, STRING)
        self._register_fn(
            "endstring",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{1}}, -{{0}}, {{0}})",
            python_eval=lambda args, _: args[1][-args[0] :] if len(args) == 2 and args[1] is not None and args[0] > 0 else ("" if len(args) == 2 and args[1] is not None else None),
        )

        # substring(N, LEN, STRING)
        self._register_fn(
            "substring",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{2}}, {{0}}, {{1}})",
            python_eval=lambda args, _: args[2][max(args[0] - 1, 0) : max(args[0] - 1, 0) + args[1]] if len(args) == 3 and args[2] is not None else None,
        )

        # substring_between(N1, N2, STRING) -> 1-based inclusive indices N1..N2
        self._register_fn(
            "substring_between",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{2}}, {{0}}, F.greatest(F.lit(0), F.lit({{1}} - {{0}} + 1)))",
            python_eval=lambda args, _: args[2][max(args[0] - 1, 0) : args[1]] if len(args) == 3 and args[2] is not None else None,
        )

        # allbutfirst(N, STRING)
        self._register_fn(
            "allbutfirst",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.expr(f'substring({{{{1}}}}, {{{{0}}}} + 1)')",
            python_eval=lambda args, _: args[1][args[0] :] if len(args) == 2 and args[1] is not None else None,
        )

        # allbutlast(N, STRING)
        self._register_fn(
            "allbutlast",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{1}}, 1, F.greatest(F.lit(0), F.length({{1}}) - F.lit({{0}})))",
            python_eval=lambda args, _: args[1][: max(0, len(args[1]) - args[0])] if len(args) == 2 and args[1] is not None else None,
        )

        # alphabefore(STRING1, STRING2)
        self._register_fn(
            "alphabefore",
            (PrimitiveType.TYPE_BOOLEAN, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, True)],
            f"({{0}} < {{1}})",
            python_eval=lambda args, _: args[0] < args[1] if len(args) == 2 and None not in args else None,
        )

        # count_substring(STRING, SUBSTRING)
        self._register_fn(
            "count_substring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, False)],
            f"F.when(F.lit({{1}}) == '', F.lit(0)).otherwise(F.size(F.split({{0}}, F.regexp_escape(F.lit({{1}})))) - 1)",
            python_eval=lambda args, _: args[0].count(args[1]) if len(args) == 2 and args[0] is not None and args[1] else (0 if len(args) == 2 and args[0] is not None else None),
        )

        # length(STRING)
        self._register_fn(
            "length",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.length({{0}})",
            python_eval=lambda args, _: len(args[0]) if len(args) == 1 and args[0] is not None else None,
        )

        # last(STRING)
        self._register_fn(
            "last",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{0}}, -1, 1)",
            python_eval=lambda args, _: args[0][-1] if len(args) == 1 and args[0] else None,
        )

        # subscrs(N, STRING) -> 1-based Nth character
        self._register_fn(
            "subscrs",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.substring({{1}}, {{0}} - 1, 1)",
            python_eval=lambda args, _: args[1][args[0] - 1] if len(args) == 2 and args[1] and 1 <= args[0] <= len(args[1]) else None,
        )

        # trim(STRING), trimstart(STRING), trimend(STRING)
        self._register_fn(
            "trim",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.trim({{0}})",
            python_eval=lambda args, _: args[0].strip() if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "trimstart",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.ltrim({{0}})",
            python_eval=lambda args, _: args[0].lstrip() if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "trimend",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.rtrim({{0}})",
            python_eval=lambda args, _: args[0].rstrip() if len(args) == 1 and args[0] is not None else None,
        )

        # lowertoupper / uppertolower
        self._register_fn(
            "lowertoupper",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.upper({{0}})",
            python_eval=lambda args, _: args[0].upper() if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "uppertolower",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.lower({{0}})",
            python_eval=lambda args, _: args[0].lower() if len(args) == 1 and args[0] is not None else None,
        )

        # replace(SUBSTRING, NEWSUBSTRING, STRING)
        self._register_fn(
            "replace",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.replace({{2}}, F.lit({{0}}), F.lit({{1}}))",
            python_eval=lambda args, _: args[2].replace(args[0], args[1]) if len(args) == 3 and args[2] is not None else None,
        )

        # replicate(COUNT, STRING)
        self._register_fn(
            "replicate",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.repeat({{1}}, {{0}})",
            python_eval=lambda args, _: args[1] * args[0] if len(args) == 2 and args[1] is not None and args[0] >= 0 else None,
        )

        # stripchar(CHAR, STRING)
        self._register_fn(
            "stripchar",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.regexp_replace({{1}}, F.regexp_escape(F.lit({{0}})), '')",
            python_eval=lambda args, _: args[1].replace(args[0], "") if len(args) == 2 and args[1] is not None else None,
        )

        # matches(STRING, PATTERN) -> SPSS wildcards: ? = single char, * = 0+ chars, \ escapes
        self._register_fn(
            "matches",
            (PrimitiveType.TYPE_BOOLEAN, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, False)],
            f"{{0}}.like({{1}})",
            python_eval=None,
        )

        # issubstring(SUBSTRING, STRING) [2-arg] & issubstring(SUBSTRING, N, STRING) [3-arg]
        self._register_fn(
            "issubstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.locate(F.lit({{0}}), {{1}})",
            python_eval=lambda args, _: (args[1].find(args[0]) + 1) if len(args) == 2 and args[1] is not None else None,
        )
        self._register_fn(
            "issubstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.locate(F.lit({{0}}), {{2}}, {{1}})",
            python_eval=lambda args, _: ((args[2].find(args[0], max(args[1] - 1, 0)) + 1) if args[2].find(args[0], max(args[1] - 1, 0)) != -1 else 0) if len(args) == 3 and args[2] is not None else None,
        )

        # hassubstring(STRING, SUBSTRING) [2-arg] & hassubstring(STRING, N, SUBSTRING) [3-arg]
        self._register_fn(
            "hassubstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, False)],
            f"F.locate(F.lit({{1}}), {{0}})",
            python_eval=lambda args, _: (args[0].find(args[1]) + 1) if len(args) == 2 and args[0] is not None else None,
        )
        self._register_fn(
            "hassubstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, False)],
            f"F.locate(F.lit({{2}}), {{0}}, {{1}})",
            python_eval=lambda args, _: ((args[0].find(args[2], max(args[1] - 1, 0)) + 1) if args[0].find(args[2], max(args[1] - 1, 0)) != -1 else 0) if len(args) == 3 and args[0] is not None else None,
        )

        # isstartstring(SUBSTRING, STRING) & hasstartstring(STRING, SUBSTRING)
        self._register_fn(
            "isstartstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(F.startswith({{1}}, F.lit({{0}})), F.lit(1)).otherwise(F.lit(0))",
            python_eval=lambda args, _: 1 if len(args) == 2 and args[1] is not None and args[1].startswith(args[0]) else (0 if len(args) == 2 and args[1] is not None else None),
        )
        self._register_fn(
            "hasstartstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, False)],
            f"F.when(F.startswith({{0}}, F.lit({{1}})), F.lit(1)).otherwise(F.lit(0))",
            python_eval=lambda args, _: 1 if len(args) == 2 and args[0] is not None and args[0].startswith(args[1]) else (0 if len(args) == 2 and args[0] is not None else None),
        )

        # isendstring(SUBSTRING, STRING) & hasendstring(STRING, SUBSTRING)
        self._register_fn(
            "isendstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(F.endswith({{1}}, F.lit({{0}})), F.length({{1}}) - F.length(F.lit({{0}})) + 1).otherwise(F.lit(0))",
            python_eval=lambda args, _: (len(args[1]) - len(args[0]) + 1) if len(args) == 2 and args[1] is not None and args[1].endswith(args[0]) else (0 if len(args) == 2 and args[1] is not None else None),
        )
        self._register_fn(
            "hasendstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, False)],
            f"F.when(F.endswith({{0}}, F.lit({{1}})), F.length({{0}}) - F.length(F.lit({{1}})) + 1).otherwise(F.lit(0))",
            python_eval=lambda args, _: (len(args[0]) - len(args[1]) + 1) if len(args) == 2 and args[0] is not None and args[0].endswith(args[1]) else (0 if len(args) == 2 and args[0] is not None else None),
        )

        # ismidstring(SUBSTRING, STRING) & hasmidstring(STRING, SUBSTRING)
        self._register_fn(
            "ismidstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when((F.locate(F.lit({{0}}), {{1}}) > 1) & ((F.locate(F.lit({{0}}), {{1}}) + F.length(F.lit({{0}})) - 1) < F.length({{1}})), F.locate(F.lit({{0}}), {{1}})).otherwise(F.lit(0))",
            python_eval=None,
        )
        self._register_fn(
            "hasmidstring",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_STRING, False)],
            f"F.when((F.locate(F.lit({{1}}), {{0}}) > 1) & ((F.locate(F.lit({{1}}), {{0}}) + F.length(F.lit({{1}})) - 1) < F.length({{0}})), F.locate(F.lit({{1}}), {{0}})).otherwise(F.lit(0))",
            python_eval=None,
        )

        # issubstring_count(SUBSTRING, N, STRING) -> 1-based start index of Nth occurrence, else 0
        self._register_fn(
            "issubstring_count",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.coalesce(F.element_at(F.transform(F.sequence(F.lit(1), F.length({{2}})), lambda i: F.when(F.substring({{2}}, i, F.length(F.lit({{0}}))) == F.lit({{0}}), i)), {{1}}), F.lit(0))",
            python_eval=None,
        )

        # issubstring_lim(SUBSTRING, N, STARTLIM, ENDLIM, STRING)
        self._register_fn(
            "issubstring_lim",
            (PrimitiveType.TYPE_INT, True),
            [
                (PrimitiveType.TYPE_STRING, False),
                (PrimitiveType.TYPE_INT, False),
                (PrimitiveType.TYPE_INT, False),
                (PrimitiveType.TYPE_INT, False),
                (PrimitiveType.TYPE_STRING, True),
            ],
            f"F.when(F.locate(F.lit({{0}}), {{4}}, F.greatest(F.lit({{1}}), F.lit({{2}}))) <= F.lit({{3}}), F.locate(F.lit({{0}}), {{4}}, F.greatest(F.lit({{1}}), F.lit({{2}})))).otherwise(F.lit(0))",
            python_eval=None,
        )

        # Character class checks: isalphacode, islowercode, isuppercode, isnumbercode
        self._register_fn(
            "isalphacode",
            (PrimitiveType.TYPE_BOOLEAN, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"{{0}}.rlike('^[A-Za-z]$')",
            python_eval=lambda args, _: bool(args[0] and len(args[0]) == 1 and args[0].isalpha()) if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "islowercode",
            (PrimitiveType.TYPE_BOOLEAN, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"{{0}}.rlike('^[a-z]$')",
            python_eval=lambda args, _: bool(args[0] and len(args[0]) == 1 and args[0].islower()) if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "isuppercode",
            (PrimitiveType.TYPE_BOOLEAN, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"{{0}}.rlike('^[A-Z]$')",
            python_eval=lambda args, _: bool(args[0] and len(args[0]) == 1 and args[0].isupper()) if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "isnumbercode",
            (PrimitiveType.TYPE_BOOLEAN, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"{{0}}.rlike('^[0-9]$')",
            python_eval=lambda args, _: bool(args[0] and len(args[0]) == 1 and args[0].isdigit()) if len(args) == 1 and args[0] is not None else None,
        )

        # locchar(CHAR, N, STRING), locchar_back(CHAR, N, STRING), strmember(CHAR, STRING)
        self._register_fn(
            "locchar",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(({{1}} < 1) | ({{1}} > F.length({{2}})), F.lit(None).cast('int')).otherwise(F.locate(F.lit({{0}}), {{2}}, {{1}}))",
            python_eval=None,
        )
        self._register_fn(
            "locchar_back",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(({{1}} < 1) | ({{1}} > F.length({{2}})), F.lit(None).cast('int')).otherwise(F.coalesce(F.element_at(F.reverse(F.filter(F.sequence(F.lit(1), {{1}}), lambda i: F.substring({{2}}, i, 1) == F.lit({{0}}))), 1), F.lit(0)))",
            python_eval=None,
        )
        self._register_fn(
            "strmember",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(F.length({{1}}) < 1, F.lit(None).cast('int')).otherwise(F.locate(F.lit({{0}}), {{1}}, 1))",
            python_eval=None,
        )

        # skipchar(CHAR, N, STRING) & skipchar_back(CHAR, N, STRING)
        self._register_fn(
            "skipchar",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(({{1}} < 1) | ({{1}} > F.length({{2}})), F.lit(None).cast('int')).otherwise(F.coalesce(F.element_at(F.filter(F.sequence({{1}}, F.length({{2}})), lambda i: F.substring({{2}}, i, 1) != F.lit({{0}})), 1), F.lit(0)))",
            python_eval=None,
        )
        self._register_fn(
            "skipchar_back",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, False), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, True)],
            f"F.when(({{1}} < 1) | ({{1}} > F.length({{2}})), F.lit(None).cast('int')).otherwise(F.coalesce(F.element_at(F.reverse(F.filter(F.sequence(F.lit(1), {{1}}), lambda i: F.substring({{2}}, i, 1) != F.lit({{0}}))), 1), F.lit(0)))",
            python_eval=None,
        )

        # textsplit(STRING, N, CHAR)
        self._register_fn(
            "textsplit",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_STRING, True), (PrimitiveType.TYPE_INT, False), (PrimitiveType.TYPE_STRING, False)],
            f"F.element_at(F.split({{0}}, F.regexp_escape(F.lit({{2}}))), {{1}})",
            python_eval=lambda args, _: args[0].split(args[2])[args[1] - 1] if len(args) == 3 and args[0] is not None and 1 <= args[1] <= len(args[0].split(args[2])) else None,
        )

        # unicode_char(NUM) & unicode_value(CHAR)
        self._register_fn(
            "unicode_char",
            (PrimitiveType.TYPE_STRING, True),
            [(PrimitiveType.TYPE_INT, False)],
            f"F.expr(f'char({{{{0}}}})')",
            python_eval=lambda args, _: chr(args[0]) if len(args) == 1 and args[0] is not None else None,
        )
        self._register_fn(
            "unicode_value",
            (PrimitiveType.TYPE_INT, True),
            [(PrimitiveType.TYPE_STRING, True)],
            f"F.ascii({{0}})",
            python_eval=lambda args, _: ord(args[0][0]) if len(args) == 1 and args[0] else None,
        )

        self._register_fn(
            "concat_ws",
            (PrimitiveType.TYPE_STRING, True),
            [
                (PrimitiveType.TYPE_STRING, True),
                (PrimitiveType.TYPE_STRING, True),
            ],
            f"F.concat_ws('', {{0}}, {{1}})",
            python_eval=lambda args, _: "".join(str(x) for x in args if x is not None),
        )