# 胶体金层析检测图片判读软件 - 使用指南

## 目录

1. [快速开始](#快速开始)
2. [命令行使用](#命令行使用)
3. [Python API使用](#python-api使用)
4. [Web API使用](#web-api使用)
5. [配置说明](#配置说明)
6. [高级功能](#高级功能)
7. [常见问题](#常见问题)

---

## 快速开始

### 安装依赖

```bash
cd lfa_reader
pip install -r requirements.txt
```

### 第一个示例

```python
from lfa_reader import LFAAnalyzer
import cv2

# 创建分析器
analyzer = LFAAnalyzer()

# 分析图像
result = analyzer.analyze('test_strip.jpg')

# 打印结果
print(f"检测结果: {result['interpretation']}")
print(f"置信度: {result['confidence']:.2%}")
```

---

## 命令行使用

### 分析单张图像

```bash
python -m lfa_reader.cli analyze test_strip.jpg
```

输出示例：
```
检测结果: POSITIVE
置信度: 89.50%
C线强度: 156.80
T线强度: 89.20
```

### 详细分析（带报告）

```bash
python -m lfa_reader.cli analyze test_strip.jpg --verbose
```

### 保存可视化结果

```bash
python -m lfa_reader.cli analyze test_strip.jpg -v -o result.jpg
```

### 保存JSON结果

```bash
python -m lfa_reader.cli analyze test_strip.jpg --json result.json
```

### 批量分析

```bash
python -m lfa_reader.cli batch ./images/ --csv report.csv --visualize
```

批量分析会：
- 处理目录中所有支持的图像格式（.jpg, .jpeg, .png, .bmp, .tiff）
- 生成CSV报告
- （可选）保存每张图像的可视化结果

---

## Python API使用

### 基本用法

```python
from lfa_reader import LFAAnalyzer

# 初始化分析器
analyzer = LFAAnalyzer()

# 分析图像文件
result = analyzer.analyze('test.jpg')

# 或分析numpy数组
import cv2
image = cv2.imread('test.jpg')
result = analyzer.analyze(image)
```

### 保存可视化结果

```python
result = analyzer.analyze(
    'test.jpg',
    save_visualization=True,
    output_path='result.jpg'
)
```

### 生成文本报告

```python
result = analyzer.analyze('test.jpg')
report = analyzer.generate_report(result)
print(report)
```

### 批量处理

```python
image_paths = ['test1.jpg', 'test2.jpg', 'test3.jpg']
results = analyzer.analyze_batch(
    image_paths,
    save_visualizations=True,
    output_dir='results/'
)

# 处理结果
for r in results:
    if r['success']:
        print(f"{r['image_path']}: {r['result']['interpretation']}")
    else:
        print(f"{r['image_path']}: Error - {r['error']}")
```

### 自定义阈值

```python
# 设置阈值
analyzer.set_threshold('c_line_valid', 60)
analyzer.set_threshold('t_line_positive', 50)
analyzer.set_threshold('t_line_weak', 25)

# 获取当前阈值
threshold = analyzer.get_threshold('c_line_valid')
```

### 使用配置文件

```python
# 从配置文件创建分析器
analyzer = LFAAnalyzer(config='custom_config.yaml')

# 分析图像
result = analyzer.analyze('test.jpg')
```

---

## Web API使用

### 启动API服务器

```bash
python -m lfa_reader.api
```

服务器将运行在 `http://localhost:8000`

### API文档

访问 `http://localhost:8000/docs` 查看交互式API文档

### 使用curl上传图像

```bash
curl -X POST "http://localhost:8000/analyze" \
  -H "accept: application/json" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_strip.jpg"
```

### 使用Python requests

```python
import requests

# 分析图像
with open('test_strip.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/analyze', files=files)
    result = response.json()
    print(result)

# 获取可视化结果
with open('test_strip.jpg', 'rb') as f:
    files = {'file': f}
    response = requests.post('http://localhost:8000/analyze/visualize', files=files)
    data = response.json()
    # data['visualization'] 包含base64编码的图像
```

### 使用JavaScript (fetch API)

```javascript
async function analyzeImage(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    const response = await fetch('http://localhost:8000/analyze', {
        method: 'POST',
        body: formData
    });
    
    const result = await response.json();
    console.log('检测结果:', result.interpretation);
    console.log('置信度:', result.confidence);
}
```

### API端点

- `GET /` - 根路径，API信息
- `GET /health` - 健康检查
- `POST /analyze` - 分析图像，返回JSON结果
- `POST /analyze/visualize` - 分析图像并返回可视化结果
- `POST /analyze/report` - 分析图像并生成文本报告
- `GET /thresholds` - 获取当前阈值
- `POST /thresholds` - 更新阈值
- `GET /config` - 获取完整配置

---

## 配置说明

### 配置文件结构 (config.yaml)

```yaml
detection:
  c_line_position: 0.3      # C线相对位置 (0-1)
  t_line_position: 0.7      # T线相对位置 (0-1)
  line_width: 0.1           # 线条检测宽度
  line_height: 0.8          # 线条高度
  min_line_length: 20       # 最小线条长度（像素）

thresholds:
  c_line_valid: 50          # C线有效阈值
  t_line_positive: 40       # T线阳性阈值
  t_line_weak: 20           # T线弱阳性阈值
  quality_min: 0.3          # 最小质量分数

preprocessing:
  denoise: true             # 是否降噪
  contrast_enhance: true    # 是否增强对比度
  rotation_correction: true # 是否旋转校正
  resize_width: 800         # 调整图像宽度

colors:
  target_color: red         # 目标颜色 (red/blue/purple)
  color_tolerance: 30       # 颜色容差
```

### 参数说明

#### 线条位置
- `c_line_position`: C线（质控线）的期望位置，0表示图像最左侧，1表示最右侧
- `t_line_position`: T线（测试线）的期望位置
- 软件会在期望位置±20%的范围内搜索线条

#### 阈值设置
- `c_line_valid`: C线强度低于此值时，测试结果判定为无效
- `t_line_positive`: T线强度高于此值时，判定为阳性
- `t_line_weak`: T线强度在此值与阳性阈值之间时，判定为弱阳性

#### 颜色设置
- `red`: 适用于大多数胶体金试剂条（红色显色）
- `blue`: 适用于蓝色显色的试剂条
- `purple`: 适用于紫色显色的试剂条

---

## 高级功能

### 1. 自定义预处理

```python
from lfa_reader.core.preprocessor import ImagePreprocessor
from lfa_reader.utils.config import Config

# 创建自定义配置
config = Config()
config.set('preprocessing.denoise', False)
config.set('preprocessing.contrast_enhance', True)

# 使用自定义配置
analyzer = LFAAnalyzer(config=config)
```

### 2. 访问中间结果

```python
from lfa_reader.core.preprocessor import ImagePreprocessor
from lfa_reader.core.detector import LineDetector
import cv2

# 初始化各模块
preprocessor = ImagePreprocessor()
detector = LineDetector()

# 读取图像
image = cv2.imread('test.jpg')

# 预处理
preprocessed, info = preprocessor.preprocess(image)
print(f"预处理信息: {info}")

# 提取试剂条区域
strip, strip_info = preprocessor.extract_test_strip_region(preprocessed)
print(f"试剂条区域: {strip_info}")

# 检测线条
detection_result = detector.detect_lines(strip)
print(f"C线位置: {detection_result['c_line']['x_position']}")
print(f"T线位置: {detection_result['t_line']['x_position']}")
```

### 3. 可视化检测过程

```python
from lfa_reader.core.detector import LineDetector
import cv2

detector = LineDetector()
image = cv2.imread('test.jpg')

# 检测线条
result = detector.detect_lines(image)

# 可视化
vis_image = detector.visualize_detection(image, result)
cv2.imwrite('detection_visualization.jpg', vis_image)
```

### 4. 批量处理并生成Excel报告

```python
from lfa_reader import LFAAnalyzer
import pandas as pd

analyzer = LFAAnalyzer()
image_paths = ['test1.jpg', 'test2.jpg', 'test3.jpg']

results = analyzer.analyze_batch(image_paths)

# 转换为DataFrame
data = []
for r in results:
    if r['success']:
        result = r['result']
        data.append({
            '图像': r['image_path'],
            '结果': result['interpretation'],
            '置信度': result['confidence'],
            'C线强度': result['c_line_intensity'],
            'T线强度': result['t_line_intensity'],
            '质量分数': result['quality_score']
        })

df = pd.DataFrame(data)
df.to_excel('report.xlsx', index=False)
```

---

## 常见问题

### Q1: 图像质量要求

**A:** 为获得最佳结果，请确保：
- 图像清晰，焦距准确
- 光照均匀，避免阴影和强光反射
- 尽量垂直拍摄，避免过度倾斜
- 背景简洁，最好是单色背景
- 图像分辨率至少 800x600 像素

### Q2: 如何处理检测不到线条的情况

**A:** 可以尝试：
1. 调整线条位置参数 `c_line_position` 和 `t_line_position`
2. 降低阈值 `c_line_valid` 和 `t_line_positive`
3. 检查颜色设置是否正确（red/blue/purple）
4. 关闭某些预处理选项，如 `rotation_correction`

### Q3: 如何提高检测准确率

**A:** 建议：
1. 使用高质量图像（良好的光照、清晰度）
2. 根据实际试剂条调整阈值参数
3. 使用已知结果的图像进行阈值校准
4. 启用所有预处理选项
5. 在稳定的环境中拍摄图像

### Q4: 如何适配不同类型的试剂条

**A:** 可以：
1. 创建针对该类型试剂条的配置文件
2. 使用一批已知结果的图像进行测试
3. 调整线条位置参数以匹配实际布局
4. 根据实际显色强度调整阈值
5. 选择正确的颜色类型

### Q5: API部署到生产环境

**A:** 建议：
```bash
# 使用gunicorn部署
pip install gunicorn
gunicorn lfa_reader.api.app:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000

# 或使用Docker
docker build -t lfa-reader .
docker run -p 8000:8000 lfa-reader
```

### Q6: 批量处理大量图像时的性能优化

**A:** 可以：
1. 降低 `resize_width` 减少处理时间
2. 关闭不必要的预处理选项
3. 使用多进程处理（需要额外开发）
4. 分批处理而不是一次性加载所有图像

### Q7: 结果不稳定怎么办

**A:** 建议：
1. 标准化拍摄流程和环境
2. 使用固定的拍摄设备和位置
3. 添加白平衡校准步骤
4. 记录环境参数（光照、温度等）
5. 对同一试剂条多次拍摄取平均值

---

## 技术支持

如有问题或建议，请提交Issue或联系开发团队。

## 许可证

MIT License
