"""
AI 分析器
使用 OpenAI 或 Gemini 分析关键词的工具属性和变现潜力
"""
from typing import Dict, Optional
from loguru import logger
import json


class AIAnalyzer:
    """AI 分析器"""
    
    def __init__(self, provider: str = 'openai', api_key: Optional[str] = None):
        self.provider = provider
        self.api_key = api_key
        self.enabled = api_key is not None
        
        if not self.enabled:
            logger.warning("AI API key 未配置，将使用规则-based 分析")
    
    def analyze_keyword(self, keyword: str, seed_word: str = '') -> Dict:
        """
        分析关键词的工具属性和变现潜力
        
        Args:
            keyword: 待分析的关键词
            seed_word: 来源词根
            
        Returns:
            Dict: 分析结果
        """
        if not self.enabled:
            return self._fallback_analysis(keyword, seed_word)
        
        try:
            if self.provider == 'openai':
                return self._analyze_with_openai(keyword, seed_word)
            elif self.provider == 'gemini':
                return self._analyze_with_gemini(keyword, seed_word)
            else:
                return self._fallback_analysis(keyword, seed_word)
        except Exception as e:
            logger.error(f"AI 分析失败: {e}")
            return self._fallback_analysis(keyword, seed_word)
    
    def _analyze_with_openai(self, keyword: str, seed_word: str = '') -> Dict:
        """使用 OpenAI API 分析"""
        try:
            import openai
            
            if not self.api_key:
                return self._fallback_analysis(keyword, seed_word)
            
            client = openai.OpenAI(api_key=self.api_key)
            
            prompt = f"""我是一个独立开发者，正在寻找微型工具站（Micro-SaaS）的建站机会。

我会给你一个从 Google Trends 抓取到的【飙升关键词】：{keyword}
来源词根：{seed_word}

请帮我分析这个词，并以 JSON 格式返回以下信息：

{{
  "is_tool": true/false,  // 用户搜这个词是想找一个软件/在线工具吗？(如果只是搜新闻或图片，返回 false)
  "score": 1-5,  // 作为独立开发者的开发推荐指数（1=不适合，5=非常适合）
  "intent": "一句话描述用户搜索意图",
  "mvp_idea": "如果适合开发，请用一句话描述 MVP 功能；如果不适合，留空"
}}

只返回 JSON，不要其他废话。"""
            
            response = client.chat.completions.create(
                model="gpt-4o-mini",  # 使用便宜的模型
                messages=[
                    {"role": "system", "content": "你是一个专业的 SaaS 产品分析专家，擅长识别工具类产品的机会。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                response_format={"type": "json_object"}  # 强制返回 JSON
            )
            
            result_text = response.choices[0].message.content
            result = json.loads(result_text)
            
            return {
                'is_tool': result.get('is_tool', False),
                'score': result.get('score', 0),
                'intent': result.get('intent', ''),
                'mvp_idea': result.get('mvp_idea', ''),
            }
        
        except ImportError:
            logger.warning("openai 库未安装，使用 fallback 分析")
            return self._fallback_analysis(keyword, seed_word)
        except Exception as e:
            logger.error(f"OpenAI API 调用失败: {e}")
            return self._fallback_analysis(keyword, seed_word)
    
    def _analyze_with_gemini(self, keyword: str, seed_word: str = '') -> Dict:
        """使用 Google Gemini API 分析"""
        try:
            import google.generativeai as genai
            
            if not self.api_key:
                return self._fallback_analysis(keyword, seed_word)
            
            genai.configure(api_key=self.api_key)
            model = genai.GenerativeModel('gemini-pro')
            
            prompt = f"""我是一个独立开发者，正在寻找微型工具站（Micro-SaaS）的建站机会。

我会给你一个从 Google Trends 抓取到的【飙升关键词】：{keyword}
来源词根：{seed_word}

请帮我分析这个词，并以 JSON 格式返回以下信息：

{{
  "is_tool": true/false,
  "score": 1-5,
  "intent": "一句话描述用户搜索意图",
  "mvp_idea": "如果适合开发，请用一句话描述 MVP 功能；如果不适合，留空"
}}

只返回 JSON，不要其他废话。"""
            
            response = model.generate_content(prompt)
            result_text = response.text.strip()
            
            # 尝试提取 JSON
            if '```json' in result_text:
                result_text = result_text.split('```json')[1].split('```')[0].strip()
            elif '```' in result_text:
                result_text = result_text.split('```')[1].split('```')[0].strip()
            
            result = json.loads(result_text)
            
            return {
                'is_tool': result.get('is_tool', False),
                'score': result.get('score', 0),
                'intent': result.get('intent', ''),
                'mvp_idea': result.get('mvp_idea', ''),
            }
        
        except ImportError:
            logger.warning("google-generativeai 库未安装，使用 fallback 分析")
            return self._fallback_analysis(keyword, seed_word)
        except Exception as e:
            logger.error(f"Gemini API 调用失败: {e}")
            return self._fallback_analysis(keyword, seed_word)
    
    def _fallback_analysis(self, keyword: str, seed_word: str = '') -> Dict:
        """Fallback 分析（基于规则）"""
        keyword_lower = keyword.lower()
        
        # 工具类关键词特征
        tool_indicators = [
            'generator', 'creator', 'maker', 'tool', 'converter',
            'calculator', 'editor', 'formatter', 'checker', 'analyzer',
            'free', 'online', 'app', 'software'
        ]
        
        is_tool = any(indicator in keyword_lower for indicator in tool_indicators)
        
        # 简单评分
        score = 3 if is_tool else 1
        
        return {
            'is_tool': is_tool,
            'score': score,
            'intent': f"用户可能想找与 '{keyword}' 相关的工具",
            'mvp_idea': '基于规则分析，建议进一步评估' if is_tool else '',
        }


