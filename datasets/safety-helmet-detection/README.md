# Safety Helmet Detection

> **状态：备用数据，当前暂停使用。**
>
> 本数据集保留用于历史记录或后续补充实验，不参与当前骑车头盔检测的训练、验证和测试。

用于识别工地与户外作业场景中头部、安全帽和人员的安全帽检测数据集。

## 数据概览

| 项目 | 内容 |
| --- | --- |
| 任务 | 目标检测 |
| 图片总数 | 5,000 |
| 标注框总数 | 25,502 |
| 训练集 | 4,000 张，20,336 个标注框 |
| 验证集 | 1,000 张，5,166 个标注框 |
| 图片格式 | JPG |
| 标注格式 | YOLO detection |
| 本地大小 | 240.36 MB |

## 类别

| ID | 名称 | 说明 | 训练集框数 | 验证集框数 |
| ---: | --- | --- | ---: | ---: |
| 0 | `head` | 头部区域，用于区分未佩戴安全帽的头部 | 4,585 | 1,200 |
| 1 | `helmet` | 安全帽 | 15,133 | 3,833 |
| 2 | `person` | 人体 | 618 | 133 |

`helmet` 标注数量明显多于 `person`，训练和评估时应分别查看各类别指标，不能只依赖总体 mAP。

## 数据来源

- 原始数据集：Andrew Maranhão, *Hard Hat Detection*, Kaggle, 2020
- Kaggle 地址：<https://www.kaggle.com/datasets/andrewmvd/hard-hat-detection>
- 当前导出：Ultralytics Safety Helmet Detection
- 导出地址：<https://platform.ultralytics.com/ultralytics/datasets/safety-helmet-detection>
- 导出版本：`latest`

当前 NDJSON 元数据未包含明确的许可证字段。公开或商用前请核对原始 Kaggle 数据集页面中的许可证和署名要求，并保留上述来源信息。

## 目录结构

```text
safety-helmet-detection/
├── README.md
├── data.yaml
├── dataset_info.json
├── images/
│   ├── train/   # 4,000 张图片
│   └── val/     # 1,000 张图片
└── labels/
    ├── train/   # 4,000 个标签文件
    └── val/     # 1,000 个标签文件
```

## 标注格式

每张图片对应一个同名 `.txt` 标签文件：

```text
<class_id> <x_center> <y_center> <width> <height>
```

示例：

```text
1 0.29805000 0.34937000 0.08171000 0.11083000
2 0.59854000 0.52401000 0.07448000 0.09371000
```

示例第一列 `1` 表示 `helmet`。所有坐标相对于图片宽高归一化到 `[0, 1]`，其中 `(x_center, y_center)` 是目标框中心点，`(width, height)` 是目标框宽高。

## 使用状态

当前暂停训练、验证和对比调用。本目录仅作为备用数据保留，`data.yaml` 和标签文件用于保存历史记录，不代表当前实验配置。

恢复使用前应先更新 [datasets/README.md](../README.md) 中的数据集状态，并说明恢复原因和实验范围。

## 质量检查

- 图片数与标签数：5,000 / 5,000
- 缺失标签：0
- 孤立标签：0
- 非法类别或越界坐标：0
- Pillow 图片解码失败：0
- 下载失败：0

## 已知限制

- 图片来源以新闻和现场照片为主，包含拥挤场景、小目标、远距离头部和夜间照片。
- `person` 类别数量较少，类别分布不均衡。
- 数据集只适用于目标检测训练和课程实验，不能单独作为真实工地的安全合规判定依据。
- 模型效果可能受光照、遮挡、拍摄角度和场景差异影响，部署前应使用目标场景数据重新评估。
