from ..methods.process_requirement import create_requirement_process_tool
from ..methods.filter_tech_fields import create_tech_field_filter_tool
from ..methods.analysis_tech_field_interaction import create_tech_field_interaction_analysis_tool
from ..methods.filter_tech_field_interaction import create_tech_field_interaction_filter_tool
from ..methods.analysis_tech_opportunity import create_tech_opportunity_analysis_tool
from ..methods.filter_tech_opportunity import create_tech_opportunity_filter_tool
from ..methods.recommend_knowledge import create_knowledge_recommendation_tool
from ..methods.filter_recommend_cpc import create_recommend_cpc_filter_tool
from ..methods.filter_recommend_patent import create_recommend_patent_filter_tool
from ..methods.design_concept_solution import create_concept_solution_design_tool
from ..methods.get_cpc_info import get_cpc_info_tool
from ..methods.get_patent_info import get_patent_info_tool
from ..methods.get_solution_info import get_solution_info_tool
from ..methods.retrieve_related_info import create_related_info_tool


def pre_tools():
    return [
        create_requirement_process_tool(),
        create_tech_field_filter_tool(),
        create_tech_field_interaction_analysis_tool(),
        create_tech_field_interaction_filter_tool(),
        create_tech_opportunity_analysis_tool(),
        create_tech_opportunity_filter_tool(),
        create_knowledge_recommendation_tool(),
        create_recommend_cpc_filter_tool(),
        create_recommend_patent_filter_tool(),
        create_concept_solution_design_tool(),
        get_cpc_info_tool(),
        get_patent_info_tool(),
        get_solution_info_tool(),
        create_related_info_tool()
    ]
