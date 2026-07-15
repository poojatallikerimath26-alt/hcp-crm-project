\# HCP CRM - AI-First Pharmaceutical CRM System



An AI-powered CRM system for pharmaceutical sales representatives to log, track, and manage Healthcare Provider (HCP) interactions using natural language chat.



\## Features



\- \*\*AI Chat Assistant\*\*: Log interactions, retrieve HCP history, schedule follow-ups, and check compliance risks — all through natural conversation, powered by LangGraph and Groq's LLM (llama-3.1-8b-instant).

\- \*\*Automatic AI Summarization \& Sentiment Analysis\*\*: Every logged interaction is automatically summarized and classified as Positive, Neutral, or Negative.

\- \*\*Compliance Checking\*\*: Interaction notes are automatically screened for regulatory risks (off-label claims, unapproved guarantees).

\- \*\*Interaction History Dashboard\*\*: A clean, searchable table view of all logged HCP interactions with sentiment indicators and follow-up tracking.

\- \*\*Follow-up Scheduling\*\*: Set and track follow-up dates for each interaction.



\## Tech Stack



\*\*Frontend:\*\* React, Redux Toolkit, Axios

\*\*Backend:\*\* FastAPI, SQLAlchemy, SQLite

\*\*AI/Agent:\*\* LangGraph, LangChain, Groq API (llama-3.1-8b-instant)



\## Architecture



The AI agent uses LangGraph's StateGraph to orchestrate a conversational agent with 5 tools:

1\. `log\_interaction` — Logs a new HCP interaction with AI-generated summary and sentiment

2\. `get\_hcp\_history` — Retrieves full interaction history for a specific HCP

3\. `edit\_interaction` — Updates fields on an existing interaction

4\. `schedule\_followup` — Sets a follow-up date for an interaction

5\. `check\_compliance` — Screens interaction notes for regulatory compliance risks



The agent decides which tool(s) to call based on natural language input, then formats the tool output into a human-readable response.



\## Setup Instructions



\### Backend



1\. Navigate to the backend folder:

