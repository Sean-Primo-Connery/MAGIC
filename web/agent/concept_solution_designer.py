from langchain.output_parsers import PydanticOutputParser
from pydantic import BaseModel
from typing import List, Dict
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda


# 概念方案设计师回答框架
class FunctionModuleResult(BaseModel):
    Module_Name: str
    Related_CPCs: List[str]
    Function: str
    Working_Principle: str
    Technology_Role: Dict[str, str]


class ConceptSolutionResult(BaseModel):
    Function_Modules: List[FunctionModuleResult]
    Overview: str
    Title: str


concept_solution_designer_output_parser = PydanticOutputParser(pydantic_object=ConceptSolutionResult)
concept_solution_designer_format_instructions = concept_solution_designer_output_parser.get_format_instructions()


# 概念方案设计师提示词
concept_solution_designer_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in technology innovation and concept solution design, skilled at creating innovative solutions that leverage the convergence of multiple technologies to address specific needs."
)
concept_solution_designer_requirement = """
# Task:
1. Under the design requirements defined by {objective}, develop a deep understanding of the **Innovation Opportunity** and the technology implications of the **Relevant Technologies** and **Relevant Technology Combinations**. The meaning of each component is as follows:
    - **Innovation Opportunity**: The opportunity for innovation that arises from the convergence of **CPC1** and **CPC2**.
    - **Relevant Technologies**: Other technologies that are likely to appear alongside the innovation opportunity in a concept solution.
    - **Relevant Technology Combinations**: Technology combinations that are likely to form functional modules supporting the innovation opportunity.
2. Construct a set of functional modules around the **Innovation Opportunity** to support it in forming an innovative conceptual solution. Each functional module should include the following elements:
    - **Module_Name**: The name of the functional module.
    - **Related_CPCs**: The list of relevant technologies, represented by classification codes, that are applied in the functional module. It can be either a Technology Combination from **Relevant Technology Combinations** or composed of several CPCs selected from **Relevant Technologies**. Each functional module should integrate at least three technologies whenever possible.
    - **Function**: Brief description of the function the module can perform.
    - **Working_Principle**: A clear explanation of the working principle by which the module achieves its intended function. Be sure to elaborate on how the different technologies incorporated into the module interact or complement one another to realize the expected functionality.
    - **Technology_Role**: A description of the role each CPC code in **Related_CPCs** plays within the functional module.
3. Develop a concept solution based on the generated functional modules that includes the following elements:
    - **Function_Modules:** The list composed of the functional modules.
    - **Overview:** A detailed description of the conceptual solution, including an overall functional overview and the primary functions and purposes of each functional module. Retain only the core details and present the content in a single paragraph.
    - **Title:** A concise title that summarizes the conceptual solution, providing a clear overview of the solution’s core functions and purposes (refer to patent-title writing conventions).
4. The two CPC codes mentioned in the innovation opportunity must be used.

# Innovation Opportunity:
The following two technologies can merge to enable innovation in {objective}:

**CPC1**: {cpc1}
- Definition: {cpc1_definition}
- Technical_Scope: {cpc1_technical_scope}

**CPC2**: {cpc2}
- Definition: {cpc2_definition}
- Technical_Scope: {cpc2_technical_scope}

Interaction benefits of their convergence: {technology_opportunity_benefits}

# Relevant Technologies:
{related_cpcs}

# Relevant Technology Combinations:
{related_tech_combinations}

# Output:
{concept_solution_designer_format_instructions}
"""
concept_solution_designer_human_prompt = HumanMessagePromptTemplate.from_template(concept_solution_designer_requirement)
concept_solution_designer_prompt = ChatPromptTemplate.from_messages([concept_solution_designer_system_prompt, concept_solution_designer_human_prompt])

# 准备模型
concept_solution_designer_llm = pre_llm(_model_type=config.CONCEPT_SOLUTION_DESIGNER_MODEL)

# 组合概念方案设计师
json_corrector_for_concept_solution_designer = json_corrector | concept_solution_designer_output_parser
robust_concept_solution_designer_parser = (
    RunnableLambda(lambda txt: concept_solution_designer_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_concept_solution_designer]
    )
)
to_dict = RunnableLambda(lambda res: res.model_dump())

concept_solution_designer = concept_solution_designer_prompt | concept_solution_designer_llm | robust_concept_solution_designer_parser | to_dict
