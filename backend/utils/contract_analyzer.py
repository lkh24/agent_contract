"""
合同分析工具类
基于QwQ-Max模型的合同风险探测核心功能
"""

import re
from typing import List, Dict, Optional

class ContractAnalyzer:
    """合同分析工具类"""
    
    def __init__(self):
        # 空白项识别模式
        self.blank_patterns = [
            r'______',
            r'（[^）]*?）',
            r'未明确',
            r'具体.*?未约定'
        ]
        
        # 法典引用库
        self.legal_refs = {
            '付款义务': {
                'law': '民法典',
                'article': '第五百零九条',
                'url': 'https://example.com/civil-code/509',
                'description': '合同履行应当遵循诚信原则'
            },
            '违约责任': {
                'law': '民法典',
                'article': '第五百七十七条',
                'url': 'https://example.com/civil-code/577',
                'description': '当事人一方不履行合同义务...应当承担违约责任'
            }
        }
    
    def analyze(self, text: str, standpoint: str = "甲方") -> Dict:
        """分析合同文本"""
        blank_items = self._extract_blanks(text, standpoint)
        risks = self._extract_risks(text, standpoint)
        
        return {
            "blank_items": blank_items,
            "risks": risks
        }
    
    def _extract_blanks(self, text: str, standpoint: str) -> List[Dict]:
        """提取空白项"""
        blanks = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            for pattern in self.blank_patterns:
                if re.search(pattern, line):
                    content = self._get_blank_content(line, standpoint)
                    blanks.append({
                        "id": f"BLANK_{len(blanks)+1:03d}",
                        "content": content,
                        "position": f"第{i+1}行",
                        "confidence": 0.85,
                        "type": self._get_blank_type(line)
                    })
        
        return blanks
    
    def _extract_risks(self, text: str, standpoint: str) -> List[Dict]:
        """提取风险项"""
        risks = []
        
        # 模拟QwQ-Max分析结果
        if '付款' in text and '未明确' in text:
            risks.append({
                "id": "RISK_001",
                "title": "无交易背景的单向付款义务",
                "severity": "high",
                "original_text": text[:40] + "..." if len(text) > 40 else text,
                "expert_advice": "必须明确付款对应的合同标的、双方权利义务及付款前提条件",
                "legal_references": [self.legal_refs['付款义务']],
                "comparison": {
                    "original": text[:25] + "..." if len(text) > 25 else text,
                    "suggested": f"基于{standpoint}已按本合同约定完成[具体合同标的]，经对方验收合格后，{standpoint}向对方支付款项人民币1111111111元"
                }
            }
        )
        
        return risks
    
    def _get_blank_content(self, line: str, standpoint: str) -> str:
        """
        根据行内容生成空白项描述
        
        Args:
            line (str): 当前行文本
            standpoint (str): 立场选择
            
        Returns:
            str: 空白项描述文本
        """
        if any(k in line for k in ['主体', '甲方', '乙方']):
            return f"合同主体信息（{standpoint}、对方身份未明确）"
        elif '付款' in line:
            return f"付款条件（未约定付款前提）"
        return "待填写项（内容未明确）"
    
    def _get_blank_type(self, line: str) -> str:
        """
        根据行内容分类空白项类型
        
        Args:
            line (str): 当前行文本
            
        Returns:
            str: 空白项类型（主体信息/付款条件/其他）
        """
        if any(k in line for k in ['主体', '名称']):
            return "主体信息"
        elif '付款' in line:
            return "付款条件"
        return "其他"