"""
Export BlingByDee analytics data for Power BI and Tableau.
Run this script to generate CSV/JSON files ready for import into BI tools.
"""

import pandas as pd
import os
import json
from datetime import datetime

OUTPUT_DIR = "exports"


def export_for_bi(df: pd.DataFrame):
    """Export all analytics data in BI-ready formats."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    
    df.to_csv(f"{OUTPUT_DIR}/tweets_raw.csv", index=False)
    print(f"✓ Raw tweets exported: {OUTPUT_DIR}/tweets_raw.csv")
    
    sentiment_summary = df.groupby(["sentiment", "location"]).agg({
        "likes": "sum",
        "retweets": "sum", 
        "comments": "sum",
        "engagement": ["sum", "mean"],
        "id": "count"
    }).reset_index()
    sentiment_summary.columns = ["sentiment", "location", "total_likes", "total_retweets", 
                                 "total_comments", "total_engagement", "avg_engagement", "tweet_count"]
    sentiment_summary.to_csv(f"{OUTPUT_DIR}/sentiment_by_location.csv", index=False)
    print(f"✓ Sentiment by location: {OUTPUT_DIR}/sentiment_by_location.csv")
    
    df["day"] = df["timestamp"].dt.date
    time_series = df.groupby(["day", "sentiment"]).agg({
        "likes": "sum",
        "retweets": "sum",
        "comments": "sum",
        "engagement": "sum",
        "id": "count"
    }).reset_index()
    time_series.columns = ["date", "sentiment", "likes", "retweets", "comments", "engagement", "tweet_count"]
    time_series["date"] = time_series["date"].astype(str)
    time_series.to_csv(f"{OUTPUT_DIR}/sentiment_timeseries.csv", index=False)
    print(f"✓ Time series: {OUTPUT_DIR}/sentiment_timeseries.csv")
    
    influencer_summary = df[df["is_influencer"] == True].groupby(["username", "sentiment"]).agg({
        "followers": "first",
        "likes": "sum",
        "retweets": "sum",
        "comments": "sum",
        "engagement": "sum",
        "id": "count"
    }).reset_index()
    influencer_summary.columns = ["username", "sentiment", "followers", "likes", 
                                   "retweets", "comments", "engagement", "tweet_count"]
    influencer_summary.to_csv(f"{OUTPUT_DIR}/influencer_metrics.csv", index=False)
    print(f"✓ Influencer metrics: {OUTPUT_DIR}/influencer_metrics.csv")
    
    location_summary = df.groupby("location").agg({
        "likes": "sum",
        "retweets": "sum",
        "comments": "sum",
        "engagement": "sum",
        "id": "count",
        "followers": "mean"
    }).reset_index()
    location_summary.columns = ["location", "total_likes", "total_retweets", 
                                "total_comments", "total_engagement", "tweet_count", "avg_followers"]
    location_summary.to_csv(f"{OUTPUT_DIR}/location_summary.csv", index=False)
    print(f"✓ Location summary: {OUTPUT_DIR}/location_summary.csv")
    
    hashtag_data = []
    for _, row in df.iterrows():
        for tag in str(row["hashtags"]).split(","):
            tag = tag.strip()
            if tag:
                hashtag_data.append({
                    "hashtag": tag,
                    "likes": row["likes"],
                    "retweets": row["retweets"],
                    "comments": row["comments"],
                    "engagement": row["engagement"],
                    "sentiment": row["sentiment"],
                    "location": row["location"]
                })
    hashtag_df = pd.DataFrame(hashtag_data)
    hashtag_summary = hashtag_df.groupby(["hashtag", "sentiment"]).agg({
        "likes": "sum",
        "retweets": "sum",
        "comments": "sum",
        "engagement": "sum",
        "location": "count"
    }).reset_index()
    hashtag_summary.columns = ["hashtag", "sentiment", "likes", "retweets", "comments", "engagement", "usage_count"]
    hashtag_summary.to_csv(f"{OUTPUT_DIR}/hashtag_sentiment.csv", index=False)
    print(f"✓ Hashtag sentiment: {OUTPUT_DIR}/hashtag_sentiment.csv")
    
    summary = {
        "export_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "total_tweets": len(df),
        "sentiment_distribution": df["sentiment"].value_counts().to_dict(),
        "total_engagement": int(df["engagement"].sum()),
        "total_likes": int(df["likes"].sum()),
        "total_retweets": int(df["retweets"].sum()),
        "total_comments": int(df["comments"].sum()),
        "countries_covered": df["location"].nunique(),
        "date_range": {
            "start": df["timestamp"].min().strftime("%Y-%m-%d"),
            "end": df["timestamp"].max().strftime("%Y-%m-%d")
        },
        "top_hashtags": df["hashtags"].str.split(",").explode().str.strip().value_counts().head(10).to_dict(),
        "top_locations": df["location"].value_counts().head(10).to_dict()
    }
    
    with open(f"{OUTPUT_DIR}/dashboard_summary.json", "w") as f:
        json.dump(summary, f, indent=2)
    print(f"✓ Dashboard summary: {OUTPUT_DIR}/dashboard_summary.json")
    
    print(f"\n✅ All exports saved to: {OUTPUT_DIR}/")
    print("\n📊 Power BI Import Instructions:")
    print("   1. Open Power BI Desktop")
    print("   2. Get Data > Folder > Select the 'exports' folder")
    print("   3. Combine and transform the CSV files as needed")
    print("   4. Use dashboard_summary.json for static KPI cards")
    print("\n📊 Tableau Import Instructions:")
    print("   1. Open Tableau Desktop")
    print("   2. Connect > Text File > Select individual CSV files")
    print("   3. Create relationships if needed for combined analysis")
    print("   4. Build dashboards using the pre-aggregated summary tables")


if __name__ == "__main__":
    import sys
    sys.path.insert(0, os.path.dirname(__file__))
    from utils.data_loader import load_data
    
    df = load_data()
    export_for_bi(df)
