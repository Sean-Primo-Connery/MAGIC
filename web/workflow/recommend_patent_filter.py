from ..agent.related_patent_filter import related_patent_filter, related_patents_filter_format_instructions


def _parser_recommend_patent_title_abstract(_recommend_patent):
    """
    将推荐专利的标题和摘要解析为字符串
    """
    _patent_info_str = ""
    for _patent in _recommend_patent:
        _patent_info_str += f"- {_patent}: {_recommend_patent[_patent]["title"]}\n\n"
        _patent_info_str += f"**Abstract**: {_recommend_patent[_patent]['abstract']}\n\n"
    return _patent_info_str


def get_related_recommend_patent_from_requirement(_requirement: str, _tech_opportunities: dict, _recommended_patent: dict):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶车辆信息处理"
        2. 技术机会信息
        3. 推荐的专利信息
    处理：
        1. 准备related_patent_filter输入数据
        2. 使用相关专利过滤器过滤推荐专利
    """
    # Step 1: 准备related_patent_filter输入数据
    _related_patent_filter_data = {
        "objective": _requirement,
        "cpc1": _tech_opportunities['cpc1'],
        "cpc1_definition": _tech_opportunities['cpc1_definition'],
        "cpc1_technical_scope": _tech_opportunities['cpc1_technical_scope'],
        "cpc2": _tech_opportunities['cpc2'],
        "cpc2_definition": _tech_opportunities['cpc2_definition'],
        "cpc2_technical_scope": _tech_opportunities['cpc2_technical_scope'],
        "technology_opportunity_benefits": _tech_opportunities['discovery']["Interaction_Benefits"],
        "related_patents": _parser_recommend_patent_title_abstract(_recommended_patent),
        "related_patents_filter_format_instructions": related_patents_filter_format_instructions
    }

    # Step 2: 使用相关专利过滤器过滤推荐专利
    _filter_patent_result = related_patent_filter.invoke(_related_patent_filter_data)
    return _filter_patent_result
