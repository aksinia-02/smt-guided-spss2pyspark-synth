from dataclasses import dataclass, field
from typing import List, Tuple

from enums.smt_types import DateType, PrimitiveType
from enums.node_types import NodeType

from primitives.Primitive import Primitive


@dataclass(frozen=True)
class ENode:
    op: Primitive # The operator, parameter or function represented by this node
    node_type: NodeType
    children: Tuple[int, ...] = () # The children of this node, represented by their EClass IDs
    brackets: bool = False # Whether to wrap this node in brackets when rendering

    def __repr__(self):
        return f"ENode(op={self.op.name}, children={self.children}, node_type={self.node_type}, brackets={self.brackets})"
        #, level={self.level})"

    def get_semantic(self, params: List[Tuple[PrimitiveType, str]]):

        return self.op.get_semantic(params)

    def _render(self, child_strings, child_is_cols):
        """Render an ENode using the already-rendered child expressions."""
        if len(self.children) == 0:
            result = self.op.to_pyspark([])
        else:
            result = self.op.to_pyspark(list(child_strings), list(child_is_cols))
        
        if self.brackets:
            result = f"({result})"
        
        return result
