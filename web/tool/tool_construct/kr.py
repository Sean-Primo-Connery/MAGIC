from ..load_model.load_kgdcn import load_kgdcn_model, KGDCN_MODEL_FILE
from ..pre_data.pre_kr import return_kr_data
from .data_info import ID2ENTITY_DATA_FILE
import torch


def predict_kgdcn(_model, _items, _labels, _user_cpc, batch_size=4096):
    """
    使用 KGDCN 模型进行预测
    """
    _n = _items.size(0)

    # 分批预测
    _scores = []
    for i in range(0, _n, batch_size):
        _item_batch = _items[i:i + batch_size]
        _label_batch = _labels[i:i + batch_size]
        _user_cpc_batch = _user_cpc[i:i + batch_size]

        with torch.no_grad():
            _score_batch = _model(_item_batch, _label_batch, _user_cpc_batch)["scores"].detach().cpu()
            _scores.append(_score_batch)

    _scores = torch.cat(_scores, dim=0).numpy().tolist()
    return _scores


def load_id2entity():
    """
    加载 id2entity 映射
    """
    _id2entity = {}
    _file = ID2ENTITY_DATA_FILE
    for _line in open(_file, encoding='utf-8').readlines():
        _id, _entity = _line.strip().split('\t')
        _id2entity[int(_id)] = _entity
    return _id2entity


def get_kr_ranking(_interested_interaction: tuple):
    """
    输入：
        1. 技术交互，如('B60W30', 'G05G15')
    处理：
        1. 准备数据
        2. 加载模型
        3. 解析数据
        4. 预测评分
        5. 解释ID为实际实体
        6. 排序返回结果
    """
    # Step 1: 准备数据
    _ker_data = return_kr_data(_interested_interaction)

    # Step 2: 加载模型
    _model = load_kgdcn_model(_model_path=KGDCN_MODEL_FILE, _device="mps")

    # Step 3: 解析数据
    _cpc_item = _ker_data['cpc']['item'].to("mps")
    _cpc_label = _ker_data['cpc']['label'].to("mps")
    _cpc_user_cpc = _ker_data['cpc']['user_cpc'].to("mps")

    _patent_item = _ker_data['patent']['item'].to("mps")
    _patent_label = _ker_data['patent']['label'].to("mps")
    _patent_user_cpc = _ker_data['patent']['user_cpc'].to("mps")

    # Step 4: 预测评分
    _cpc_scores = predict_kgdcn(_model, _cpc_item, _cpc_label, _cpc_user_cpc)
    _patent_scores = predict_kgdcn(_model, _patent_item, _patent_label, _patent_user_cpc)

    assert len(_cpc_scores) == _cpc_item.size(0), "CPC评分数量与候选CPC数量不匹配"
    assert len(_patent_scores) == _patent_item.size(0), "专利评分数量与候选专利数量不匹配"

    # Step 5: 解释ID为实际实体
    _id2entity = load_id2entity()
    _cpc_item = [_id2entity[_id] for _id in _cpc_item.cpu().numpy().tolist()]
    _patent_item = [_id2entity[_id] for _id in _patent_item.cpu().numpy().tolist()]

    # Step 6: 排序返回结果
    _cpc_ranked_results = sorted(zip(_cpc_item, _cpc_scores), key=lambda x: x[1], reverse=True)  # 按分数降序排序
    _patent_ranked_results = sorted(zip(_patent_item, _patent_scores), key=lambda x: x[1], reverse=True)  # 按分数降序

    return {'cpc': _cpc_ranked_results, 'patent': _patent_ranked_results}


if __name__ == "__main__":
    interested_interaction = ('B60W60', 'G06F7')  # ('B62B3', 'A47B57'), ('B62B2206', 'A47B47')
    results = get_kr_ranking(_interested_interaction=interested_interaction)
    print("CPC 排名前50:")
    for item, score in results['cpc'][:50]:
        print(f"CPC: {item} - 预测评分: {score:.4f}")
    print("\n专利 排名前50:")
    for item, score in results['patent'][:50]:
        print(f"专利: {item} - 预测评分: {score:.4f}")
