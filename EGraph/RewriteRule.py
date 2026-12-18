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

    def apply(self, egraph: EGraph, primitives) -> bool:
        changed = False

        for eclass_id, enodes in list(egraph.M.items()):
            semantic = egraph.S[eclass_id]

            #for enode in enodes:
            enode = next(iter(enodes))
            
            print(f'Enode: {enode} | Semantic: {semantic} | EClass ID: {eclass_id}')
            if enode.op.category == Category.STRING_FUNCTION and enode.node_type == NodeType.PARAM:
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

            if enode.op.category == Category.CAST_TYPE:
                logger.debug(f"Entering second rule | Node: {enode}")
                print(f"Entering second rule | Node: {enode}")

                child_id = enode.children[0]
                canon_id = egraph.U.find(child_id)
                child = next(iter(egraph.M.get(canon_id)))
                child_type = child.op.return_type[0]

                if child_type == enode.op.return_type[0]:
                    changed = egraph.merge(eclass_id, child_id)

            if enode.op.category == Category.CAST_TYPE and enode.node_type == NodeType.PARAM:
                logger.debug(f"Entering third rule | Node: {enode}")
                print(f"Entering third rule | Node: {enode}")

                eclass_id = egraph.U.find(eclass_id)
                print(f'canonical eclass_id: {eclass_id}')
            
                children_sem, children_ids = egraph.get_date_semantic_children_values(eclass_id)
                logger.debug(f"Children: {children_sem}, ids: {children_ids}")

                print('hello')
                print(eclass_id)
                print(egraph)
                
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

            if enode.op.category == Category.ARITHMETIC:
                logger.debug(f"Entering flip rule | Node: {enode}")
                print(f"Entering flip rule | Node: {enode}")


                if enode.op.name == "<=" or enode.op.name == '<':
                    if enode.op.name == "<":
                        new_id = egraph.add(
                            ENode(
                                op=self.primitives.get_function_by_name("+"), 
                                node_type=enode.children[0].node_type,
                                children=(enode.children[0], enode.children[0])
                            )
                        )
                    new_op = self.primitives.get_function_by_name(enode.op.name.replace('<', '>'))
                    new_id = egraph.add(ENode(op=new_op, node_type=enode.node_type, children=(enode.children[1], enode.children[0])))
                    if egraph.merge(eclass_id, new_id):
                        changed = True

            if enode.op.semantics.symmetric:
                print('Found symmetric')

                child1_id, child2_id = enode.children

                new_node_op = copy.deepcopy(enode.op)
                new_node_op.semantics.weight = new_node_op.semantics.weight + 10
            
                new_id = egraph.add(ENode(op=new_node_op, node_type=enode.node_type, children=(child2_id, child1_id)))
                print(f'class id: {eclass_id}, new id: {new_id}')
                if egraph.merge(eclass_id, new_id):
                    changed = True
                print(f'Changed {changed}')

            if enode.op.category == Category.CONDITION:

                if enode.op.name == "and":

                    child1_id, child2_id = enode.children

                    child1 = egraph.find_node_in_class(child1_id, ">=")
                    child2 = egraph.find_node_in_class(child2_id, ">=")

                    if child1 is not None and child2 is not None:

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
                        print('Done')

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