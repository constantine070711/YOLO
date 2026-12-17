# Bike Helmet Detection

> **状态：当前主数据集。本目录保留上游原始数据；已完成实验的划分、YOLO 标注与评价结果见 [400 张实验记录](../../experiments/course-400/README.md)。**

用于判断骑车人员是否佩戴头盔的目标检测数据集。

## 数据概览

| 项目 | 内容 |
| --- | --- |
| 图片总数 | 1,376 |
| 标注框总数 | 3,618 |
| 训练集 | 1,185 张，3,131 个标注框 |
| 验证集 | 127 张，300 个标注框 |
| 测试集 | 64 张，187 个标注框 |
| 原始格式 | COCO detection |
| 图片格式 | JPG |
| 本地大小 | 41.84 MB |
| 当前状态 | 原始数据，已下载 |

## 原始类别

| COCO ID | 原始名称 | 标注框数 | 后续 YOLO 映射 |
| ---: | --- | ---: | --- |
| 1 | `With Helmet` | 2,390 | `helmet_head` |
| 2 | `Without Helmet` | 1,228 | `head` |

COCO 标注中还包含一个元数据类别 `rider-helmet-bike`，当前没有对应标注框，转换时应忽略。

## 数据来源

- Hugging Face：<https://huggingface.co/datasets/shravya11/bike-helmet-dataset>
- Roboflow：<https://universe.roboflow.com/vehicle-tracking-wxxxy/bike-helmet-detection-2vdjo-dki1r>
- 数据集整理者：Syed Salman Reza

Hugging Face 元数据标记为 `CC-BY-4.0`，Roboflow 数据集页面标记为 `Public Domain / Public License`。两者存在差异，对外使用时应保留来源与作者署名，并在正式发布前再次核对许可。

## 目录结构

```text
bike-helmet-detection/
├── README.md
├── dataset_info.json
├── images/
│   ├── train/   # 1,185 张
│   ├── val/     # 127 张，来自上游 valid
│   └── test/    # 64 张
└── annotations/
    ├── train.coco.json
    ├── valid.coco.json
    └── test.coco.json
```

当前保留上游原始划分，不在下载阶段重新划分。后续实验可按需要筛选数据并重新生成 8:1:1 训练、验证和测试集。

## 标注格式

COCO 目标框格式：

```text
[x_min, y_min, width, height]
```

坐标单位为像素。后续转换为 YOLO 时，需要根据图片宽高归一化为中心点和宽高格式：

```text
<class_id> <x_center> <y_center> <width> <height>
```

## 重新下载

```bash
python scripts/download_bike_helmet_dataset.py
```

脚本默认仅下载图片和原始 COCO 标注，并支持断点续传。暂不生成 YOLO 标签。

## 完整性检查

- 上游 COCO 图片记录：1,376
- 本地 JPG 图片：1,376
- Pillow 解码失败：0
- 下载失败：0
- 图片文件：Git LFS 管理

## 已归档实验

已从公开数据中整理 360 个不同场景的图片，并记录加入背景图后 400 张数据的训练与评价结果。[实验目录](../../experiments/course-400/README.md)公开了 360 张公开图片的场景划分、YOLO 标注和相关结果；本目录仍保留上游的原始 COCO 标注和划分。
