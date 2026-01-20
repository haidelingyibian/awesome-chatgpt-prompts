#!/bin/bash

echo "=========================================="
echo "胶体金层析检测图片判读软件 - 快速启动"
echo "=========================================="
echo ""

# 检查Python版本
echo "检查Python版本..."
python3 --version

if [ $? -ne 0 ]; then
    echo "错误: 未找到Python3。请先安装Python 3.8或更高版本。"
    exit 1
fi

# 创建虚拟环境（可选）
echo ""
echo "是否创建虚拟环境? (y/n)"
read -r create_venv

if [ "$create_venv" = "y" ] || [ "$create_venv" = "Y" ]; then
    echo "创建虚拟环境..."
    python3 -m venv venv
    
    # 激活虚拟环境
    echo "激活虚拟环境..."
    source venv/bin/activate
fi

# 安装依赖
echo ""
echo "安装依赖包..."
pip install -r requirements.txt

if [ $? -ne 0 ]; then
    echo "错误: 依赖安装失败。"
    exit 1
fi

echo ""
echo "安装完成！"
echo ""
echo "=========================================="
echo "使用方法:"
echo "=========================================="
echo ""
echo "1. 运行示例:"
echo "   python examples/example_usage.py"
echo ""
echo "2. 分析单张图像:"
echo "   python -m lfa_reader.cli analyze your_image.jpg"
echo ""
echo "3. 批量分析:"
echo "   python -m lfa_reader.cli batch ./images/"
echo ""
echo "4. 启动API服务器:"
echo "   python -m lfa_reader.api"
echo ""
echo "5. 运行测试:"
echo "   python -m pytest tests/"
echo ""
echo "=========================================="
echo ""
echo "是否运行示例程序? (y/n)"
read -r run_example

if [ "$run_example" = "y" ] || [ "$run_example" = "Y" ]; then
    echo ""
    echo "运行示例程序..."
    python examples/example_usage.py
fi

echo ""
echo "安装和配置完成！"
