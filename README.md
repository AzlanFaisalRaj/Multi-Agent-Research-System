# 🚀 Research Studio

A multi agent AI research system. Enter a topic and four agents search the web, read a source, write a report and review it.

## ✨ Features

* Live view of each agent while it works
* Structured research report with references
* Critic score out of 10 with feedback
* Report download in Markdown
* Streamlit web app and command line mode

## 🧠 How It Works

1. 🔎 **Scout** searches the web using Tavily
2. 📖 **Reader** picks a relevant URL and scrapes it
3. ✍️ **Writer** turns the research into a report
4. ⚖️ **Critic** scores the report and recommends Approve, Revise or Reject

## 🛠️ Tech Stack

Python, LangChain, Groq (`openai/gpt-oss-20b`), Tavily, BeautifulSoup and Streamlit

## 📁 Project Structure

```text
.
├── app.py              # Streamlit interface
├── agents.py           # Agents, writer chain and critic chain
├── pipeline.py         # Command line pipeline
├── tools.py            # Web search and scraping tools
├── requirements.txt
└── .streamlit/
    └── config.toml     # Theme
```

## ⚙️ Setup

You need Python 3.10 or newer, a [Groq API key](https://console.groq.com) and a [Tavily API key](https://tavily.com).

```bash
git clone https://github.com/AzlanFaisalRaj/Multi-Agent-Research-System.git
cd Multi-Agent-Research-System.git
python -m venv .venv
```

Activate the environment:

```bash
# Windows
.venv\Scripts\activate

# macOS or Linux
source .venv/bin/activate
```

Install the packages:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the root folder:

```env
GROQ_API_KEY=your_groq_key
TAVILY_API_KEY=your_tavily_key
```

## ▶️ Usage

Web app:

```bash
streamlit run app.py
```

Command line:

```bash
python pipeline.py
```

## ⚠️ Limitations

* The scraper reads only the first 3000 characters of a page
* AI generated reports can contain mistakes, so verify important facts
* API rate limits may interrupt a run

## 👤 Author

**Muhammad Azlan**
[GitHub](https://github.com/AzlanFaisalRaj)
