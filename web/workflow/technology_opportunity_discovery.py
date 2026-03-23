from ..tool.tool_construct.tod import get_tech_interaction_ranking
from ..tool.tool_construct.cpc_info import parse_cpc_children, load_cpc_info, stand_cpc_group, get_cpc_children, \
    get_cpc_definition
from ..agent.cpc_interpreter import get_all_cpc_from_pairs, cpc_batch_interp
from ..agent.tech_opportunity_discoverer import tech_opportunity_discoverer, \
    tech_opportunity_discovery_format_instructions
from ..app.utils.log_info_load import add_log_info


def get_technology_opportunity(_requirement, _interested_subclass_pairs: list, _interested_cpc_group_list: list = None,
                               _interested_pair_top_k: int = 10):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶车辆信息处理"
        2. 关注的技术领域对，例如[("B60W", "G06V"), ("B60W", "G05D")]
        3. 关注的技术组列表，例如["B60W30", "B60W2552", "G05B17", "B60W50/00"]
        4. 关注的技术领域对的数量上限，例如10
    处理：
        1. 使用技术机会发现模型对关注的技术领域对进行评分和排序
        2. 汇总所有的CPC_group
        3. 批量翻译CPC_group
        4. 整理CPC_group解释结果
        5. 构建技术机会分析器的输入数据
        6. 使用技术机会分析器对排名前K的技术领域对进行批量分析
        7. 处理并返回结果
    """
    # Step 0: 检查_interested_cpc_group_list
    _cpc_info_dict = load_cpc_info()
    if _interested_cpc_group_list:
        _interested_cpc_group_list = [stand_cpc_group(_cpc) for _cpc in _interested_cpc_group_list if
                                      stand_cpc_group(_cpc) in _cpc_info_dict]
    else:
        _interested_cpc_group_list = []

    # Step 1: 使用技术机会发现模型对关注的技术领域对进行评分和排序
    add_log_info(("Technology Opportunity Identifier", "Scoring and Ranking Technology Opportunities"))
    _ranked_results = get_tech_interaction_ranking(_interested_subclass_pairs, _interested_cpc_group_list)
    _ranked_results = _ranked_results[:_interested_pair_top_k]
    _ranked_results = [(_pair, _score) for (_pair, _score) in _ranked_results if _score > 0.5]

    # Step 2: 汇总所有的CPC_group
    _cpc_group_pairs = [pair for pair, score in _ranked_results]
    _cpc_group_list = get_all_cpc_from_pairs(_cpc_group_pairs)

    # Step 3: 批量翻译CPC_group
    add_log_info(("CPC Interpreter", "Interpreting Technology Meanings"))
    _cpc_interpretations, _interp_data = cpc_batch_interp(_cpc_group_list, _requirement, _cpc_type="cpc_group")
    _cpc_interpretations = [_interp['Technical_Scope'] for _interp in _cpc_interpretations]

    # Step 4: 整理CPC_group解释结果
    _cpc_interp_dict = {}
    for _cpc, _data, _interp in zip(_cpc_group_list, _interp_data, _cpc_interpretations):
        _cpc_interp_dict[_cpc] = {
            "definition": _data["cpc_definition"],
            "children": _data["cpc_children"],
            "technical_scope": _interp,
        }

    # Step 5: 构建技术机会分析器的输入数据
    _tech_opportunity_discovery_data = []
    for (_cpc1, _cpc2), _score in _ranked_results:
        _cpc1_definition = get_cpc_definition(_cpc1, _cpc_info_dict)
        _cpc1_children = parse_cpc_children(get_cpc_children(_cpc1, _cpc_info_dict, _cpc_type="cpc_subclass"))
        _cpc2_definition = get_cpc_definition(_cpc2, _cpc_info_dict)
        _cpc2_children = parse_cpc_children(get_cpc_children(_cpc2, _cpc_info_dict, _cpc_type="cpc_subclass"))

        _tech_opportunity_discovery_data.append({
            "objective": _requirement,
            "cpc1": _cpc1,
            "cpc1_definition": _cpc1_definition,
            "cpc1_technical_scope": _cpc_interp_dict[_cpc1]['technical_scope'],
            "cpc1_children": _cpc1_children,
            "cpc2": _cpc2,
            "cpc2_definition": _cpc2_definition,
            "cpc2_technical_scope": _cpc_interp_dict[_cpc2]['technical_scope'],
            "cpc2_children": _cpc2_children,
            "tech_opportunity_discovery_format_instructions": tech_opportunity_discovery_format_instructions,
        })

    # Step 6: 使用技术机会分析器对排名前K的技术领域对进行批量分析
    add_log_info(("Technology Opportunity Interpreter", "Analyzing Top Technology Opportunities"))
    _tech_opportunity_discoveries = tech_opportunity_discoverer.batch(_tech_opportunity_discovery_data)

    # Step 7: 处理并返回结果
    _return_data = []
    for (_cpc_pair, _score), _discovery in zip(_ranked_results, _tech_opportunity_discoveries):
        _return_data.append({
            "cpc_pair": _cpc_pair,
            "score": _score,
            "discovery": _discovery,
        })

    return _return_data, _tech_opportunity_discovery_data


if __name__ == "__main__":
    requirement = "Automated driving route planning"
    interested_cpc_pairs = [("B60W", "G05B"), ("B60W", "G05G")]
    interested_cpc_groups = ["B60W30", "B60W2552", "G05B17", "B60W50/00"]
    top_k = 3
    result, tech_opportunity_discovery_data = get_technology_opportunity(requirement, interested_cpc_pairs,
                                                                         interested_cpc_groups,
                                                                         _interested_pair_top_k=top_k)
    for res in result:
        print(f"技术领域对: {res['cpc_pair']} - 预测评分: {res['score']:.4f}")
        print("-" * 50)
        print(f"Interaction_Benefits: {res['discovery']['Interaction_Benefits']}")
        print(f"Interaction_Opportunities: {res['discovery']['Interaction_Opportunities']}")
        print("=" * 50)

    for data in tech_opportunity_discovery_data:
        print(data)
        print("=" * 50)
