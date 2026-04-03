"""
ML Model Evaluation Script

This script calculates standard performance metrics for the models used.
- WER (Word Error Rate) for the Speech-to-Text model.
- ROUGE for the Summarization model.
"""

from jiwer import wer
from rouge_score import rouge_scorer

def evaluate_stt(reference, hypothesis):
    """Word Error Rate (WER): Lower is better."""
    error = wer(reference, hypothesis)
    print(f"Transcription WER: {error:.4f}")
    return error

def evaluate_summarization(reference, hypothesis):
    """ROUGE Scores: Higher is better."""
    scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
    scores = scorer.score(reference, hypothesis)
    
    print("Summarization ROUGE Scores:")
    for metric in ['rouge1', 'rouge2', 'rougeL']:
        print(f"  {metric.upper()}: Precision={scores[metric].precision:.4f}, Recall={scores[metric].recall:.4f}, F1={scores[metric].fmeasure:.4f}")
    return scores

if __name__ == "__main__":
    print("="*40)
    print("   ML Pipeline Evaluation Metrics")
    print("="*40)
    
    # Mock data for demonstration
    ref_transcript = "hello welcome to this machine learning project video where we build cool things"
    hyp_transcript = "hello welcome to the machine learning predict video where we build cool things" # 1 artificial error inserted
    
    print("\n--- Speech-to-Text Evaluation ---")
    evaluate_stt(ref_transcript, hyp_transcript)
    
    ref_summary = "This video is about building cool things in a machine learning project."
    hyp_summary = "Welcome to the machine learning predict video where we build cool things."
    
    print("\n--- Summarization (Blog Generation) Evaluation ---")
    evaluate_summarization(ref_summary, hyp_summary)
    
    print("\n[Note] For your final project report, you could run these functions against 10 sample videos to show aggregate metric scores!")
