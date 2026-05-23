# RHA-Food-Distribution-Dashboard
AI-powered Food Distribution Dashboard for Robinhood Army using Power BI and Groq AI Chatbot
# RHA Food Distribution Dashboard

## Overview
An end-to-end data analytics project for Robinhood Army — 
India's largest volunteer-driven food distribution NGO.
Built using Power BI for visualization and Python + Groq AI 
for an intelligent chatbot assistant.

## Project Structure
- Power BI Dashboard (2 pages)
- AI Chatbot (Python + Groq API)

## Dashboards
### 1. Inventory & Operations Dashboard
- Quantity Donated by Donation Type
- Quantity Donated by Campaign Type
- Total Donated by Month Year
- Key Metrics: 2.55M Donated, 1.29M Distributed, 426K Families Helped

### 2. Food Distribution Dashboard
- Critical Items by Category
- Stock Status (Critical/Low/Sufficient)
- Critical Items by Month Year trend
- Sum of Quantity left by Item Name

## AI Chatbot Features
- Built with Python + Groq API (Mixtral model)
- Multilingual: Hindi, English, Hinglish, Malayalam + 10 languages
- Stock advisory (Critical/Low/Sufficient guidance)
- Campaign tips (Flood Relief, Hunger Drive, etc.)
- Seasonal advice (Summer, Winter, Rainy)
- RHA-specific knowledge (no monetary donations policy)

## Tools Used
- Power BI
- Python 3
- Groq API
- DAX
- Excel
- Mixtral-8x7b-32768 model

## How to Run Chatbot
1. Install dependencies:
   pip install groq
2. Add your Groq API key in RHA_Chatbot.py
3. Run:
   py RHA_Chatbot.py
4. Browser automatically opens at localhost:8766

## Key Insights
- Essentials hit critical stock most frequently (37.92%)
- Grains follow at 19.36%
- Stock dynamically changes: donate → distribute → restock cycle
- 426K families helped across all campaigns

## Dataset
- City: Jaipur
- Period: January 2025 - May 2026
- Campaigns: Flood Relief, Hunger Drive, Relief Camp, 
  Community Support, NGO Support
- Categories: Grains, Essentials, Relief, Nutrition, Snacks, Pulses
