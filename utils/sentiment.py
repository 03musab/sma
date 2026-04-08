"""Sentiment analysis utilities using VADER."""

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

COLORS = {
    "Positive": "#00D4AA",
    "Negative": "#FF4B6E",
    "Neutral":  "#8B8FA8",
}


def score(text: str) -> dict:
    return _analyzer.polarity_scores(text)


def label(compound: float) -> str:
    if compound >= 0.05:
        return "Positive"
    elif compound <= -0.05:
        return "Negative"
    return "Neutral"
