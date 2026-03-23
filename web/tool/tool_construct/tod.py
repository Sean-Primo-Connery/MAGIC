from ..load_model.load_mffdlp import load_mffdlp_model, MFFDLP_MODEL_FILE
from ..pre_data.pre_tod import return_tod_data
import torch


def get_tech_interaction_ranking(_interested_subclass_pairs: list, _interested_group_list: list = None):
    """
    输入：
        1. 技术领域交互，例如[("B60W", "G06V"), ("B60W", "G05D")]
        2. 关注的技术组列表，例如["B60W30", "B60W2552", "G05B17", "B60W50"]
    处理：
        1. 准备数据
        2. 加载模型
        3. 解析数据
        4. 预测评分
        5. 排序返回结果
    """
    # Step 1: 准备数据
    _all_tech, _train_data = return_tod_data(_interested_subclass_pairs, _interested_group_list)

    # Step 2: 加载模型
    _model = load_mffdlp_model(_model_path=MFFDLP_MODEL_FILE, _device="mps")

    # Step 3: 解析数据
    _x_embedding = _train_data["x_emb"].to("mps")
    _label_edge_index = _train_data["label_edge_index"].to("mps")
    _edge_index_every_year = [edge_index.to("mps") for edge_index in _train_data["edge_index_every_year"]]
    _edge_index_all_year = _train_data["edge_index_all_year"].to("mps")
    _label_edge_feature_every_year = _train_data["label_edge_feature_every_year"].to("mps")
    _label_edge_feature_all_year = _train_data["label_edge_feature_all_year"].to("mps")
    _x_embedding_every_year = [_x_embedding for _ in range(len(_edge_index_every_year))]

    # Step 4: 预测评分
    with torch.no_grad():
        _score, _, _ = _model(
            _x_embedding_every_year,
            _x_embedding,
            _label_edge_index,
            _edge_index_every_year,
            _label_edge_feature_every_year,
            _edge_index_all_year,
            _label_edge_feature_all_year
        )
    _score = torch.softmax(_score, dim=-1)[:, 1].cpu().numpy().tolist()
    assert len(_score) == _label_edge_index.size(1), "评分数量与技术机会数量不匹配"

    # Step 5: 排序返回结果
    _ranked_results = sorted(zip(_all_tech, _score), key=lambda x: x[1], reverse=True)  # 按分数降序排序
    return _ranked_results


if __name__ == "__main__":
    interested_subclass_list = [("B60W", "G05B"), ("B60W", "G05G")]
    interested_group_list = ["B60W30", "B60W2552", "G05B17", "B60W50"]
    results = get_tech_interaction_ranking(interested_subclass_list, interested_group_list)
    for pair, score in results[:10]:
        print(f"技术领域对: {pair} - 预测评分: {score:.4f}")
