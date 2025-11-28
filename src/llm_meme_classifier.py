"""
LLM Meme 分类器
使用 LLM（OpenAI/Claude）进行 meme 检测和分类
"""
from typing import List, Dict, Optional
from loguru import logger
import json


class LLMMemeClassifier:
    """使用 LLM 进行 meme 分类"""
    
    def __init__(self, api_key: Optional[str] = None, provider: str = 'openai'):
        self.api_key = api_key
        self.provider = provider
        self.enabled = api_key is not None
        
        if not self.enabled:
            logger.warning("LLM API key 未配置，将使用规则-based 分类")
    
    def classify_with_llm(self, term: str, context: Dict = None) -> Dict:
        """
        使用 LLM 分类 meme
        
        Args:
            term: 待分类的词/短语
            context: 上下文信息（来源平台、出现次数等）
        
        Returns:
            Dict: 分类结果
        """
        if not self.enabled:
            return self._fallback_classify(term, context)
        
        try:
            if self.provider == 'openai':
                return self._classify_with_openai(term, context)
            elif self.provider == 'anthropic':
                return self._classify_with_claude(term, context)
            else:
                return self._fallback_classify(term, context)
        except Exception as e:
            logger.error(f"LLM 分类失败: {e}")
            return self._fallback_classify(term, context)
    
    def _classify_with_openai(self, term: str, context: Dict = None) -> Dict:
        """使用 OpenAI API 分类"""
        try:
            import openai
            
            if not self.api_key:
                return self._fallback_classify(term, context)
            
            openai.api_key = self.api_key
            
            prompt = f"""分析以下词/短语是否是新的 meme 或网络流行语：

词/短语: "{term}"
上下文: {json.dumps(context, ensure_ascii=False) if context else '无'}

请返回 JSON 格式：
{{
  "is_meme": true/false,
  "category": "political/ai/image/video/language/culture/unknown",
  "confidence": 0.0-1.0,
  "description": "简短描述",
  "language_breakout": true/false,
  "virality_potential": "low/medium/high"
}}"""

            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "你是一个专业的 meme 和网络流行语分析专家。"},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
            )
            
            result_text = response.choices[0].message.content
            # 尝试解析 JSON
            try:
                result = json.loads(result_text)
                return result
            except:
                # 如果返回的不是 JSON，尝试提取
                return self._parse_llm_response(result_text)
        
        except ImportError:
            logger.warning("openai 库未安装，使用 fallback 分类")
            return self._fallback_classify(term, context)
        except Exception as e:
            logger.error(f"OpenAI API 调用失败: {e}")
            return self._fallback_classify(term, context)
    
    def _classify_with_claude(self, term: str, context: Dict = None) -> Dict:
        """使用 Claude API 分类"""
        # 类似 OpenAI 的实现
        return self._fallback_classify(term, context)
    
    def _parse_llm_response(self, text: str) -> Dict:
        """解析 LLM 的文本响应"""
        # 简单的文本解析
        is_meme = 'meme' in text.lower() or '流行' in text or '梗' in text
        
        return {
            'is_meme': is_meme,
            'category': 'unknown',
            'confidence': 0.5,
            'description': text[:100],
            'language_breakout': False,
            'virality_potential': 'medium',
        }
    
    def _fallback_classify(self, term: str, context: Dict = None) -> Dict:
        """Fallback 分类（基于规则）"""
        from .meme_detector import MemeDetector
        
        detector = MemeDetector()
        classification = detector.classify_meme(term, context)
        
        return {
            'is_meme': classification['confidence'] > 0.3,
            'category': classification['primary_category'],
            'confidence': classification['confidence'],
            'description': f"基于规则分类: {classification['primary_category']}",
            'language_breakout': classification['is_language_breakout'],
            'virality_potential': 'medium',
        }
    
    def batch_classify(self, terms: List[str], context_list: List[Dict] = None) -> List[Dict]:
        """批量分类"""
        results = []
        context_list = context_list or [{}] * len(terms)
        
        for term, context in zip(terms, context_list):
            result = self.classify_with_llm(term, context)
            result['term'] = term
            results.append(result)
        
        return results



