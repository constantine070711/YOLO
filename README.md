# YOLO 安全帽检测数据集

本仓库保存安全帽目标检测数据集、数据说明与本地下载脚本，数据采用 Ultralytics YOLO 检测格式组织。

## 数据集

| 数据集 | 任务 | 类别 | 图片数 | 标注框数 |
| --- | --- | --- | ---: | ---: |
| [Safety Helmet Detection](datasets/safety-helmet-detection/README.md) | 目标检测 | `head` / `helmet` / `person` | 5,000 | 25,502 |

当前数据集包含 4,000 张训练图片和 1,000 张验证图片。完整索引与目录规范见 [datasets/README.md](datasets/README.md)。

## 快速开始

仓库中的图片通过 Git LFS 管理。首次克隆后执行：

```bash
git lfs install
git lfs pull
```

安装 Ultralytics 并开始训练：

```bash
pip install ultralytics
yolo detect train \
  data=datasets/safety-helmet-detection/data.yaml \
  model=yolo11n.pt \
  imgsz=640 \
  epochs=100
```

`data.yaml` 使用相对于文件所在目录的路径，移动到其他工作目录后仍可直接使用。

## 目录结构

```text
.
├── datasets/
│   ├── README.md
│   └── safety-helmet-detection/
│       ├── README.md
│       ├── data.yaml
│       ├── dataset_info.json
│       ├── images/
│       │   ├── train/
│       │   └── val/
│       └── labels/
│           ├── train/
│           └── val/
└── scripts/
    └── download_safety_helmet_dataset.py
```

## 数据来源

Safety Helmet Detection 数据来源于 Andrew Maranhão 在 Kaggle 发布的 Hard Hat Detection 数据集，并通过 Ultralytics 数据集导出整理为 YOLO 格式。引用与使用限制见具体的数据集说明。

## 数据完整性

- 5,000 张图片均有对应的 YOLO 标签文件
- 25,502 个标注框均通过类别编号和归一化坐标范围检查
- 所有图片均通过 Pillow 解码检查
- 下载失败数：0
