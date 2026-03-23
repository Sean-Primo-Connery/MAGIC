import streamlit as st
from ...workflow.related_tech_opportunity_filter import get_related_tech_opportunity_from_requirement
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from ..utils.reset_info import reset_from_tech_opportunity
from langchain.tools import StructuredTool
from pydantic import BaseModel


def _check_pair_in_tech_opportunity(_pair):
    if tuple(_pair) in st.session_state.solution_info["tech_opportunity"]:
        return tuple(_pair)
    elif (_pair[1], _pair[0]) in st.session_state.solution_info["tech_opportunity"]:
        return tuple((_pair[1], _pair[0]))
    else:
        return False


def create_tech_opportunity_filter_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def filter_tech_opportunity():
        """
        从session_state中获取需求和选中的技术交互，使用技术机会筛选器识别与需求相关的技术机会，并更新session_state
        :return:
        """
        add_log_info("***MAGIC*** is working with **Technology Opportunity Filter**")
        # Step 0: 检查前置条件
        if not check_enabled("filter_tech_opportunity"):
            return "Insufficient information to analyze technology opportunities. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n- Have you already filtered the relevant technology convergence trends?\n\n- Have you already identified potential technology opportunities?\n\n"

        # Step 1: 从session_state中获取需求和选中的技术交互
        _requirement = st.session_state.solution_info["requirement"]
        _tech_opportunity = list(st.session_state.solution_info["tech_opportunity"].values())
        _tech_opportunity_data = list(st.session_state.solution_info["tech_opportunity"].values())

        # Step 2: 使用技术机会筛选器识别与需求相关的技术机会
        add_log_info(("Technology Opportunity Filter", f"Filtering Related Technology Opportunities for Requirement <{_requirement}>"))
        _related_tech_opportunities = get_related_tech_opportunity_from_requirement(_requirement, _tech_opportunity, _tech_opportunity_data)

        # Step 3: 更新session_state中的信息
        reset_from_tech_opportunity()
        st.session_state.solution_info["selected_tech_opportunity"] = ""
        _selected_opportunities = _check_pair_in_tech_opportunity(_related_tech_opportunities["Technology_Opportunity"])
        st.session_state.solution_info["selected_tech_opportunity"] = _selected_opportunities

        # Step 4: 整理回复结果
        add_log_info("Preparing response with the filtered technology opportunity.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Selected Technology Convergence Trends**: {', '.join([str(pair) for pair in st.session_state.solution_info['selected_tech_trend_cpc_subclass_pair']])}\n\nI believe the following technology opportunity is relevant to your requirements:\n\n"
        _response_str += f"**{_selected_opportunities}**: {_related_tech_opportunities['Reason']}\n\n"
        _response_str += "\nYou can reselect the technology opportunities in the right-hand toolbar, or input **Recommend some relevant knowledge to me**, and I will recommend related knowledge for you."

        st.session_state.best_designer_help_mark["filter_tech_opportunity"] = True

        return _response_str

    tech_opportunity_filter_tool = StructuredTool.from_function(
        name="TechOpportunityFilter",
        func=filter_tech_opportunity,
        description=(
            "This tool is designed to filter potential technology opportunities.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests a filtering of relevant technology opportunities, especially when the user inputs **Help me filter relevant technology opportunities**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return tech_opportunity_filter_tool
