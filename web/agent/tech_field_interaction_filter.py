from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel
from typing import List
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)

from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda


# 技术领域交互过滤器回答框架
class TechFieldInteractionAnalysisResult(BaseModel):
    Tech_Field_Interaction: List[str]
    Reason: str


class TechFieldInteractionFilterResults(BaseModel):
    Filter_Results: List[TechFieldInteractionAnalysisResult]


tech_field_filter_output_parser = PydanticOutputParser(pydantic_object=TechFieldInteractionFilterResults)
tech_field_interaction_filter_format_instructions = tech_field_filter_output_parser.get_format_instructions()

# 技术领域交互过滤器提示词
tech_field_interaction_filter_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are a technology-convergence consultant with extensive patent-analysis experience, skilled at identifying technology field interaction that can both meet design requirements and foster innovation potential."
)
tech_field_interaction_filter_requirement = """
# Task:
1. Clearly understand the **Design Requirement**.
2. Comprehensively understand the interaction potential of **Relevant Technology Field Interaction**.
3. Identify and select 5–20 technology field interactions that both meet the design requirements and possess innovation potential.

# Design Requirement:
{objective}

# Relevant Technology Field Interaction:
{related_tech_field_interactions}

# Output:
For each selected technology field interaction, provide a dictionary containing:
- **Tech_Field_Interaction**: a list of CPC symbols representing the interacting technology fields,
- **Reason**: a one-sentence justification highlighting how this technology field interaction supports the design requirement.
Finally, place all the dictionaries into a list and return it.

{tech_field_interaction_filter_format_instructions}
"""
tech_field_filter_human_prompt = HumanMessagePromptTemplate.from_template(tech_field_interaction_filter_requirement)
tech_field_interaction_filter_prompt = ChatPromptTemplate.from_messages([tech_field_interaction_filter_system_prompt, tech_field_filter_human_prompt])

# 准备模型
tech_field_interaction_filter_llm = pre_llm(_model_type=config.TECH_FIELD_INTERACTION_FILTER_MODEL)

# 组合技术领域交互过滤器
json_corrector_for_tech_field_interaction_filter = json_corrector | tech_field_filter_output_parser
robust_tech_field_interaction_filter_parser = (
    RunnableLambda(lambda txt: tech_field_filter_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_tech_field_interaction_filter]
    )
)
to_dict = RunnableLambda(lambda res: res.model_dump())

tech_field_interaction_filter = tech_field_interaction_filter_prompt | tech_field_interaction_filter_llm | robust_tech_field_interaction_filter_parser | to_dict
