import streamlit as st
from ...workflow.concept_solution_design import get_concept_solution
from ..utils.log_info_load import add_log_info
from ..utils.check_info import check_enabled
from langchain.tools import StructuredTool
from pydantic import BaseModel


def create_concept_solution_design_tool():

    class NoArgs(BaseModel):
        """占位模型；没有字段表示工具不需要输入。"""
        pass

    def design_concept_solution():
        """
        从session_state中获取需求和相关推荐知识，使用概念方案设计器设计概念方案，并更新session_state
        """
        add_log_info("***MAGIC*** is working with **Concept Solution Designer**")
        # Step 0: 检查前置条件
        if not check_enabled("design_conceptual_solution"):
            return "Insufficient information to recommend related knowledge. Please check:\n\n- Have you provided your requirement?\n\n- Have you filtered the relevant technology fields?？\n\n- Have you already analyzed the technology convergence trends?\n\n- Have you already filtered the relevant technology convergence trends?\n\n- Have you already identified potential technology opportunities?\n\n- Have you already selected a technology opportunities?\n\n- Have you already recommended related knowledge?\n\n- Have you already filtered the recommended knowledge?\n\n"

        # Step 1: 从session_state中获取相关信息
        _requirement = st.session_state.solution_info["requirement"]

        _selected_tech_opportunity = st.session_state.solution_info["selected_tech_opportunity"]
        _tech_opportunity = st.session_state.solution_info["tech_opportunity"][_selected_tech_opportunity]

        _selected_recommend_cpc = st.session_state.solution_info["selected_recommend_cpc"]
        _recommend_cpc_dict = {}
        for _cpc, _data in st.session_state.solution_info["knowledge_recommendation_cpc"].items():
            if _cpc in _selected_recommend_cpc:
                _recommend_cpc_dict[_cpc] = _data

        _selected_recommend_patent = st.session_state.solution_info["selected_recommend_patent"]
        _recommend_patent_dict = {}
        for _patent, _data in st.session_state.solution_info["knowledge_recommendation_patent"].items():
            if _patent in _selected_recommend_patent:
                _recommend_patent_dict[_patent] = _data

        # Step 2: 使用概念方案设计器设计概念方案
        add_log_info(("Concept Solution Designer", f"Designing Concept Solutions for Requirement <{_requirement}>"))
        _concept_solutions = get_concept_solution(
            _requirement,
            _tech_opportunity,
            _recommend_cpc_dict,
            _recommend_patent_dict,
            st.session_state.filter_info["filter_tech_comb_top_k"]
        )

        # Step 3: 更新session_state中的信息
        st.session_state.solution_info["conceptual_design_proposal"] = _concept_solutions

        # Step 4: 整理回复结果
        add_log_info("Preparing response with the designed concept solutions.")
        _response_str = f"Focusing on:\n\n  **Design Requirement**: {st.session_state.solution_info['requirement']}\n\n  **Selected Technology Opportunity**: {st.session_state.solution_info['selected_tech_opportunity']}\n\nI have designed the following concept solution based on your requirements:\n\n"
        _response_str += f"##### {_concept_solutions['Title']}\n\n"
        _response_str += f"**Overview**: {_concept_solutions['Overview']}\n\n"
        for _modul in _concept_solutions['Function_Modules']:
            _response_str += f"###### {_modul['Module_Name']}\n\n"
            _response_str += f"**Function**: {_modul['Function']}\n\n"
            _response_str += f"**Working Principle**: {_modul['Working_Principle']}\n\n"
            _response_str += f"**Technology Role**:\n\n"
            for _role in _modul['Technology_Role']:
                _response_str += f"- {_role}: {_modul['Technology_Role'][_role]}\n\n"
        _response_str += "\nYou can view and modify the detailed conceptual design proposal in the right-hand toolbar."

        return _response_str

    concept_solution_design_tool = StructuredTool.from_function(
        name="ConceptSolutionDesigner",
        func=design_concept_solution,
        description=(
            "This tool is designed to design conceptual solutions.\n"
            "This tool requires no input parameters and can be invoked directly.\n"
            "This tool should be used if and only if the user requests to design a conceptual solution, especially when the user inputs **Help me design a conceptual solution**\n"
        ),
        args_schema=NoArgs,
        return_direct=True
    )

    return concept_solution_design_tool
