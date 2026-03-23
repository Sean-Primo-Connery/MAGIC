from ..load_model.load_safe_gru import load_safe_gru, SAFE_GRU_MODEL_FILE
from ..pre_data.pre_ttd import return_ttd_data
import torch


def get_tech_trend_ranking(_interested_subclass_list: list):
    """
    输入：
        1. 关注的技术领域，如["B66D", "B62B"]
    处理：
        1. 准备数据
        2. 加载模型
        3. 预测评分
        4. 排序返回结果
    """
    # Step 1: 准备数据
    _all_interested_str_interactions, _all_interested_interactions_features = return_ttd_data(_interested_subclass_list)

    # Step 2: 加载模型
    _model = load_safe_gru(_model_path=SAFE_GRU_MODEL_FILE, _device="mps")

    # Step 3: 预测评分
    _all_interested_interactions_features = _all_interested_interactions_features.to("mps")
    with torch.no_grad():
        _score = _model(_all_interested_interactions_features)
    _score = _score.squeeze(-1).cpu().numpy().tolist()
    assert len(_score) == len(_all_interested_str_interactions), "评分数量与交互数量不匹配"

    # Step 4: 排序返回结果
    _ranked_results = sorted(zip(_all_interested_str_interactions, _score), key=lambda x: x[1], reverse=True)  # 按分数降序排序

    return _ranked_results


if __name__ == "__main__":
    interested_subclass_list = ["B66D", "B62B"]
    results = get_tech_trend_ranking(_interested_subclass_list=interested_subclass_list)
    for pair, score in results[:10]:
        print(f"技术领域对: {pair} - 预测评分: {score:.4f}")
