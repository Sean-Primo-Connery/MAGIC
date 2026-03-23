from ..tool.tool_construct.kr import get_kr_ranking
from ..tool.tool_construct.cpc_info import get_cpc_children, get_cpc_definition, parse_cpc_children, load_cpc_info
from ..tool.tool_construct.patent_info import load_patent_cpc_mapping, load_patent_abstract_mapping, load_patent_claim_mapping
from ..app.utils.log_info_load import add_log_info


def get_knowledge_recommendation(_interested_interaction: tuple, _related_cpc_top_k: int = 30, _related_patent_top_k: int = 50):
    """
    输入：
        1. 技术交互，如('B60W30', 'G05G15')
    处理：
        1. 使用知识推荐模型推荐关注的技术交互相关的CPC和专利
        2. 获得CPC相关信息
        3. 获得专利相关信息
    """
    # Step 1: 使用知识推荐模型推荐关注的技术交互相关的CPC和专利
    add_log_info(("Technology/Knowledge Recommender", "Recommending Technology and Knowledge for Interested Technology Opportunity"))
    _recommend_results = get_kr_ranking(_interested_interaction)
    _cpc_results = [_item for (_item, _score) in _recommend_results['cpc'][:_related_cpc_top_k]]
    _patent_results = [_item for (_item, _score) in _recommend_results['patent'][:_related_patent_top_k]]

    # Step 2: 获得CPC相关信息
    add_log_info(("Data Retriever", "Loading CPC Related Information"))
    _cpc_info_dict = load_cpc_info()
    _cpc_children = [get_cpc_children(_cpc, _cpc_info_dict) for _cpc in _cpc_results]
    _cpc_definition = [get_cpc_definition(_cpc, _cpc_info_dict) for _cpc in _cpc_results]
    _cpc_related_info = []
    for _cpc, _children, _definition in zip(_cpc_results, _cpc_children, _cpc_definition):
        _parsed_children = parse_cpc_children(_children)
        _cpc_related_info.append({
            "cpc": _cpc,
            "definition": _definition,
            "children": _parsed_children
        })

    # Step 3: 获得专利相关信息
    add_log_info(("Data Retriever", "Loading Patent Related Information"))
    _patent_cpc = load_patent_cpc_mapping()
    _patent_abstract = load_patent_abstract_mapping()
    _patent_claim = load_patent_claim_mapping()

    _patent_related_info = []
    for _patent in _patent_results:
        _patent_info = {
            "patent": _patent,
            "cpc": _patent_cpc.get(_patent, []),
            "abstract": _patent_abstract.get(_patent, ""),
            "claim": _patent_claim.get(_patent, "")
        }
        _patent_related_info.append(_patent_info)

    return {
        "cpc_related_info": _cpc_related_info,
        "patent_related_info": _patent_related_info
    }


if __name__ == "__main__":
    interested_interaction = ('B60W60', 'G05G15')
    recommendation = get_knowledge_recommendation(interested_interaction)
    print(f"推荐CPC数量: {len(recommendation['cpc_related_info'])}")
    print(f"推荐专利数量: {len(recommendation['patent_related_info'])}")
    print(f"推荐CPC示例: {recommendation['cpc_related_info'][:2]}")
    print(f"推荐专利示例: {recommendation['patent_related_info'][:2]}")
