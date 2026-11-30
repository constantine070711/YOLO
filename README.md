# YOLO 骑车头盔检测项目

本仓库保存骑车头盔目标检测数据集、数据说明与下载脚本。

## 数据集

| 状态 | 数据集 | 原始格式 | 图片数 | 标注框数 | 当前用途 |
| --- | --- | --- | ---: | ---: | --- |
| 当前 | [Bike Helmet Detection](datasets/bike-helmet-detection/README.md) | COCO | 1,376 | 3,618 | 后续实验 |
| 备用 | [Safety Helmet Detection](datasets/safety-helmet-detection/README.md) | YOLO | 5,000 | 25,502 | 暂停调用 |

当前只完成骑车头盔原始数据下载，暂未转换 YOLO 标签、重新划分或开始训练。完整索引与目录规范见 [datasets/README.md](datasets/README.md)。

## 获取数据

仓库中的图片通过 Git LFS 管理。首次克隆后执行：

```bash
git lfs install
git lfs pull
```

如需重新下载骑车头盔原始数据：

```bash
python scripts/download_bike_helmet_dataset.py
```

脚本默认只下载图片和原始 COCO 标注。后续需要生成 YOLO 标签时再显式使用 `--convert`。

## 目录结构

```text
.
├── datasets/
│   ├── README.md
│   ├── bike-helmet-detection/
│   │   ├── README.md
│   │   ├── dataset_info.json
│   │   ├── images/
│   │   │   ├── train/
│   │   │   ├── val/
│   │   │   └── test/
│   │   └── annotations/
│   │       ├── train.coco.json
│   │       ├── valid.coco.json
│   │       └── test.coco.json
│   └── safety-helmet-detection/
│       └── ...  # 备用数据，当前暂停使用
└── scripts/
    ├── download_bike_helmet_dataset.py
    └── download_safety_helmet_dataset.py
```

## 数据来源

Bike Helmet Detection 来源于 Hugging Face 上的公开导出，原始项目由 Roboflow 用户发布。类别为 `With Helmet` 和 `Without Helmet`，后续计划映射为 `helmet_head` 和 `head`。来源与许可说明见具体的数据集说明。

## 数据完整性

- 当前数据集包含 1,376 张图片和 3,618 个原始 COCO 标注框
- 原始划分为训练集 1,185 张、验证集 127 张、测试集 64 张
- 所有图片均通过 Pillow 解码检查
- 下载失败数：0

## 当前状态

- 骑车头盔数据：当前主数据，仅下载原始数据
- 安全帽数据：保留为备用，当前实验不再调用
