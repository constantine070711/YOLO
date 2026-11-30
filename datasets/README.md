# 数据集目录

本目录统一存放 YOLO 格式数据集。每个数据集使用独立子目录，并附带可移植的 `data.yaml`、统计信息和数据说明。

## 数据集索引

| 数据集 | 任务 | 类别 | 训练集 | 验证集 | 大小 |
| --- | --- | --- | ---: | ---: | ---: |
| [Safety Helmet Detection](safety-helmet-detection/README.md) | 目标检测 | `head` / `helmet` / `person` | 4,000 | 1,000 | 240.36 MB |

## 目录规范

```text
datasets/
└── <dataset-name>/
    ├── README.md
    ├── data.yaml
    ├── dataset_info.json
    ├── images/
    │   ├── train/
    │   └── val/
    └── labels/
        ├── train/
        └── val/
```

- `images/<split>` 保存原始图片。
- `labels/<split>` 保存与图片同名的 YOLO `.txt` 标签。
- `data.yaml` 定义训练集、验证集和类别，不写入机器相关的绝对路径。
- `dataset_info.json` 保存来源、版本、划分、标注框和下载状态等结构化元数据。
- `README.md` 记录数据来源、类别定义、统计结果、使用方法和已知限制。

## 标注约定

每行表示一个目标，格式为：

```text
<class_id> <x_center> <y_center> <width> <height>
```

坐标均相对于图片宽高归一化到 `[0, 1]`。没有目标的图片使用空标签文件。

## 大文件

图片文件通过 Git LFS 管理。克隆仓库后请执行：

```bash
git lfs install
git lfs pull
```
