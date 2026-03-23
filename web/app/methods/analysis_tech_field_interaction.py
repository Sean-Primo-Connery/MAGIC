import streamlit as st
from ...workflow.technology_trend_analysis import get_technology_trend_analysis
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from langchain.tools import StructuredTool
from pydantic import BaseModel
from ..utils.reset_info import reset_from_tech_field


def create_tech_field_interaction_analysis_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def analyze_tech_field_interaction():
        """
        从session_state中获取需求和选中的相关技术领域，使用技术交互分析器识别热门技术交互，并更新session_state
        :return:
        """
        add_log_info("***MAGIC*** is working with **Technology Trend Predictor**")
        # Step 0: 检查前置条件
        if not check_enabled("analyze_tech_field_interaction"):
            return "Insufficient information to analyze technology interactions. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?\n\n"

        # Step 1: 使用技术交互分析器识别热门技术交互
        _analysis_result, _ = get_technology_trend_analysis(
            st.session_state.solution_info["requirement"],
            st.session_state.solution_info["selected_field_cpc_subclass"],
            _interested_pair_top_k=st.session_state.filter_info["subclass_cpc_pair_top_k"]
        )

        # Step 2: 更新session_state中的信息
        add_log_info(f"Technology convergence trends analyzed. Found {len(_analysis_result)} hot technology convergence trends.")
        reset_from_tech_field()
        for _result in _analysis_result:
            st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"][_result['cpc_pair']] = _result

        # Step 3: 整理回复结果
        add_log_info("Preparing response with hot technology convergence trends.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Relevant Technology Field**: {', '.join(st.session_state.solution_info['selected_field_cpc_subclass'])}\n\nI have identified the following technology convergence trends:\n\n"
        for _key, _data in st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"].items():
            _response_str += f"- **{_key}**: {_data['analysis']['Integration_Potential']}\n\n"
        _response_str += "\nYou can select the technology convergence trends of interest from the toolbar on the right, or input **Help me filter relevant technology convergence trends**, and I will identify the most relevant ones for you."

        return _response_str

    tech_field_interaction_analysis_tool = StructuredTool.from_function(
        name="TechConvergenceTrendAnalyzer",
        func=analyze_tech_field_interaction,
        description=(
            "This tool is designed to analyze technology convergence trends among the relevant technology domains selected by the user.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests an analysis of relevant technology convergence trends, especially when the user inputs **Help me analyze technology convergence trends**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return tech_field_interaction_analysis_tool
