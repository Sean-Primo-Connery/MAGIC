from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain.prompts import (
    ChatPromptTemplate,
    SystemMessagePromptTemplate,
    HumanMessagePromptTemplate,
)
from ..config import config
from ..tool.tool_construct.pre_llm import pre_llm
from ..agent.json_corrector import json_corrector
from langchain.schema.runnable import RunnableLambda

# 功能描述再生成回答框架
function_desc_output_schemas = [
    ResponseSchema(
        name="Module_Name",
        description="The name of the functional module.",
        type="str",
    ),
    ResponseSchema(
        name="Related_CPCs",
        description="The list of relevant technologies, represented by classification codes, that are applied in the functional module.",
        type="list",
    ),
    ResponseSchema(
        name="Function",
        description="Brief description of the function the module can perform.",
        type="str",
    ),
    ResponseSchema(
        name="Working_Principle",
        description="The working principle by which the module achieves the intended function.",
        type="str",
    ),
    ResponseSchema(
        name="Technology_Role",
        description="A description of the role each CPC code in Related_CPCs plays within the functional module.",
        type="dict",
    )
]

function_desc_output_parser = StructuredOutputParser.from_response_schemas(function_desc_output_schemas)
function_desc_format_instructions = function_desc_output_parser.get_format_instructions(only_json=True)

# 功能描述再生成提示词
function_desc_system_prompt = SystemMessagePromptTemplate.from_template(
    "You are an expert in technology analysis, skilled in designing functional modules by analyzing combinations of CPC classification codes."
)
function_desc_requirement = """
# Task:
1. Develop a comprehensive understanding of the meaning and scope of each provided classification code.
2. Analyze how these codes can be combined to form a functional module designed to address the design requirement: {objective}.
3. Generate a clear and structured description of the resulting functional module, including the following elements:
    - **Module_Name**: The name of the functional module.
    - **Related_CPCs**: The list of relevant technologies, represented by classification codes, that are applied in the functional module.
    - **Function**: Brief description of the function the module can perform.
    - **Working_Principle**: A clear explanation of the working principle by which the module achieves its intended function. Be sure to elaborate on how the different technologies incorporated into the module interact or complement one another to realize the expected functionality.
    - **Technology_Role**: A description of the role each CPC code in **Related_CPCs** plays within the functional module.
4. Please ensure that all classification codes listed under **Relevant Classification Codes** are included in both the **Related_CPCs** and **Technology_Role** sections of the description.

# Relevant Classification Codes:
{related_cpcs}

# Output:
You must return a valid JSON string that conforms to the following JSON framework.
{function_desc_format_instructions}
"""
function_desc_human_prompt = HumanMessagePromptTemplate.from_template(function_desc_requirement)
function_desc_prompt = ChatPromptTemplate.from_messages([function_desc_system_prompt, function_desc_human_prompt])

# 准备模型
function_desc_llm = pre_llm(_model_type=config.FUNCTION_DESC_MODEL)

# 组合功能描述再生成器
json_corrector_for_function_desc = json_corrector | function_desc_output_parser
robust_function_desc_parser = (
    RunnableLambda(lambda txt: function_desc_output_parser.invoke(txt)).with_fallbacks(
        [json_corrector_for_function_desc]
    )
)
function_desc_generator = function_desc_prompt | function_desc_llm | robust_function_desc_parser
