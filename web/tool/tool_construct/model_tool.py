import torch


def device_from_str(_device: str | torch.device):
    """
    将字符串形式的设备转换为 torch.device 对象
    """
    if isinstance(_device, torch.device):
        return _device
    if str(_device).lower() == "mps" and torch.backends.mps.is_available():
        return torch.device("mps")
    if str(_device).lower() == "cuda" and torch.cuda.is_available():
        return torch.device("cuda")
    return torch.device("cpu")


if __name__ == "__main__":
    device_str = "cpu"
    device = device_from_str(device_str)
    print(f"Device string: {device_str}, Torch device: {device}")
