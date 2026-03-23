from ..agent.tech_field_interaction_filter import tech_field_interaction_filter, tech_field_interaction_filter_format_instructions


def _parser_tech_field_interaction_potential(_trend_analysis):
    _tech_field_interaction_potential_str = ""
    for _res in _trend_analysis:
        _tech_field_interaction_potential_str += f"Tech_Field_Interaction: {_res['cpc_pair']}\n"
        _tech_field_interaction_potential_str += f"Integration_Potential: {_res['analysis']['Integration_Potential']}\n\n"
    return _tech_field_interaction_potential_str


def get_related_tech_field_interaction_from_requirement(_requirement, _trend_analysis):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶路线规划"
        2. 技术领域交互潜力分析结果
    处理：
        1. 准备tech_field_interaction_filter输入数据
        2. 使用技术领域交互过滤器识别与需求相关的技术领域交互
    """
    # Step 1: 准备tech_field_interaction_filter输入数据
    _related_tech_field_interactions_potential = _parser_tech_field_interaction_potential(_trend_analysis)
    _tech_field_interaction_filter_input_data = {
        "objective": _requirement,
        "related_tech_field_interactions": _related_tech_field_interactions_potential,
        "tech_field_interaction_filter_format_instructions": tech_field_interaction_filter_format_instructions
    }

    # Step 2: 使用技术领域交互过滤器识别与需求相关的技术领域交互
    _related_tech_field_interactions = tech_field_interaction_filter.invoke(_tech_field_interaction_filter_input_data)
    return _related_tech_field_interactions
