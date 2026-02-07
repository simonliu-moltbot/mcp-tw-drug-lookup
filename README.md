# Taiwan FDA Drug Lookup MCP Server (台灣藥品許可證查詢)

一個基於 Model Context Protocol (MCP) 的伺服器，提供台灣衛福部食品藥物管理署 (TFDA) 的西藥許可證查詢功能。
An MCP server for looking up Taiwan FDA approved drugs.

## 🌟 Features (功能)
- **Drug Search (藥品搜尋)**: Search by Chinese/English name, License ID, Applicant, or Indication. (依藥名、字號、申請商或適應症搜尋)
- **Drug Details (藥品詳情)**: Get full details including ingredients, usage, and package info. (查詢藥品成分、用法用量、包裝等詳細資訊)
- **Offline Capable (離線可用)**: Downloads and caches the FDA Open Data locally (SQLite) for fast queries. (下載並快取資料庫，查詢快速)

## 🛠 Prerequisites (需求)
- Python 3.10+
- `uv` or `pip`

## 📦 Installation (安裝)

1. Clone the repository:
   ```bash
   git clone https://github.com/simonliu-moltbot/mcp-tw-drug-lookup.git
   cd mcp-tw-drug-lookup
   ```

2. Create virtual environment and install dependencies:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

## ⚙️ Configuration (設定)

### Claude Desktop
Add to your `claude_desktop_config.json`:
```json
{
  "mcpServers": {
    "mcp-tw-drug-lookup": {
      "command": "/absolute/path/to/mcp-tw-drug-lookup/.venv/bin/python",
      "args": ["/absolute/path/to/mcp-tw-drug-lookup/src/server.py"]
    }
  }
}
```

### Dive (Moltbot)
- **Type**: `stdio`
- **Command**: `/absolute/path/to/mcp-tw-drug-lookup/.venv/bin/python`
- **Args**: `/absolute/path/to/mcp-tw-drug-lookup/src/server.py`

## 📝 Usage (使用範例)

- "Search for 'Panadol' in Taiwan drugs."
- "What is '衛部藥製字第058498號'?"
- "Find drugs for 'fever' (發燒)."
- "Look up '普拿疼' details."

## ⚠️ Data Source (資料來源)
- [Taiwan FDA Open Data (西藥許可證)](https://data.gov.tw/dataset/3494)
- **Note**: The first run will download ~100MB of data. Please be patient (approx. 1-2 mins).

## 📄 License
MIT
