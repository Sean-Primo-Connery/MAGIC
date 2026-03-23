import streamlit as st
from langchain.tools import StructuredTool
from pydantic import BaseModel, Field
from ..utils.log_info_load import add_log_info


def get_solution_info_tool():
    class _SolutionInfoArgs(BaseModel):
        info_type: str = Field(
            ...,
            description="The type of solution information to retrieve. Options include 'requirement', 'tech_field', 'tech_trend', 'tech_opportunity', 'concept_solution'.",
            examples=[
                "requirement",
                "tech_field",
                "tech_trend",
                "tech_opportunity",
                "concept_solution"
            ]
        )

    def get_solution_info(info_type: str):
        """
        检索并返回指定类型的解决方案信息。
        :param info_type: 信息类型
        :return: 相关信息
        """
        add_log_info(("Solution Info Retriever", f"Retrieving Information for Type: {info_type}"))
        # Requirement
        if info_type == "requirement":
            return st.session_state.solution_info.get("requirement", "No requirement information available.")

        # Tech Field
        elif info_type == "tech_field":
            if not st.session_state.solution_info["related_field_cpc_subclass"]:
                return "No technology field information available."
            elif not st.session_state.solution_info["selected_field_cpc_subclass"]:
                return "No technology fields have been selected."
            else:
                _tech_fields_info = []
                for _tech_field in st.session_state.solution_info["selected_field_cpc_subclass"]:
                    _tech_fields_info.append(st.session_state.solution_info["related_field_cpc_subclass"][_tech_field])

                _tech_fields_info_str = "Currently selected technology fields include:\n\n"
                for _field in _tech_fields_info:
                    _tech_fields_info_str += f"**{_field['cpc']}**: {_field['cpc_definition']}\n\n"
                    _tech_fields_info_str += f"Technology Scope: {_field['Technical_Scope']}\n\n"
                    _tech_fields_info_str += f"Related Child CPCs: \n\n{_field['cpc_children']}\n\n"
                    _tech_fields_info_str += "\n"
                return _tech_fields_info_str

        # Tech Trend
        elif info_type == "tech_trend":
            if not st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"]:
                return "No technology trend interaction information available."
            elif not st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]:
                return "No technology trend interactions have been selected."
            else:
                _tech_trends_info = []
                for _tech_trend in st.session_state.solution_info["selected_tech_trend_cpc_subclass_pair"]:
                    _tech_trends_info.append(st.session_state.solution_info["hot_tech_trend_cpc_subclass_pair"][_tech_trend])

                _tech_trends_info_str = "Currently selected technology trends include:\n\n"
                for _trend in _tech_trends_info:
                    _tech_trends_info_str += f"**{_trend['cpc_pair']}**: {_trend['analysis']['Integration_Potential']}\n\n"
                    _tech_trends_info_str += "\n"
                return _tech_trends_info_str

        # Tech Opportunity
        elif info_type == "tech_opportunity":
            if not st.session_state.solution_info["tech_opportunity"]:
                return "No technology opportunity information available."
            elif not st.session_state.solution_info["selected_tech_opportunity"]:
                return "No technology opportunity has been selected."
            else:
                _tech_opportunities_info = st.session_state.solution_info["tech_opportunity"][st.session_state.solution_info["selected_tech_opportunity"]]

                _tech_opportunities_info_str = f"Currently selected technology opportunity is:\n\n"
                _tech_opportunities_info_str += f"**Technology Opportunity**: {st.session_state.solution_info["selected_tech_opportunity"]}\n\n"
                _tech_opportunities_info_str += f"**Benefits**: {_tech_opportunities_info['discovery']['Interaction_Benefits']}\n\n"
                _tech_opportunities_info_str += f"**Interaction Opportunities**:\n\n"
                for _opportunity in _tech_opportunities_info['discovery']['Interaction_Opportunities']:
                    _tech_opportunities_info_str += f"- {_opportunity}\n"
                return _tech_opportunities_info_str

        # Conceptual Solution
        elif info_type == "concept_solution":
            if not st.session_state.solution_info.get("conceptual_design_proposal", {}):
                return "No conceptual design proposal information available."
            else:
                _concept_solution_info = st.session_state.solution_info["conceptual_design_proposal"]

                _concept_solution_info_str = f"Currently concept solution is:\n\n"
                _concept_solution_info_str += f"**Title**: {_concept_solution_info['Title']}\n\n"
                _concept_solution_info_str += f"**Overview**: {_concept_solution_info['Overview']}\n\n"
                for _module in _concept_solution_info["Function_Modules"]:
                    _concept_solution_info_str += f"**Function Module - {_module['Module_Name']}**:\n\n"
                    _concept_solution_info_str += f"  Function: {_module['Function']}\n"
                    _concept_solution_info_str += f"  Working Principle: {_module['Working_Principle']}\n"
                    for _role in _module['Technology_Role']:
                        _concept_solution_info_str += f"    - {_role}: {_module['Technology_Role'][_role]}\n"
                    _concept_solution_info_str += "---"
                return _concept_solution_info_str
        else:
            return "Invalid info_type specified."

    solution_info_tool = StructuredTool.from_function(
        name="get_solution_info",
        func=get_solution_info,
        description=(
            "This tool is used to retrieve data related to conceptual solution.\n"
            "Based on your understanding, please generate a 'info_type' parameter required by the tool. These parameters include: 'requirement', 'tech_field', 'tech_trend', 'tech_opportunity', and 'concept_solution'.\n"
            "When the input parameter is 'requirement', the tool returns data related to design requirements.\n"
            "When the input parameter is 'tech_field', the tool returns data related to technology fields.\n"
            "When the input parameter is 'tech_trend', the tool returns data related to technology trends.\n"
            "When the input parameter is 'tech_opportunity', the tool returns data related to technology opportunities.\n"
            "When the input parameter is 'concept_solution', the tool returns data related to conceptual design proposals.\n"
            "Please use this tool to obtain the required information."
        ),
        args_schema=_SolutionInfoArgs,
        return_direct=False
    )

    return solution_info_tool
