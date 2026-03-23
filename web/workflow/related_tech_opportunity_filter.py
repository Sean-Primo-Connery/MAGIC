from ..agent.tech_opportunity_filter import tech_opportunity_filter, tech_opportunity_filter_format_instructions


def _parser_tech_opportunity_potential(_tech_opportunities, _tech_opportunity_data):
    _tech_opportunity_potential_str = ""
    for _res, _data in zip(_tech_opportunities, _tech_opportunity_data):
        _tech_opportunity_potential_str += f"Technology_Opportunity: {_res['cpc_pair']}\n"
        _tech_opportunity_potential_str += f"Interaction_Benefits: {_res['discovery']['Interaction_Benefits']}\n"
        for _io in _res['discovery']['Interaction_Opportunities']:
            _tech_opportunity_potential_str += f"- {_io}\n"
        _tech_opportunity_potential_str += "\n"
    return _tech_opportunity_potential_str


def get_related_tech_opportunity_from_requirement(_requirement, _tech_opportunities, _tech_opportunity_data):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶路线规划"
        2. 技术机会分析结果
        3. 技术机会数据
    处理：
        1. 准备tech_opportunity_filter输入数据
        2. 使用技术机会过滤器识别与需求相关的技术机会
    """
    # Step 1: 准备tech_opportunity_filter输入数据
    _related_tech_opportunities_potential = _parser_tech_opportunity_potential(_tech_opportunities, _tech_opportunity_data)
    _tech_opportunity_filter_input_data = {
        "objective": _requirement,
        "related_tech_opportunities": _related_tech_opportunities_potential,
        "tech_opportunity_filter_format_instructions": tech_opportunity_filter_format_instructions
    }

    # Step 2: 使用技术机会过滤器识别与需求相关的技术机会
    _related_tech_opportunity = tech_opportunity_filter.invoke(_tech_opportunity_filter_input_data)
    return _related_tech_opportunity
