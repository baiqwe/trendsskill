"""
NLP关键词提取模块
支持KeyBERT和YAKE两种方法
"""
from typing import List, Dict, Tuple
from loguru import logger
from ..config import Config

try:
    from keybert import KeyBERT
    KEYBERT_AVAILABLE = True
except ImportError:
    KEYBERT_AVAILABLE = False
    logger.warning("KeyBERT未安装，将使用YAKE")

try:
    import yake
    YAKE_AVAILABLE = True
except ImportError:
    YAKE_AVAILABLE = False
    logger.warning("YAKE未安装，关键词提取可能不可用")


class KeywordExtractor:
    """关键词提取器"""
    
    def __init__(self, config: Config):
        self.config = config
        self.nlp_config = config.get('nlp', {})
        self.method = self.nlp_config.get('method', 'keybert')
        
        # 初始化模型
        if self.method == 'keybert' and KEYBERT_AVAILABLE:
            self.model = KeyBERT()
            logger.info("使用KeyBERT进行关键词提取")
        elif self.method == 'yake' and YAKE_AVAILABLE:
            self.model = None  # YAKE不需要预加载模型
            logger.info("使用YAKE进行关键词提取")
        else:
            if not KEYBERT_AVAILABLE and not YAKE_AVAILABLE:
                raise ImportError("KeyBERT和YAKE都未安装，请安装至少一个")
            # 自动降级
            if KEYBERT_AVAILABLE:
                self.method = 'keybert'
                self.model = KeyBERT()
                logger.warning("降级使用KeyBERT")
            else:
                self.method = 'yake'
                self.model = None
                logger.warning("降级使用YAKE")
    
    def extract_keywords(self, texts: List[str]) -> List[Tuple[str, float]]:
        """
        从文本列表中提取关键词
        
        Args:
            texts: 文本列表
            
        Returns:
            List[Tuple[str, float]]: (关键词, 分数) 的列表，按分数降序排列
        """
        if not texts:
            return []
        
        # 合并所有文本
        combined_text = ' '.join(texts)
        
        if self.method == 'keybert':
            return self._extract_with_keybert(combined_text)
        else:
            return self._extract_with_yake(combined_text)
    
    def _extract_with_keybert(self, text: str) -> List[Tuple[str, float]]:
        """使用KeyBERT提取关键词"""
        keyphrase_ngram_range = tuple(self.nlp_config.get('keyphrase_ngram_range', [1, 2]))
        top_n = self.nlp_config.get('top_n', 10)
        stop_words = self.nlp_config.get('stop_words', 'english')
        
        try:
            keywords = self.model.extract_keywords(
                text,
                keyphrase_ngram_range=keyphrase_ngram_range,
                stop_words=stop_words,
                top_n=top_n * 2  # 提取更多，后续会过滤
            )
            return keywords
        except Exception as e:
            logger.error(f"KeyBERT提取失败: {e}")
            return []
    
    def _extract_with_yake(self, text: str) -> List[Tuple[str, float]]:
        """使用YAKE提取关键词"""
        keyphrase_ngram_range = self.nlp_config.get('keyphrase_ngram_range', [1, 2])
        top_n = self.nlp_config.get('top_n', 10)
        language = "en"
        
        try:
            # YAKE参数
            max_ngram_size = max(keyphrase_ngram_range)
            deduplication_threshold = 0.7
            numOfKeywords = top_n * 2  # 提取更多，后续会过滤
            
            kw_extractor = yake.KeywordExtractor(
                lan=language,
                n=max_ngram_size,
                dedupLim=deduplication_threshold,
                top=numOfKeywords
            )
            
            keywords = kw_extractor.extract_keywords(text)
            
            # YAKE返回的格式是 (keyword, score)，分数越低越好
            # 转换为 (keyword, 1-score) 使其与KeyBERT格式一致（分数越高越好）
            keywords = [(kw, 1 - score) for kw, score in keywords]
            
            return keywords
        except Exception as e:
            logger.error(f"YAKE提取失败: {e}")
            return []
    
    def extract_from_documents(self, documents: List[Dict]) -> Dict[str, List[Tuple[str, float]]]:
        """
        从多个文档中分别提取关键词
        
        Args:
            documents: 文档列表，每个文档包含'text'字段
            
        Returns:
            Dict[str, List[Tuple[str, float]]]: 文档ID到关键词列表的映射
        """
        results = {}
        
        for i, doc in enumerate(documents):
            text = doc.get('text', '')
            if text:
                keywords = self.extract_keywords([text])
                results[f"doc_{i}"] = keywords
        
        return results




