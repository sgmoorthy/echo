from typing import List, Dict
import logging

try:
    from rouge_score import rouge_scorer
except ImportError:
    rouge_scorer = None

logger = logging.getLogger(__name__)

def evaluate_summary(original_texts: List[str], ai_summary: str) -> Dict[str, float]:
    """
    Evaluates an AI-generated daily digest against the original message logs using ROUGE.
    """
    if not rouge_scorer:
        logger.warning("rouge_score package not installed. Skipping local eval.")
        return {}

    scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
    
    # Concatenate the origin texts to form the reference document
    reference = " ".join(original_texts)
    scores = scorer.score(reference, ai_summary)
    
    return {
        "rouge1_fmeasure": scores['rouge1'].fmeasure,
        "rouge2_fmeasure": scores['rouge2'].fmeasure,
        "rougeL_fmeasure": scores['rougeL'].fmeasure
    }
