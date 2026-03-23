from ..tool.tool_construct.ttd import get_tech_trend_ranking
from ..agent.cpc_interpreter import get_all_cpc_from_pairs, cpc_batch_interp
from ..agent.tech_field_interaction_analyzer import tech_field_interaction_analyzer, tech_field_interaction_format_instructions
from ..app.utils.log_info_load import add_log_info


def get_technology_trend_analysis(_requirement: str, _interested_subclass_list: list, _interested_pair_top_k: int = 10):
    """
    输入：
        1. 用户的需求（自然语言），例如"自动驾驶车辆信息处理"
        2. 关注的技术领域，如["B60W", "G08G", "G06F"]
        3. 关注的技术领域对的数量上限，例如10
    处理：
        1. 使用技术趋势预测模型对关注的技术领域进行评分和排序
        2. 汇总所有的CPC_subclass
        3. 批量翻译CPC_subclass
        4. 整理CPC_subclass解释结果
        5. 构建技术领域交互分析器的输入数据
        6. 使用技术领域交互分析器对排名前K的技术领域对进行批量分析
        7. 处理并返回结果
    """
    # Step 1: 使用技术趋势预测模型对关注的技术领域进行评分和排序
    add_log_info(("Technology Trend Predictor", "Ranking Interested Technology Convergence Trends"))
    _ranked_results = get_tech_trend_ranking(_interested_subclass_list)
    _ranked_results = _ranked_results[:_interested_pair_top_k]

    # Step 2: 汇总所有的CPC_subclass
    _cpc_subclass_pairs = [pair for pair, score in _ranked_results]
    _cpc_subclass_list = get_all_cpc_from_pairs(_cpc_subclass_pairs)

    # Step 3: 批量翻译CPC_subclass
    add_log_info(("CPC Interpreter", "Interpreting Technology Fields"))
    _cpc_interpretations, _interp_data = cpc_batch_interp(_cpc_subclass_list, _requirement, _cpc_type="cpc_subclass")
    _cpc_interpretations = [_interp['Technical_Scope'] for _interp in _cpc_interpretations]

    # Step 4: 整理CPC_subclass解释结果
    _cpc_info_dict = {}
    for _cpc, _data, _interp in zip(_cpc_subclass_list, _interp_data, _cpc_interpretations):
        _cpc_info_dict[_cpc] = {
            "definition": _data["cpc_definition"],
            "children": _data["cpc_children"],
            "technical_scope": _interp,
        }

    # Step 5: 构建技术领域交互分析器的输入数据
    _tech_trend_analysis_data = []
    for (_cpc1, _cpc2), _score in _ranked_results:
        _tech_trend_analysis_data.append({
            "objective": _requirement,
            "cpc1": _cpc1,
            "cpc1_definition": _cpc_info_dict[_cpc1]['definition'],
            "cpc1_technical_scope": _cpc_info_dict[_cpc1]['technical_scope'],
            "cpc1_children": _cpc_info_dict[_cpc1]['children'],
            "cpc2": _cpc2,
            "cpc2_definition": _cpc_info_dict[_cpc2]['definition'],
            "cpc2_technical_scope": _cpc_info_dict[_cpc2]['technical_scope'],
            "cpc2_children": _cpc_info_dict[_cpc2]['children'],
            "tech_field_interaction_format_instructions": tech_field_interaction_format_instructions,
        })

    # Step 6: 使用技术领域交互分析器对排名前K的技术领域对进行批量分析
    add_log_info(("Technology Field Convergence Interpreter", "Analyzing the Potential of Technology Field Convergence"))
    _tech_trend_analyses = tech_field_interaction_analyzer.batch(_tech_trend_analysis_data)

    # Step 7: 处理并返回结果
    _return_data = []
    for (_cpc_pair, _score), _analysis in zip(_ranked_results, _tech_trend_analyses):
        _return_data.append({
            "cpc_pair": _cpc_pair,
            "score": _score,
            "analysis": _analysis,
        })

    return _return_data, _tech_trend_analysis_data


if __name__ == "__main__":
    requirement = "Automated driving route planning"
    interested_subclass_list = ["B60W", "G08G", "B62D", "B60Y"]
    top_k = 3
    result, tech_trend_analysis_data = get_technology_trend_analysis(requirement, _interested_subclass_list=interested_subclass_list, _interested_pair_top_k=top_k)
    for res in result:
        print(f"技术领域对: {res['cpc_pair']} - 预测评分: {res['score']:.4f}")
        print("-" * 50)
        print(f"Integration_Potential: {res['analysis']['Integration_Potential']}")
        print("="*50)

    for data in tech_trend_analysis_data:
        print(data)
        print("="*50)
