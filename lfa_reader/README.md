# 胶体金层析检测图片判读软件 (Colloidal Gold LFA Image Reader)

这是一个用于自动分析和判读胶体金层析检测试剂条图像的软件系统。

## 功能特点

- 🔍 **自动检测**：自动识别试剂条在图像中的位置
- 📊 **结果判读**：自动判断阳性/阴性/无效结果
- 📈 **强度分析**：量化T线和C线的显色强度
- 🖼️ **图像预处理**：支持多种光照条件和拍摄角度
- 📁 **批量处理**：支持批量分析多张图像
- 📋 **结果导出**：导出详细的分析报告（CSV/JSON格式）
- 🌐 **Web界面**：提供简单易用的Web API接口

## 技术栈

- **Python 3.8+**
- **OpenCV**：图像处理
- **NumPy**：数值计算
- **scikit-image**：高级图像分析
- **FastAPI**：Web API框架
- **Pillow**：图像IO操作

## 安装

```bash
cd lfa_reader
pip install -r requirements.txt
```

## 使用方法

### 命令行模式

```bash
# 分析单张图像
python -m lfa_reader.cli analyze path/to/test_strip.jpg

# 批量分析
python -m lfa_reader.cli batch path/to/images/

# 查看详细结果
python -m lfa_reader.cli analyze path/to/test_strip.jpg --verbose --output result.json
```

### API模式

```bash
# 启动API服务
python -m lfa_reader.api

# API将运行在 http://localhost:8000
# 访问文档: http://localhost:8000/docs
```

### Python库模式

```python
from lfa_reader import LFAAnalyzer
import cv2

# 创建分析器
analyzer = LFAAnalyzer()

# 读取图像
image = cv2.imread('test_strip.jpg')

# 分析图像
result = analyzer.analyze(image)

print(f"检测结果: {result['interpretation']}")
print(f"T线强度: {result['t_line_intensity']:.2f}")
print(f"C线强度: {result['c_line_intensity']:.2f}")
```

## 项目结构

```
lfa_reader/
├── __init__.py          # 包初始化
├── core/                # 核心分析模块
│   ├── __init__.py
│   ├── analyzer.py      # 主分析器
│   ├── preprocessor.py  # 图像预处理
│   ├── detector.py      # 线条检测
│   └── interpreter.py   # 结果判读
├── api/                 # Web API
│   ├── __init__.py
│   └── app.py          # FastAPI应用
├── cli/                 # 命令行接口
│   ├── __init__.py
│   └── main.py         # CLI主程序
├── utils/              # 工具函数
│   ├── __init__.py
│   ├── image_utils.py  # 图像工具
│   └── config.py       # 配置管理
└── tests/              # 测试
    ├── __init__.py
    ├── test_analyzer.py
    └── test_data/      # 测试图像
```

## 配置

在 `config.yaml` 中可以配置以下参数：

```yaml
detection:
  c_line_position: 0.3  # C线相对位置（0-1）
  t_line_position: 0.7  # T线相对位置（0-1）
  line_width: 0.1       # 线条检测宽度
  
thresholds:
  c_line_valid: 50      # C线有效阈值
  t_line_positive: 40   # T线阳性阈值
  t_line_weak: 20       # T线弱阳性阈值
  
preprocessing:
  denoise: true         # 是否降噪
  contrast_enhance: true # 是否增强对比度
  rotation_correction: true # 是否旋转校正
```

## 结果说明

分析结果包含以下信息：

```json
{
  "interpretation": "positive",  // positive, negative, invalid
  "confidence": 0.95,
  "c_line_intensity": 156.8,
  "t_line_intensity": 89.2,
  "c_line_detected": true,
  "t_line_detected": true,
  "quality_score": 0.92,
  "warnings": [],
  "metadata": {
    "image_size": [1920, 1080],
    "processing_time": 0.234
  }
}
```

## 注意事项

1. **图像质量**：确保图像清晰，光照均匀
2. **拍摄角度**：尽量垂直拍摄，避免过大倾斜
3. **背景干扰**：建议使用单色背景
4. **医疗用途**：如用于临床诊断，需进行充分的临床验证和监管认证

## 许可证

MIT License

## 贡献

欢迎提交Issues和Pull Requests！
