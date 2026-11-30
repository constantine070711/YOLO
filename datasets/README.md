# 数据集目录

本目录统一存放目标检测数据集。每个数据集使用独立子目录，并附带统计信息、数据说明和下载记录。

## 数据集索引

| 状态 | 数据集 | 原始格式 | 类别 | 训练集 | 验证集 | 测试集 | 大小 |
| --- | --- | --- | --- | ---: | ---: | ---: | ---: |
| 当前 | [Bike Helmet Detection](bike-helmet-detection/README.md) | COCO | `With Helmet` / `Without Helmet` | 1,185 | 127 | 64 | 41.84 MB |
| 备用 | [Safety Helmet Detection](safety-helmet-detection/README.md) | YOLO | `head` / `helmet` / `person` | 4,000 | 1,000 | 0 | 240.36 MB |

当前实验只使用 Bike Helmet Detection。Safety Helmet Detection 保留为备用数据，暂不参与训练、验证或对比实验。

## 目录规范

```text
datasets/
└── <dataset-name>/
    ├── README.md
    ├── dataset_info.json
    ├── images/
    │   ├── train/
    │   ├── val/
    │   └── test/
    └── annotations/
        ├── train.coco.json
        ├── valid.coco.json
        └── test.coco.json
```

- `images/<split>` 保存原始图片。
- `annotations/` 保存原始 COCO 标注，当前阶段不做格式转换。
- `dataset_info.json` 保存来源、版本、划分、标注框和下载状态等结构化元数据。
- `README.md` 记录数据来源、类别定义、统计结果、使用方法和已知限制。

## 标注约定

骑车头盔数据当前使用 COCO 标注：

```text
bbox = [x_min, y_min, width, height]
```

后续确定筛选和划分方案后，再统一转换为 YOLO 格式。

## 大文件

图片文件通过 Git LFS 管理。克隆仓库后请执行：

```bash
git lfs install
git lfs pull
```
