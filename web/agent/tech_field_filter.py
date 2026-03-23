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


# 技术领域筛选器回答框架
class TechFieldAnalysisResult(BaseModel):
    Tech_Field: str
    Reason: str


class TechFieldFilterResults(BaseModel):
    Filter_Results: List[TechFieldAnalysisResult]


tech_field_filter_output_parser = PydanticOutputParser(pydantic_object=TechFieldFilterResults)
tech_field_filter_format_instructions = tech_field_filter_output_parser.get_format_instructions()

# 技术领域筛选器提示词
tech_field_filter_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in analyzing technology correlations, skilled at identifying which technology fields are related to specific design requirements."
)
tech_field_filter_requirement = """
# Task:
1. Clearly understand the **Design Requirement**.
2. Comprehensively understand the technology scope of the **Relevant Technology Field**.
3. Identify and select 5–20 technology fields that are relevant to the design requirement.

# Design Requirement:
{objective}

# Relevant Technology Field:
{related_tech_fields}

# Output:
For each selected technology field, provide a dictionary containing:
- **Tech_Field**: the CPC symbol only, with no additional explanation.
- **Reason**: a one-sentence justification highlighting how this technology field supports the design requirement.
Finally, place all the dictionaries into a list and return it.

{tech_field_filter_format_instructions}
"""
tech_field_filter_human_prompt = HumanMessagePromptTemplate.from_template(tech_field_filter_requirement)
tech_field_filter_prompt = ChatPromptTemplate.from_messages([tech_field_filter_system_prompt, tech_field_filter_human_prompt])

# 准备模型
tech_field_filter_llm = pre_llm(_model_type=config.TECH_FIELD_FILTER_MODEL)

# 组合技术领域筛选器
json_corrector_for_tech_field_filter = json_corrector | tech_field_filter_output_parser
robust_tech_field_filter_parser = (
    RunnableLambda(lambda txt: tech_field_filter_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_tech_field_filter]
    )
)
to_dict = RunnableLambda(lambda res: res.model_dump())

tech_field_filter = tech_field_filter_prompt | tech_field_filter_llm | robust_tech_field_filter_parser | to_dict
