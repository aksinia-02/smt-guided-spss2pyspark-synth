from EGraph import EGraph
from EGraph.ENode import ENode

from enums.node_types import NodeType
from primitives.Semantics import LiteralSemantics, DateSemantics
from primitives.composite_registry import MasterPrimitiveRegistry

from enums.categories import Category
from enums.smt_types import PrimitiveType, DateType

import logging
from logger.logger import logger, log_primitive, log_list

import copy

class RewriteRule:
    def __init__(self, primitives: MasterPrimitiveRegistry):
        self.primitives = primitives

    def replace_string_function_with_equivalent_date_function(self, egraph: EGraph, eclass_id: int, enode: ENode, semantic: DateSemantics):

        changed = False

        logger.debug(f"Entering first rule | Node: {enode}")
        print(f"Entering first rule | Node: {enode}")

        eclass_id = egraph.U.find(eclass_id)
        print(f'canonical eclass_id: {eclass_id}')

        children_sem, children_ids = egraph.get_date_semantic_children_values(eclass_id)
        logger.debug(f"Children: {children_sem}, ids: {children_ids}")
        results = self.primitives.find_semantic_over_date_primitives(semantic, children_sem, next(iter(egraph.M[eclass_id])).op.semantics.date_rep)
        print(f'Enode: {enode} | Children: {children_sem}, ids: {children_ids} | Results: {results}')

        for eq_prims, param_flag in results:

            n = len(eq_prims)

            if n > 0:
                if param_flag:
                    child_id = egraph.add(ENode(op=eq_prims[0], node_type=NodeType.PARAM, children=(children_ids[0],)))
                else:
                    child_id = egraph.add(ENode(op=eq_prims[0], node_type=NodeType.PARAM, children=()))

                if n == 1:
                    if egraph.merge(eclass_id, child_id):
                        changed = True
                else:
                    cast_id = egraph.add(ENode(op=eq_prims[1], node_type=NodeType.PARAM, children=(child_id,)))
                    if egraph.merge(eclass_id, cast_id):
                        changed = True

        return changed

    def replace_cast_function_with_equivalent_date_function(self, egraph: EGraph, eclass_id: int, enode: ENode, semantic: DateSemantics):

        changed = False

        logger.debug(f"Entering third rule | Node: {enode}")
        print(f"Entering third rule | Node: {enode}")

        eclass_id = egraph.U.find(eclass_id)
        print(f'canonical eclass_id: {eclass_id}')
    
        children_sem, children_ids = egraph.get_date_semantic_children_values(eclass_id)
        logger.debug(f"Children: {children_sem}, ids: {children_ids}")

        
        results = self.primitives.find_semantic_over_date_primitives(semantic, children_sem, next(iter(egraph.M[eclass_id])).op.semantics.date_rep)
        print(f'Enode: {enode} |  Children: {children_sem}, ids: {children_ids} | Results: {results}')

        for eq_prims, param_flag in results:

            n = len(eq_prims)
            if n > 0:
                if param_flag:
                    child_id = egraph.add(ENode(op=eq_prims[0], node_type=NodeType.PARAM, children=(children_ids[0],)))
                else:
                    child_id = egraph.add(ENode(op=eq_prims[0], node_type=NodeType.PARAM, children=()))
                if n == 1:
                    if egraph.merge(eclass_id, child_id):
                        changed = True
                else:
                    cast_id = egraph.add(ENode(op=eq_prims[1], node_type=NodeType.PARAM, children=(child_id,)))
                    if egraph.merge(eclass_id, cast_id):
                        changed = True

        return changed

    def eliminate_redundant_casts(self, egraph: EGraph, eclass_id: int, enode: ENode):

        changed = False
        
        logger.debug(f"Entering second rule | Node: {enode}")
        print(f"Entering second rule | Node: {enode}")

        child_id = enode.children[0]
        canon_id = egraph.U.find(child_id)
        child = next(iter(egraph.M.get(canon_id)))
        child_type = child.op.return_type[0]

        if child_type == enode.op.return_type[0]:
            changed = egraph.merge(eclass_id, child_id)

        return changed

    def flip_rule(self, egraph: EGraph, eclass_id: int, enode: ENode):

        changed = False

        new_op = self.primitives.get_function_by_name(enode.op.semantics.dual_name)
        new_id = egraph.add(ENode(op=new_op, node_type=enode.node_type, children=(enode.children[1], enode.children[0])))
        if egraph.merge(eclass_id, new_id):
            changed = True
        return changed

    def overwrite_inequality_with_less_than_or_equal(self, egraph: EGraph, eclass_id: int, enode: ENode):

        print(f"Entering Overwrite Inequality with Less Than or Equal | Node: {enode}")

        changed = False

        literal_primitive = self.primitives.return_primitive_for_literal('1')
        new_id = egraph.add(ENode(op=literal_primitive, node_type=NodeType.PARAM, children=()))

        child_node = egraph.U.find(enode.children[0])
        child_node_type = next(iter(egraph.M[child_node])).node_type

        print(f'child_node: {child_node} | child_node_type: {child_node_type}')

        new_id = egraph.add(
            ENode(
                op=self.primitives.get_function_by_name("+"), 
                node_type=child_node_type,
                children=(enode.children[0], new_id)
            )
        )

        new_id = egraph.add(
            ENode(
                op=self.primitives.get_function_by_name("<="), 
                node_type=enode.node_type,
                children=(new_id, enode.children[1])
            )
        )
        if egraph.merge(eclass_id, new_id):
            changed = True
        return changed

    def return_symmetric(self, egraph: EGraph, eclass_id: int, enode: ENode):

        changed = False

        child1_id, child2_id = enode.children
        
        new_node_op = copy.deepcopy(enode.op)
        new_node_op.semantics.weight = new_node_op.semantics.weight + 10
    
        new_id = egraph.add(ENode(op=new_node_op, node_type=enode.node_type, children=(child2_id, child1_id)))
        print(f'class id: {eclass_id}, new id: {new_id}')
        if egraph.merge(eclass_id, new_id):
            changed = True

        return changed

    def rewrite_between_condition(self, egraph: EGraph, eclass_id: int, enode: ENode, child1: ENode, child2: ENode):

        changed = False

        child_1_1_id, child_1_2_id = child1.children
        child_2_1_id, child_2_2_id = child2.children

        new_op = self.primitives.get_function_by_name('between')
        if child_1_1_id == child_2_2_id:
            new_id = egraph.add(ENode(op=new_op, node_type=enode.node_type, children=(child_1_1_id, child_1_2_id, child_2_1_id)))
            if egraph.merge(eclass_id, new_id):
                changed = True
        elif child_1_2_id == child_2_1_id:
            new_id = egraph.add(ENode(op=new_op, node_type=enode.node_type, children=(child_1_2_id, child_2_2_id, child_1_1_id)))
            if egraph.merge(eclass_id, new_id):
                changed = True

        return changed

    def associative_rule(self, egraph: EGraph, eclass_id: int, enode: ENode):

        changed = False

        try:
            print(f'semantics: {[egraph.S.get(egraph.U.find(child_id))[1] for child_id in enode.children]}')
            new_literal = enode.op.get_semantic_prim([egraph.S.get(egraph.U.find(child_id))[1] for child_id in enode.children])
            print(f'New literal: {new_literal}')
        except Exception as e:
            logger.error(f"Error evaluating semantic for node {enode}: {e}")

        return changed
    
    def apply(self, egraph: EGraph, primitives) -> bool:
        changed = False

        for eclass_id, enodes in list(egraph.M.items()):
            semantic = egraph.S[eclass_id]

            for enode in enodes:

                print(f'Enode: {enode} | Semantic: {semantic} | EClass ID: {eclass_id}')
                if enode.op.category == Category.STRING_FUNCTION and enode.node_type == NodeType.PARAM:
                    if self.replace_string_function_with_equivalent_date_function(egraph, eclass_id, enode, semantic):
                        changed = True

                if enode.op.category == Category.CAST_TYPE:
                    if self.eliminate_redundant_casts(egraph, eclass_id, enode):
                        changed = True

                if enode.op.category == Category.CAST_TYPE and enode.node_type == NodeType.PARAM:
                    if self.replace_cast_function_with_equivalent_date_function(egraph, eclass_id, enode, semantic):
                        changed = True

                if enode.op.category == Category.ARITHMETIC:

                    if enode.op.name.startswith(('<', '>')):
                        print(f'Found arithmetic node | Node: {enode} | Children: {enode.children}')
                        if self.flip_rule(egraph, eclass_id, enode):
                            changed = True
                        if enode.op.name == "<":
                            if self.overwrite_inequality_with_less_than_or_equal(egraph, eclass_id, enode):
                                changed = True

                    if enode.op.name in ['+', '-', '*']:
                        if self.associative_rule(egraph, eclass_id, enode):
                            changed = True

                if enode.op.semantics.symmetric:
                    if self.return_symmetric(egraph, eclass_id, enode):
                        changed = True

                if enode.op.category == Category.CONDITION:

                    if enode.op.name == "and":

                        child1_id, child2_id = enode.children

                        child1 = egraph.find_node_in_class(child1_id, ">=")
                        child2 = egraph.find_node_in_class(child2_id, ">=")

                        if child1 is not None and child2 is not None:

                            if self.rewrite_between_condition(egraph, eclass_id, enode, child1, child2):
                                changed = True

                if enode.op.category == Category.CAST_TYPE and enode.op.return_type[0] == PrimitiveType.TYPE_INT:

                    print(f'Found CAST_TYPE node with INT return type | Node: {enode}')
                    print(f'Children: {enode.children}')
                    child = egraph.find_node_in_class(enode.children[0], "startstring")
                    if child:
                        child1, child2 = child.children
                        print(f'Found startstring child | Node: {child} | Children: {child1}, {child2}')
                        child = egraph.find_node_in_class_by_category(child2, Category.CAST_TYPE)
                        print(child)
                    

        
        return changed