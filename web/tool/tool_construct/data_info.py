from pathlib import Path

# 模型地址
SAFE_GRU_MODEL_FILE = Path(__file__).resolve().parents[2] / "data" / "model" / "SAFE-GRU.pt"
MFFDLP_MODEL_FILE = Path(__file__).resolve().parents[2] / "data" / "model" / "MFFDLP.pt"
KGDCN_MODEL_FILE = Path(__file__).resolve().parents[2] / "data" / "model" / "KGDCN.pt"

# TOOL数据地址
# TTD
SUBCLASS2ID_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "SubClass2ID.txt"
TTD_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "TTD"
# TOD
GROUP2ID_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "Group2ID.txt"
CPC_EMBEDDING_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "cpc_emb.xlsx"
HISTORY_EDGE_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "history_edge_id.npy"
TOD_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "TOD"
# KR
ENTITY2ID_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "KER" / "entity2id.txt"
ID2ENTITY_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "KER" / "id2entity.txt"
CAND_CPC_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "KER" / "cand_cpc.txt"

# CPC数据地址
CPC_INFO_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "cpc" / "CPC_info"
CPC_GROUP_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "cpc" / "cpc_interpretation_group"
CPC_SUBCLASS_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "cpc" / "cpc_interpretation_subclass"

# 专利数据地址
PATENT_CPC_MAPPING_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "patent" / "patent_cpc_mapping.txt"
PATENT_TEXT_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "patent" / "patent_text"
PATENT_ABSTRACT_MAPPING_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "patent" / "patent_abstract_mapping"
PATENT_CLAIM_MAPPING_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "patent" / "patent_claim_mapping"
CPC_IN_PATENT_MAPPING_DATA_FILE = Path(__file__).resolve().parents[2] / "data" / "tool" / "KER" / "cpc_in_patent.txt"

if __name__ == "__main__":
    print("模型地址")
    print(f"SAFE_GRU_MODEL_FILE: {SAFE_GRU_MODEL_FILE}")
    print(f"MFFDLP_MODEL_FILE: {MFFDLP_MODEL_FILE}")
    print(f"KGDCN_MODEL_FILE: {KGDCN_MODEL_FILE}")
    print("\nTOOL数据地址")
    print(f"SUBCLASS2ID_DATA_FILE: {SUBCLASS2ID_DATA_FILE}")
    print(f"TTD_DATA_FILE: {TTD_DATA_FILE}")
    print(f"GROUP2ID_DATA_FILE: {GROUP2ID_DATA_FILE}")
    print(f"CPC_EMBEDDING_FILE: {CPC_EMBEDDING_FILE}")
    print(f"HISTORY_EDGE_FILE: {HISTORY_EDGE_FILE}")
    print(f"TOD_DATA_FILE: {TOD_DATA_FILE}")
    print(f"ENTITY2ID_DATA_FILE: {ENTITY2ID_DATA_FILE}")
    print(f"ID2ENTITY_DATA_FILE: {ID2ENTITY_DATA_FILE}")
    print(f"CAND_CPC_DATA_FILE: {CAND_CPC_DATA_FILE}")
    print("\nCPC数据地址")
    print(f"CPC_INFO_DATA_FILE: {CPC_INFO_DATA_FILE}")
    print(f"CPC_GROUP_DATA_FILE: {CPC_GROUP_DATA_FILE}")
    print(f"CPC_SUBCLASS_DATA_FILE: {CPC_SUBCLASS_DATA_FILE}")
    print("\n专利数据地址")
    print(f"PATENT_CPC_MAPPING_DATA_FILE: {PATENT_CPC_MAPPING_DATA_FILE}")
    print(f"PATENT_TEXT_DATA_FILE: {PATENT_TEXT_DATA_FILE}")
    print(f"PATENT_ABSTRACT_MAPPING_DATA_FILE: {PATENT_ABSTRACT_MAPPING_DATA_FILE}")
    print(f"PATENT_CLAIM_MAPPING_DATA_FILE: {PATENT_CLAIM_MAPPING_DATA_FILE}")
    print(f"CPC_IN_PATENT_MAPPING_DATA_FILE: {CPC_IN_PATENT_MAPPING_DATA_FILE}")
