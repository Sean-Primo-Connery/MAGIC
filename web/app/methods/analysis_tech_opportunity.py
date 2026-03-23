import streamlit as st
from ...workflow.technology_opportunity_discovery import get_technology_opportunity
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from langchain.tools import StructuredTool
from pydantic import BaseModel
from ..utils.reset_info import reset_from_tech_interaction


def create_tech_opportunity_analysis_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def analyze_tech_opportunity():
        """
        从session_state中获取需求和选中的技术交汇趋势，使用技术机会发现器识别潜在技术机会，并更新session_state
        :return:
        """
        add_log_info("***MAGIC*** is working with **Technology Opportunity Identifier**")
        # Step 0: 检查前置条件
        if not check_enabled("discovery_tech_opportunity"):
            return "Insufficient information to analyze technology opportunities. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n- Have you already filtered the relevant technology convergence trends?\n\n"

        # Step 1: 使用技术机会发现器识别潜在技术机会
        _tech_opportunity, _tech_opportunity_data = get_technology_opportunity(
            st.session_state.solution_info["requirement"],
            st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"],
            _interested_pair_top_k=st.session_state.filter_info["tech_opportunity_top_k"]
        )

        # Step 2: 更新session_state中的信息
        add_log_info(f"Technology opportunities discovered. Found {len(_tech_opportunity)} potential technology opportunities.")
        reset_from_tech_interaction()
        for _opportunity, _data in zip(_tech_opportunity, _tech_opportunity_data):
            _fused_data = {**_opportunity, **_data}
            st.session_state.solution_info["tech_opportunity"][_fused_data['cpc_pair']] = _fused_data

        # Step 3: 整理回复结果
        add_log_info("Preparing response with potential technology opportunities.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Selected Technology Convergence Trends**: {', '.join([str(pair) for pair in st.session_state.solution_info['selected_tech_trend_cpc_subclass_pair']])}\n\nI have identified the following potential technology opportunities:\n\n"
        for _key, _data in st.session_state.solution_info["tech_opportunity"].items():
            _response_str += f"- **{_key}**: {_data['discovery']["Interaction_Benefits"]}\n\n"
        _response_str += "\nYou can select the technology opportunities of interest from the toolbar on the right, or input **Help me filter relevant technology opportunities**, and I will identify the most relevant ones for you."

        return _response_str

    tech_opportunity_analysis_tool = StructuredTool.from_function(
        name="TechOpportunityDiscoverer",
        func=analyze_tech_opportunity,
        description=(
            "This tool is designed to discover potential technology opportunities.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests an analysis of relevant technology opportunities, especially when the user inputs **Help me identify technology opportunities**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return tech_opportunity_analysis_tool
