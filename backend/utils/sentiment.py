# -*- coding: utf-8 -*-
"""情感分析工具"""
from snownlp import SnowNLP
import jieba
import jieba.analyse


def analyze_sentiment(text):
    """
    对文本进行情感分析
    返回: (score, emotion_type, keywords)
    - score: 0-1之间的情感分值
    - emotion_type: positive/neutral/negative
    - keywords: 关键词列表
    """
    if not text or not text.strip():
        return 0.5, 'neutral', ''

    # 使用SnowNLP计算情感分值
    try:
        s = SnowNLP(text)
        score = round(s.sentiments, 4)
    except Exception:
        score = 0.5

    # 判定情绪类型
    if score > 0.6:
        emotion_type = 'positive'
    elif score < 0.4:
        emotion_type = 'negative'
    else:
        emotion_type = 'neutral'

    # 使用jieba提取关键词
    try:
        keywords_list = jieba.analyse.extract_tags(text, topK=5)
        keywords = ','.join(keywords_list)
    except Exception:
        keywords = ''

    return score, emotion_type, keywords
