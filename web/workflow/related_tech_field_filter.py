from ..agent.tech_field_filter import tech_field_filter, tech_field_filter_format_instructions


def _parser_tech_field_scope(_interpretations, _interp_data):
    _tech_field_scope = ""
    for _interp, _data in zip(_interpretations, _interp_data):
        _tech_field_scope += f"CPC: {_data['cpc']}\n"
        _tech_field_scope += f"Technology Scope: {_interp['Technical_Scope']}\n"
    return _tech_field_scope


def get_related_tech_field_from_requirement(_requirement, _cpc_interpretations, _interp_data):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶路线规划"
        2. CPC解释结果
        3. CPC解释数据
    处理：
        1. 准备tech_field_filter输入数据
        2. 使用技术领域筛选器识别与需求相关的技术领域
    """
    # Step 1: 准备tech_field_filter输入数据
    _related_tech_fields_scope = _parser_tech_field_scope(_cpc_interpretations, _interp_data)
    _tech_field_filter_input_data = {
        "objective": _requirement,
        "related_tech_fields": _related_tech_fields_scope,
        "tech_field_filter_format_instructions": tech_field_filter_format_instructions
    }

    # Step 2: 使用技术领域筛选器识别与需求相关的技术领域
    _related_tech_fields = tech_field_filter.invoke(_tech_field_filter_input_data)
    return _related_tech_fields
