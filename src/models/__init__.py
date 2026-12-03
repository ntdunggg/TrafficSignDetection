"""Danh sách mạng của hướng A. Thêm mạng mới: tạo file trong src/models/ rồi thêm một dòng vào MODELS.

Mỗi lớp mạng nhận (num_classes=52, size=64) và khởi tạo ngẫu nhiên.
Không dùng trọng số đã học trước (AGENTS.md mục 2).
"""
from .a0_lenet import A0LeNet
from .a1_vgg import A1VGG
from .a2_vgg_bn import A2VGGBN
from .a3_dropout import A3Dropout
from .a4_resnet import (A4PlainNong, A4PlainRatSau, A4PlainSau, A4ResRatSau, A4ResSau, A4ResSauLeaky,
                        A4ResSauSwish)

MODELS = {
    "a0": A0LeNet,
    "a1": A1VGG,
    "a2": A2VGGBN,
    "a3d": A3Dropout,
    "a4pn": A4PlainNong,
    "a4ps": A4PlainSau,
    "a4rs": A4ResSau,
    "a4pr": A4PlainRatSau,  # làm thêm 2026-11-30: 33 conv, không tắt
    "a4rr": A4ResRatSau,  # làm thêm 2026-11-30: 33 conv, có tắt
    "a4rs_leaky": A4ResSauLeaky,  # A5 làm thêm: LeakyReLU(0,01)
    "a4rs_swish": A4ResSauSwish,  # A5 làm thêm: Swish (SiLU)
}


def get_model(name, num_classes=52, size=64):
    if name not in MODELS:
        raise SystemExit(f"Không có mạng '{name}'. Có: {', '.join(MODELS)}")
    return MODELS[name](num_classes=num_classes, size=size)
