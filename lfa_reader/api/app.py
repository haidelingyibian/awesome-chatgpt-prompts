"""FastAPI Web应用"""

import io
import cv2
import numpy as np
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import base64

from lfa_reader import LFAAnalyzer


app = FastAPI(
    title="胶体金层析检测图片判读API",
    description="用于自动分析和判读胶体金层析检测试剂条图像的Web API",
    version="1.0.0"
)

# 配置CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 全局分析器实例
analyzer = LFAAnalyzer()


class AnalysisResponse(BaseModel):
    """分析响应模型"""
    interpretation: str
    confidence: float
    c_line_intensity: float
    t_line_intensity: float
    c_line_detected: bool
    t_line_detected: bool
    quality_score: float
    warnings: list
    metadata: dict


class ThresholdUpdate(BaseModel):
    """阈值更新模型"""
    threshold_name: str
    value: float


@app.get("/")
async def root():
    """根路径"""
    return {
        "message": "胶体金层析检测图片判读API",
        "version": "1.0.0",
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    """健康检查"""
    return {"status": "healthy"}


@app.post("/analyze", response_model=AnalysisResponse)
async def analyze_image(file: UploadFile = File(...)):
    """
    分析上传的图像
    
    Args:
        file: 上传的图像文件
        
    Returns:
        分析结果
    """
    try:
        # 读取上传的文件
        contents = await file.read()
        
        # 将字节转换为numpy数组
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="无法解码图像文件")
        
        # 分析图像
        result = analyzer.analyze(image)
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@app.post("/analyze/visualize")
async def analyze_with_visualization(file: UploadFile = File(...)):
    """
    分析图像并返回可视化结果
    
    Args:
        file: 上传的图像文件
        
    Returns:
        包含分析结果和可视化图像的JSON
    """
    try:
        # 读取上传的文件
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="无法解码图像文件")
        
        # 分析图像
        result = analyzer.analyze(image, save_visualization=True, 
                                 output_path="temp_vis.jpg")
        
        # 读取可视化结果
        vis_image = cv2.imread("temp_vis.jpg")
        _, buffer = cv2.imencode('.jpg', vis_image)
        
        # 转换为base64
        img_base64 = base64.b64encode(buffer).decode('utf-8')
        
        return {
            "result": result,
            "visualization": f"data:image/jpeg;base64,{img_base64}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@app.post("/analyze/report")
async def analyze_with_report(file: UploadFile = File(...)):
    """
    分析图像并生成文本报告
    
    Args:
        file: 上传的图像文件
        
    Returns:
        包含分析结果和文本报告的JSON
    """
    try:
        # 读取上传的文件
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        image = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if image is None:
            raise HTTPException(status_code=400, detail="无法解码图像文件")
        
        # 分析图像
        result = analyzer.analyze(image)
        
        # 生成报告
        report = analyzer.generate_report(result)
        
        return {
            "result": result,
            "report": report
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")


@app.get("/thresholds")
async def get_thresholds():
    """获取当前阈值配置"""
    thresholds = {
        'c_line_valid': analyzer.get_threshold('c_line_valid'),
        't_line_positive': analyzer.get_threshold('t_line_positive'),
        't_line_weak': analyzer.get_threshold('t_line_weak'),
    }
    return thresholds


@app.post("/thresholds")
async def update_threshold(threshold_update: ThresholdUpdate):
    """
    更新阈值
    
    Args:
        threshold_update: 阈值更新信息
        
    Returns:
        更新后的阈值
    """
    try:
        analyzer.set_threshold(
            threshold_update.threshold_name,
            threshold_update.value
        )
        
        return {
            "message": "阈值已更新",
            "threshold_name": threshold_update.threshold_name,
            "new_value": threshold_update.value
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"更新失败: {str(e)}")


@app.get("/config")
async def get_config():
    """获取当前配置"""
    return analyzer.config.config


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
