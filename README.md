# SMA - Social Media Analytics Dashboard

A comprehensive multi-layer social media analytics dashboard built with Streamlit, analyzing social media data during Apple's iPhone 15 launch window.

## Overview

This dashboard provides a 7-layer analytics framework for social media data analysis:

- **Layer 1 - Text**: Sentiment analysis using VADER NLP
- **Layer 2 - Network**: Influencer mapping and network analysis
- **Layer 3 - Action**: Engagement metrics (likes, retweets, comments)
- **Layer 4 - Location**: Geographic distribution visualization
- **Layer 5 - Search**: Trending topics and hashtag analysis
- **Layer 6 - Mobile**: User profile segmentation
- **Layer 7 - Hyper-local**: Temporal and engagement pattern analysis

## Features

- Interactive dark-themed UI with real-time analytics
- Sentiment analysis (Positive, Negative, Neutral)
- Network graph visualization with centrality metrics
- Geographic heatmaps and scatter plots
- Word cloud generation
- Engagement rate calculations
- User tier classification (Nano, Micro, Mid, Macro, Mega)
- Activity heatmaps by day and hour

## Tech Stack

- **Framework**: Streamlit
- **Data Processing**: Pandas, NumPy
- **Visualization**: Plotly, Matplotlib, WordCloud
- **Network Analysis**: NetworkX, PyVis
- **NLP**: VADER Sentiment
- **Data Generation**: Faker

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
streamlit run app.py
```

## Project Structure

```
Sma/
├── app.py              # Main dashboard application
├── requirements.txt    # Python dependencies
├── data/
│   └── generate_data.py    # Sample data generator
├── pages/
│   ├── 01_Text_Layer.py
│   ├── 02_Network_Layer.py
│   ├── 03_Action_Layer.py
│   ├── 04_Location_Layer.py
│   └── 05_Search_Layer.py
├── utils/
│   ├── bi_export.py       # BI export utilities
│   ├── data_loader.py     # Data loading functions
│   ├── network.py         # Network analysis utilities
│   └── sentiment.py        # Sentiment analysis utilities
└── lib/
    ├── bindings/          # Custom bindings
    └── tom-select/        # UI components
```

## Case Study

The dashboard is configured for the **iPhone 15 Launch** case study:
- **Data Period**: September 12-22, 2023
- **Sample Size**: 500 social media posts
- **Coverage**: Global geographic distribution

## License

MIT License
