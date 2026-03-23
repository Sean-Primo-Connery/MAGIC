from ..agent.related_cpc_filter import related_cpcs_filter, related_cpcs_filter_format_instructions


def _parser_recommend_cpc_tech_scope(_recommend_cpc):
    """
    将推荐CPC的解释数据解析为字符串
    """
    _tech_scope_str = ""
    for _cpc in _recommend_cpc:
        _tech_scope_str += f"- {_cpc}: {_recommend_cpc[_cpc]['Technical_Scope']}\n\n"
    return _tech_scope_str


def get_related_recommend_cpc_from_requirement(_requirement: str, _tech_opportunities: dict, _recommend_cpc: dict):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶路线规划"
        2. 技术机会信息
        3. 推荐的CPC信息
    处理：
        1. 准备related_cpcs_filter输入数据
        2. 使用相关CPC过滤器识别与需求相关的推荐CPC
    """
    # Step 1: 准备related_cpcs_filter输入数据
    _related_cpc_filter_data = {
        "objective": _requirement,
        "cpc1": _tech_opportunities['cpc1'],
        "cpc1_definition": _tech_opportunities['cpc1_definition'],
        "cpc1_technical_scope": _tech_opportunities['cpc1_technical_scope'],
        "cpc2": _tech_opportunities['cpc2'],
        "cpc2_definition": _tech_opportunities['cpc2_definition'],
        "cpc2_technical_scope": _tech_opportunities['cpc2_technical_scope'],
        "technology_opportunity_benefits": _tech_opportunities['discovery']["Interaction_Benefits"],
        "related_cpcs": _parser_recommend_cpc_tech_scope(_recommend_cpc),
        "related_cpcs_filter_format_instructions": related_cpcs_filter_format_instructions
    }

    # Step 2: 使用相关CPC过滤器识别与需求相关的推荐CPC
    _related_recommend_cpc = related_cpcs_filter.invoke(_related_cpc_filter_data)
    return _related_recommend_cpc
