import streamlit as st
from ...workflow.related_tech_field_interaction_filter import get_related_tech_field_interaction_from_requirement
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from ..utils.reset_info import reset_from_tech_interaction
from langchain.tools import StructuredTool
from pydantic import BaseModel


def _check_pair_in_hot_trend(_pair):
    if tuple(_pair) in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
        return tuple(_pair)
    elif (_pair[1], _pair[0]) in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
        return tuple((_pair[1], _pair[0]))
    else:
        return False


def create_tech_field_interaction_filter_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def filter_tech_field_interaction():
        """
        从session_state中获取需求和选中的相关技术领域，使用技术交互筛选器识别与需求相关的技术交互，并更新session_state
        :return:
        """
        add_log_info("***MAGIC*** is working with **Technology Trend Filter**")
        # Step 0: 检查前置条件
        if not check_enabled("filter_tech_field_interaction"):
            return "Insufficient information to analyze technology interactions. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n"

        # Step 1: 从session_state中获取需求和选中的相关技术领域
        _requirement = st.session_state.solution_info["requirement"]
        _trend_analysis = list(st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"].values())

        # Step 2: 使用技术交互筛选器识别与需求相关的技术交互
        add_log_info(("Technology Trend Filter", f"Filtering Related Technology Convergence Trends for Requirement <{_requirement}>"))
        _related_tech_field_interactions = get_related_tech_field_interaction_from_requirement(_requirement, _trend_analysis)
        _related_tech_field_interactions = _related_tech_field_interactions.get("Filter_Results", [])

        # Step 3: 更新session_state中的信息
        add_log_info(f"Related Technology Convergence Trend Filtered. Found {len(_related_tech_field_interactions)} relevant technology Convergence trends.")
        reset_from_tech_interaction()
        st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"] = []
        for _data in _related_tech_field_interactions:
            _selected_pair = _check_pair_in_hot_trend(_data['Tech_Field_Interaction'])
            if _selected_pair:
                st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"].append(_selected_pair)

        # Step 4: 整理回复结果
        add_log_info("Preparing response with filtered technology convergence trend.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Relevant Technology Field**: {', '.join(st.session_state.solution_info['selected_field_cpc_subclass'])}\n\nI believe the following technology convergence trends are relevant to your requirements:\n\n"
        for _data in _related_tech_field_interactions:
            _selected_pair = _check_pair_in_hot_trend(_data['Tech_Field_Interaction'])
            if _selected_pair:
                _response_str += f"- **{_selected_pair}**: {_data['Reason']}\n\n"
        _response_str += "\nYou can reselect the technology convergence trends in the right-hand toolbar, or input **Help me identify technology opportunities**, and I will explore potential technology opportunities for you."

        st.session_state.best_designer_help_mark["filter_tech_field_interaction"] = True

        return _response_str

    tech_field_interaction_filter_tool = StructuredTool.from_function(
        name="TechConvergenceTrendFilter",
        func=filter_tech_field_interaction,
        description=(
            "This tool is used to filter the technology convergence trends most relevant to the user's requirements.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests to filter relevant technology convergence trends, particularly when the user inputs **Help me filter relevant technology convergence trends**.\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return tech_field_interaction_filter_tool

