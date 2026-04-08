"""
Generate a synthetic yet realistic dataset of tweets about the iPhone 15 launch.
Saves to data/tweets.csv — run once or call generate() from other modules.
"""

import pandas as pd
import numpy as np
import random
from faker import Faker
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer
from datetime import datetime, timedelta
import os

fake = Faker()
analyzer = SentimentIntensityAnalyzer()

POSITIVE_TWEETS = [
    "Just got my hands on the new iPhone 15 Pro! The camera is absolutely insane 🔥 #iPhone15 #AppleEvent",
    "The Dynamic Island on the iPhone 15 is a game changer. Apple never disappoints! 🍎 #iPhone15Pro",
    "Switched from Android to iPhone 15 and I have ZERO regrets. Best purchase of the year! #AppleEvent #iPhone15",
    "That USB-C upgrade on the iPhone 15 is finally here! Thank you Apple 🙌 #iPhone15 #Apple",
    "The new iPhone 15 titanium finish looks GORGEOUS. Worth every penny 💰 #iPhoneLaunch",
    "iPhone 15 camera shoots 48MP by default now?! That's insane value 📸 #iPhone15Pro #Apple",
    "Apple did it again. iPhone 15 Pro Max has the best display I've ever seen on a phone 😍 #AppleEvent",
    "Pre-ordered my iPhone 15 Pro Max! Can't wait for the delivery 📦 #iPhone15 #Apple",
    "The new A17 Pro chip on iPhone 15 is faster than my laptop 😅 #iPhone15Pro #AppleEvent",
    "Loving the new iPhone 15 colors! The Natural Titanium is so classy 🤩 #iPhoneLaunch",
    "iPhone 15 has the best battery life of any iPhone so far. Apple is listening! 🔋 #iPhone15",
    "The iPhone 15 Action Button is so useful, I customized mine for the flashlight ⚡ #iPhone15Pro",
    "Apple finally added USB-C AND a better chip. iPhone 15 Pro is perfection 🍎❤️ #AppleEvent",
    "Just upgraded to iPhone 15 from iPhone 12 - the difference is night and day 🌟 #iPhone15",
    "The iPhone 15 Pro camera system with 5x optical zoom is incredible for travel 📸🌍 #Apple",
]

NEGATIVE_TWEETS = [
    "iPhone 15 starts at $799 again?? Come on Apple, inflation hit everyone 😤 #iPhone15 #TooExpensive",
    "Still no always-on display for base iPhone 15. Disappointing. #AppleEvent #iPhone15",
    "The iPhone 15 battery is still not great. Same 3877mAh. Apple needs to do better 🔋 #iPhone15",
    "Dropped $1199 on iPhone 15 Pro Max and the charging speed is still only 27W?? #AppleEvent",
    "iPhone 15 doesn't have enough RAM for the price. Android gives way more for less. #iPhone15",
    "Apple just recycled the same design for the 3rd year. Where's the innovation? 😒 #iPhoneLaunch",
    "The iPhone 15 base model still gets 60Hz screen? In 2023? Seriously? #AppleEvent #iPhone15",
    "Pre-order delays are ridiculous. 4-6 weeks wait for iPhone 15 Pro Max is unacceptable 😡 #Apple",
    "iPhone 15 doesn't support satellite texting in my country. So much for features 😤 #iPhone15",
    "The USB-C on iPhone 15 is only USB 2.0 speeds?! That's pathetic Apple. #iPhone15 #AppleFail",
    "Traded in my iPhone 14 Pro for just $450? Apple trade-in values are a scam #iPhone15",
    "iPhone 15 screen is so fragile. Mine cracked on day one 😭 #iPhone15Problems",
    "Apple keeps removing the charger but now charges $29 for a braided cable? #iPhoneLaunch",
    "The iPhone 15 Pro overheats during gaming. Not acceptable at this price point 🌡️ #Apple",
    "Disappointed with the iPhone 15. Expected more. Going back to Samsung. #iPhone15 #Overrated",
]

NEUTRAL_TWEETS = [
    "Ordered my iPhone 15 yesterday. Should arrive by Friday. #iPhone15 #Apple",
    "Watching the Apple Event live right now. Let's see what they announce #AppleEvent",
    "iPhone 15 vs Galaxy S23 comparison coming soon on my channel #iPhone15 #Samsung",
    "The iPhone 15 pricing is the same as last year's launch. #AppleEvent",
    "Just visited the Apple Store to check out the iPhone 15 display models #iPhoneLaunch",
    "iPhone 15 comes in 5 colors this year. I like the black option. #Apple #iPhone15",
    "Waiting for all the iPhone 15 reviews before deciding to buy #iPhone15Pro",
    "Apple announced the iPhone 15 series today at the Wonderlust event #AppleEvent",
    "My current iPhone 12 still works fine. No rush to upgrade to iPhone 15 #Apple",
    "iPhone 15 review units are going out to creators. Expect reviews Thursday #iPhone15",
    "The iPhone 15 lineup: iPhone 15, 15 Plus, 15 Pro, 15 Pro Max #AppleEvent",
    "Apple's iPhone 15 is now available to order. Ships September 22 #iPhoneLaunch",
    "iPhone 15 Pro has a 48MP main + 12MP ultra-wide + 12MP telephoto #iPhone15Pro",
    "Comparing old vs new: iPhone 14 Pro vs iPhone 15 Pro specs side by side #iPhone15",
    "The Apple Event was 90 minutes long. Covered iPhone 15 and Apple Watch Series 9 #AppleEvent",
]

LOCATIONS = {
    "United States": 0.30,
    "India": 0.22,
    "United Kingdom": 0.08,
    "Germany": 0.05,
    "Australia": 0.04,
    "Canada": 0.04,
    "France": 0.03,
    "Japan": 0.04,
    "UAE": 0.03,
    "Brazil": 0.03,
    "South Korea": 0.03,
    "Mexico": 0.02,
    "Singapore": 0.02,
    "South Africa": 0.02,
    "Pakistan": 0.02,
    "Other": 0.03,
}

INFLUENCERS = [
    ("MKBHD", 18_500_000),
    ("MrMobile", 3_200_000),
    ("iJustine", 6_700_000),
    ("UnboxTherapy", 22_100_000),
    ("TechLinked", 1_500_000),
]

ALL_HASHTAGS = [
    "#iPhone15", "#AppleEvent", "#iPhone15Pro", "#iPhoneLaunch",
    "#Apple", "#iPhone15ProMax", "#TechNews", "#Smartphone",
    "#iOS17", "#AppleWatch", "#TechReview", "#iPhone"
]


def get_sentiment_label(text):
    score = analyzer.polarity_scores(text)["compound"]
    if score >= 0.05:
        return "Positive", score
    elif score <= -0.05:
        return "Negative", score
    else:
        return "Neutral", score


def generate(n=500, save_path=None):
    """Generate n synthetic tweets and return as DataFrame."""
    random.seed(42)
    np.random.seed(42)

    # Launch window: Sept 12-22 2023
    launch_start = datetime(2023, 9, 12, 6, 0, 0)
    launch_end = datetime(2023, 9, 22, 23, 59, 59)

    # Build a labelled pool: each entry carries its source sentiment
    labelled_pool = (
        [(t, "Positive") for t in POSITIVE_TWEETS] * 12 +
        [(t, "Negative") for t in NEGATIVE_TWEETS] * 8 +
        [(t, "Neutral")  for t in NEUTRAL_TWEETS]  * 5
    )

    rows = []
    locations = list(LOCATIONS.keys())
    loc_weights = list(LOCATIONS.values())

    for i in range(n):
        is_influencer = random.random() < 0.06  # 6% are influencers
        if is_influencer:
            user, followers = random.choice(INFLUENCERS)
        else:
            user = fake.user_name()
            followers = int(np.random.lognormal(mean=7, sigma=1.5))
            followers = max(10, min(followers, 5_000_000))

        base_tweet, sentiment_label = random.choice(labelled_pool)
        suffixes = ["", " 👀", " thoughts?", " 🤔", " fr fr", " omg", ""]
        tweet = base_tweet + random.choice(suffixes)

        # VADER score kept for analytics — label comes from source pool
        compound = analyzer.polarity_scores(tweet)["compound"]

        # Engagement correlated with followers + sentiment magnitude
        engagement_base = int(followers * abs(compound) * random.uniform(0.001, 0.05))
        likes = max(0, engagement_base + random.randint(0, 200))
        retweets = max(0, int(likes * random.uniform(0.1, 0.4)))
        comments = max(0, int(likes * random.uniform(0.05, 0.2)))

        # Timestamp — spike at announcement (Sept 12) and on-sale (Sept 22)
        if random.random() < 0.4:
            spike_day = random.choice([
                datetime(2023, 9, 12), datetime(2023, 9, 19), datetime(2023, 9, 22)
            ])
            dt = spike_day + timedelta(hours=random.uniform(0, 18))
        else:
            total_seconds = int((launch_end - launch_start).total_seconds())
            dt = launch_start + timedelta(seconds=random.randint(0, total_seconds))

        # Hashtags from tweet
        tags_in_tweet = [t for t in ALL_HASHTAGS if t.lower() in tweet.lower()]
        if not tags_in_tweet:
            tags_in_tweet = [random.choice(ALL_HASHTAGS)]

        location = random.choices(locations, weights=loc_weights, k=1)[0]

        rows.append({
            "id": i + 1,
            "timestamp": dt.strftime("%Y-%m-%d %H:%M:%S"),
            "username": user,
            "followers": followers,
            "tweet": tweet,
            "likes": likes,
            "retweets": retweets,
            "comments": comments,
            "engagement": likes + retweets + comments,
            "hashtags": ", ".join(tags_in_tweet),
            "location": location,
            "sentiment": sentiment_label,
            "compound_score": round(compound, 4),
            "is_influencer": is_influencer,
        })

    df = pd.DataFrame(rows)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp").reset_index(drop=True)

    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        df.to_csv(save_path, index=False)
        print(f"✅ Dataset saved: {save_path} ({len(df)} tweets)")

    return df


if __name__ == "__main__":
    df = generate(500, save_path="data/tweets.csv")
    print(df.head())
    print("\nSentiment distribution:")
    print(df["sentiment"].value_counts())
