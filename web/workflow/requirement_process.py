from ..tool.tool_construct.rag import get_top_retrieval
from ..tool.tool_construct.cpc_info import get_selected_cpc
from ..agent.cpc_interpreter import cpc_batch_interp
from ..app.utils.log_info_load import add_log_info


def get_related_cpc_from_requirement(_requirement, _top_k_cpc=10, _top_k_patent=100, _cpc_type="cpc_subclass"):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶路线规划"
        2. 检索的CPC_subclass数量上限，例如10
        3. 检索的Patent数量上限，例如100
    处理：
        1. 使用RAG方法检索需求相关的CPC_subclass和Patent
        2. 使用get_selected_cpc获得排序后的CPC代码
        3. 使用CPC解释器对排序后的CPC代码进行批量解释
    """
    # Step 1: 使用RAG方法检索需求相关的CPC_subclass和Patent
    add_log_info(("Semantic Retriever", "Retrieving Relevant CPC Codes and Patents"))
    _content_cpc, _sources_cpc, _scores_cpc, _children_cpc = get_top_retrieval(_requirement, _k=_top_k_cpc, _info_type=_cpc_type)
    _content_patent, _sources_patent, _scores_patent, _children_patent = get_top_retrieval(_requirement, _k=_top_k_patent, _info_type="patent")
    _children_cpc = list(_children_cpc)

    # Step 2: 使用get_selected_cpc获得排序后的CPC代码
    _selected_cpc = get_selected_cpc(_sources_cpc, _sources_patent, _cpc_type)

    # Step 3: 使用CPC解释器对排序后的CPC代码进行批量解释
    add_log_info(("CPC Interpreter", "Interpreting Selected CPC Codes"))
    _cpc_interpretations, _interp_data = cpc_batch_interp(_selected_cpc, _requirement, _cpc_type=_cpc_type)

    return _cpc_interpretations, _interp_data


if __name__ == "__main__":
    requirement = "Automated driving route planning"
    cpc_interpretations, interp_data = get_related_cpc_from_requirement(requirement, _top_k_cpc=10, _top_k_patent=50, _cpc_type="cpc_group")
    for interp, data in zip(cpc_interpretations, interp_data):
        print(f"CPC: {data['cpc']}")
        print(f"Definition: {data['cpc_definition']}")
        print(f"Children:\n{data['cpc_children']}")
        print("-" * 50)
        print(f"Technology Scope: {interp['Technical_Scope']}")
        print("="*50)
