import os
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DOTENV_PATH = os.path.join(BASE_DIR, ".env")

load_dotenv(dotenv_path=DOTENV_PATH)


class Config:
    """
    配置类，从环境变量中加载配置
    """
    # API
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")

    # 模型
    CPC_INTERPRETER_MODEL = os.getenv("CPC_INTERPRETER_MODEL", "gpt-4o-mini")
    JSON_CORRECTOR_MODEL = os.getenv("JSON_CORRECTOR_MODEL", "gpt-4o-mini")
    TECH_FIELD_INTERACTION_ANALYZER_MODEL = os.getenv("TECH_FIELD_INTERACTION_ANALYZER_MODEL", "gpt-4o-mini")
    TECH_OPPORTUNITY_DISCOVERER_MODEL = os.getenv("TECH_OPPORTUNITY_DISCOVERER_MODEL", "gpt-4o-mini")
    RELATED_CPC_FILTER_MODEL = os.getenv("RELATED_CPC_FILTER_MODEL", "gpt-4o-mini")
    RELATED_PATENT_FILTER_MODEL = os.getenv("RELATED_PATENT_FILTER_MODEL", "gpt-4o-mini")
    TECH_COMBINATION_ANALYZER_MODEL = os.getenv("TECH_COMBINATION_ANALYZER_MODEL", "gpt-4o-mini")
    RELATED_TECH_COMBINATION_FILTER_MODEL = os.getenv("RELATED_TECH_COMBINATION_FILTER_MODEL", "gpt-4o-mini")
    CONCEPT_SOLUTION_DESIGNER_MODEL = os.getenv("CONCEPT_SOLUTION_DESIGNER_MODEL", "gpt-4o-mini")
    TECH_FIELD_FILTER_MODEL = os.getenv("TECH_FIELD_FILTER_MODEL", "gpt-4o-mini")
    TECH_FIELD_INTERACTION_FILTER_MODEL = os.getenv("TECH_FIELD_INTERACTION_FILTER_MODEL", "gpt-4o-mini")
    TECH_OPPORTUNITY_FILTER_MODEL = os.getenv("TECH_OPPORTUNITY_FILTER_MODEL", "gpt-4o-mini")
    PLANER_MODEL = os.getenv("PLANER_MODEL", "gpt-4o-mini")
    CONCEPT_SOLUTION_OVERVIEW_MODEL = os.getenv("CONCEPT_SOLUTION_OVERVIEW_MODEL", "gpt-4o-mini")
    FUNCTION_DESC_MODEL = os.getenv("FUNCTION_DESC_MODEL", "gpt-4o-mini")

    # 模型参数
    OPENAI_TEMPERATURE = float(os.getenv("OPENAI_TEMPERATURE", 0.7))
    OPENAI_TOP_P = float(os.getenv("OPENAI_TOP_P", 1.0))
    OPENAI_PRESENCE_PENALTY = float(os.getenv("OPENAI_PRESENCE_PENALTY", 0.0))
    OPENAI_FREQUENCY_PENALTY = float(os.getenv("OPENAI_FREQUENCY_PENALTY", 0.0))

    # Streamlit页面设置
    TERMINAL_HEIGHT = int(os.getenv("TERMINAL_HEIGHT", 150))
    GAP_HEIGHT = int(os.getenv("GAP_HEIGHT", 18))
    CHAT_INPUT_HEIGHT = int(os.getenv("CHAT_INPUT_HEIGHT", 72))


config = Config()
