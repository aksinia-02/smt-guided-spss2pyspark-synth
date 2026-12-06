from enum import Enum


class NodeType(Enum):
    COL = "col"
    PARAM = "param"
    MIXED = "mixed"

    @staticmethod
    def get_type(children: set[NodeType]):

        if len(children) == 1:
            return next(iter(children))

        return NodeType.MIXED

        # result = None
        # for i, child in enumerate(children: set[NodeType]):
        #     if i == 0:
        #         result = child
        #     else:
        #         result = NodeType.MIXED if child != result else result
        # return result

    def __repr__(self) -> str:
        return f"'{self.value}'"