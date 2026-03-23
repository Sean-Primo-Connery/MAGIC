from fim import fpgrowth
from ..agent.cpc_interpreter import cpc_batch_interp
from ..agent.tech_combination_analyzer import tech_combination_analyzer, tech_combination_analyzer_format_instructions
from ..agent.related_tech_combination_filter import related_tech_combination_filter, related_tech_combination_filter_format_instructions
from ..agent.concept_solution_designer import concept_solution_designer, concept_solution_designer_format_instructions
from ..app.utils.log_info_load import add_log_info


def _parser_tech_comb_interp(_interp, _data):
    """
    将技术组合的解释数据解析为字符串
    """
    _cpc_info = []
    for _ind in range(len(_interp)):
        _cpc = _data[_ind]['cpc']
        _definition = _data[_ind]['cpc_definition']
        _tech_scope = _interp[_ind]['Technical_Scope']
        _child_cpc = _data[_ind]['cpc_children']
        _info_str = f"- {_cpc}: {_definition}\n  - Technical_Scope: {_tech_scope}\n  Child CPCs:\n{_child_cpc}"
        _cpc_info.append(_info_str)
    return "\n".join(_cpc_info)


def _parser_tech_comb_filter(_analysis_result):
    """
    解析技术组合分析结果解析为字符串
    """
    _comb_str = ""
    for _ind in range(len(_analysis_result)):
        _cpc_list = _analysis_result[_ind]['technology_combination']
        _combined_function = _analysis_result[_ind]['Combined_Function']
        _detailed_description = _analysis_result[_ind]['Detailed_Description']
        _comb_str += f"- Technology Combination: {_cpc_list}\n  Combined Functions: {_combined_function}\n  Detailed Description: {_detailed_description}\n\n"
    return _comb_str


def get_concept_solution(_requirement: str, _tech_opportunity: dict, _recommend_knowledge_cpc: dict, _recommend_knowledge_patent: dict, _tech_combination_top_k: int = 30):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶车辆信息处理"
        2. 技术机会信息
        3. 推荐的知识信息，CPC
        4. 推荐的知识信息，专利
    处理：
        1. 挖掘频繁技术组合
        2. 筛选与技术机会相关的频繁技术组合
        3. 设计概念方案
    """
    # Step 1: 挖掘频繁技术组合
    add_log_info(("FP-Growth", "Mining Frequent Technology Combinations"))
    _recommend_patent_cpc_list = []
    for _patent_info in _recommend_knowledge_patent.values():
        _patent_cpc_set = set(_patent_info['cpc'])
        _recommend_patent_cpc_list.append(list(_patent_cpc_set))

    _freq_items = fpgrowth(
        _recommend_patent_cpc_list,
        supp=3,
        zmin=2,
        zmax=20,
        target="m",
        report="s",
    )
    _freq_items = sorted(_freq_items, key=lambda _x: (_x[1], len(_x[0])), reverse=True)[:_tech_combination_top_k]

    # Step 2: 筛选与技术机会相关的频繁技术组合
    # Step 2.1: 批量解释技术组合中的CPC定义
    add_log_info(("CPC Interpreter", "Interpreting Technology Meanings in Frequent Technology Combinations"))
    _freq_item_cpc_set = set()
    for _item, _score in _freq_items:
        for _cpc in _item:
            _freq_item_cpc_set.add(_cpc)
    _freq_item_cpc_set = list(_freq_item_cpc_set)

    _freq_item_cpc_interpretations, _freq_item_cpc_interp_data = cpc_batch_interp(
        _freq_item_cpc_set,
        _requirement=_requirement,
        _cpc_type="cpc_group"
    )

    _freq_item_cpc_interp_dict = {}
    for _ind in range(len(_freq_item_cpc_interpretations)):
        _cpc = _freq_item_cpc_set[_ind]
        _freq_item_cpc_interp_dict[_cpc] = {
            "interp": _freq_item_cpc_interpretations[_ind],
            "data": _freq_item_cpc_interp_data[_ind],
        }

    # Step 2.2: 解释技术组合含义
    add_log_info(("Technology Combination Interpreter", "Analyzing Frequent Technology Combinations"))
    _tech_combination_analysis_data = []
    for _item, _score in _freq_items:
        _item_interp = []
        _item_data = []
        for _cpc in _item:
            _item_interp.append(_freq_item_cpc_interp_dict[_cpc]['interp'])
            _item_data.append(_freq_item_cpc_interp_dict[_cpc]['data'])

        _tech_combination_analysis_data.append({
            "technology_combination": _parser_tech_comb_interp(_item_interp, _item_data),
            "tech_combination_analyzer_format_instructions": tech_combination_analyzer_format_instructions,
        })

    _tech_combination_analysis_result = tech_combination_analyzer.batch(_tech_combination_analysis_data)

    for _ind in range(len(_freq_items)):
        _tech_combination_analysis_result[_ind]['technology_combination'] = _freq_items[_ind][0]

    # Step 2.3: 筛选与技术机会相关的频繁技术组合
    add_log_info(("Technology Combination Filter", "Filtering Technology Combinations Related to the Technology Opportunity"))
    _related_tech_combination_filter_data = {
        "objective": _requirement,
        "cpc1": _tech_opportunity['cpc1'],
        "cpc1_definition": _tech_opportunity['cpc1_definition'],
        "cpc1_technical_scope": _tech_opportunity['cpc1_technical_scope'],
        "cpc2": _tech_opportunity['cpc2'],
        "cpc2_definition": _tech_opportunity['cpc2_definition'],
        "cpc2_technical_scope": _tech_opportunity['cpc2_technical_scope'],
        "technology_opportunity_benefits": _tech_opportunity['discovery']["Interaction_Benefits"],
        "related_tech_combinations": _parser_tech_comb_filter(_tech_combination_analysis_result),
        "related_tech_combination_filter_format_instructions": related_tech_combination_filter_format_instructions
    }
    _filter_tech_combination_result = related_tech_combination_filter.invoke(_related_tech_combination_filter_data)

    # Step 3: 设计概念方案
    # Step 3.1: 相关CPC数据
    _related_cpc_interp_str = ""
    for _cpc in _recommend_knowledge_cpc:
        _related_cpc_interp_str += f"- {_cpc}: {_recommend_knowledge_cpc[_cpc]["Technical_Scope"]}\n\n"

    # Step 3.2: 相关技术组合数据
    _all_filter_tech_comb_list = []
    for _res in _filter_tech_combination_result['Filter_Results']:
        _all_filter_tech_comb_list.append(set(_res['Technology_Combination']))

    _all_filter_tech_combination_result = []
    for _comb in _all_filter_tech_comb_list:
        for _ind in range(len(_tech_combination_analysis_result)):
            if _comb == set(_tech_combination_analysis_result[_ind]['technology_combination']):
                _all_filter_tech_combination_result.append(_tech_combination_analysis_result[_ind])
                break

    _related_tech_comb_str = _parser_tech_comb_filter(_all_filter_tech_combination_result)

    # Step 3.3: 生成概念方案
    add_log_info(("Concept Solution Designer", "Designing Concept Solutions"))
    _concept_solution_generate_data = {
        "objective": _requirement,
        "cpc1": _tech_opportunity['cpc1'],
        "cpc1_definition": _tech_opportunity['cpc1_definition'],
        "cpc1_technical_scope": _tech_opportunity['cpc1_technical_scope'],
        "cpc2": _tech_opportunity['cpc2'],
        "cpc2_definition": _tech_opportunity['cpc2_definition'],
        "cpc2_technical_scope": _tech_opportunity['cpc2_technical_scope'],
        "technology_opportunity_benefits": _tech_opportunity['discovery']["Interaction_Benefits"],
        "related_cpcs": _related_cpc_interp_str,
        "related_tech_combinations": _related_tech_comb_str,
        "concept_solution_designer_format_instructions": concept_solution_designer_format_instructions
    }
    _concept_solution = concept_solution_designer.invoke(_concept_solution_generate_data)

    return _concept_solution
