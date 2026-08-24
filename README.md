# 🤖 Aster & Row AI Customer-Support Agent

A reliable AI customer-support agent for **Aster & Row**, an ecommerce company that sells bags, drinkware, and travel accessories. The agent answers policy and product questions using **Retrieval-Augmented Generation (RAG)** and looks up order information using a dedicated **tool**.

---

## 📋 Table of Contents

* [Project Overview](#-project-overview)
* [Architecture](#️-architecture)
* [Technology Choices](#️-technology-choices)
* [Setup Instructions](#-setup-instructions)
* [Environment Variables](#-environment-variables)
* [Running the Application](#-running-the-application)
* [Evaluation Suite](#-evaluation-suite)
* [Results](#-results)
* [Bug Diary](#-bug-diary)
* [Known Limitations](#️-known-limitations)
* [Improvements Before Production](#-improvements-before-production)
* [AI Coding Tools Used](#-ai-coding-tools-used)
* [Demo Video](#-demo-video)
* [License](#-license)
* [Acknowledgements](#-acknowledgements)

---

## 📌 Project Overview

Aster & Row has previously tried several AI support prototypes with recurring problems:

1. **Conflicting policy answers** – agents gave inconsistent return windows.
2. **Invented order information** – agents guessed order status without looking it up.
3. **Lost conversation context** – follow-up questions were treated as unrelated.
4. **Unsafe retrieved content** – internal instructions affected agent behaviour.

This agent solves all four problems by:

* Using **metadata-aware RAG** to prefer authoritative, active documents.
* Implementing a **deterministic order lookup tool** with sanitised output.
* Maintaining **session memory** for multi-turn conversations.
* **Ignoring instructions** found inside retrieved documents.

---

## 🏗️ Architecture

```text
User Message
    │
    ▼
Streamlit UI (app.py)
    │
    ▼
Agent (src/agent.py)
    │
    ├── Session Memory
    │   ├── Last order ID
    │   └── Conversation history
    │
    ├── Router
    │   ├── If order-related → Call order lookup tool
    │   └── Otherwise → Retrieve relevant documents
    │
    ├── LLM Call (Mistral)
    │   ├── System prompt
    │   ├── Conversation history
    │   ├── Retrieved passages with metadata
    │   ├── Optional order lookup result
    │   └── Tool definitions
    │
    ▼
Structured Response + Sources + Handoff Flag
```

### RAG Pipeline

**Parser**

* Uses `python-frontmatter` to extract YAML metadata and document content.
* Splits documents by Markdown headings such as `##` and `###`.

**Indexer**

* Generates embeddings using `all-MiniLM-L6-v2`.
* Stores vectors in a local FAISS index.

**Retriever**

* Retrieves top-k relevant passages.
* Applies metadata-aware ranking.

The ranking:

* **Boosts:** `status: active`, `audience: customer`, `policy_authority: official`
* **Penalises:** `status: superseded`, `audience: internal`, `policy_authority: none`

**Source Citation**

* Every chunk stores its filename and heading for accurate source citations.

### Order Lookup Tool

A deterministic function using `data/orders.json`.

The tool:

* Normalises IDs by converting them to uppercase and stripping whitespace.
* Validates the format `ORD-\d{4}`.
* Sanitises output and never exposes:

  * `customer.name`
  * `customer.email`
  * `customer.shipping_address`
  * Internal fields
* Handles stale delivery fields by omitting carrier and ETA information when an order is cancelled or returned.

### Multi-Turn Context

The agent:

* Stores the last **5 conversation messages**.
* Stores the **last referenced order ID**.
* Detects follow-up keywords such as `"arrive"`, `"delivery"`, `"shipped"`, and `"status"` to infer the relevant order ID.

---

## 🛠️ Technology Choices

| Component    | Choice                                                                |
| ------------ | --------------------------------------------------------------------- |
| Language     | Python 3.11+                                                          |
| LLM          | Mistral AI (`mistral-small-latest`) – free tier with function calling |
| Embeddings   | Sentence-Transformers (`all-MiniLM-L6-v2`)                            |
| Vector Store | FAISS – local, in-memory                                              |
| UI           | Streamlit                                                             |
| Testing      | pytest                                                                |
| Parsing      | python-frontmatter                                                    |
| Environment  | python-dotenv                                                         |

---

## 📦 Setup Instructions

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd <your-repo-name>
```

### 2. Create and Activate a Virtual Environment

**Windows:**

```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

```bash
cp .env.example .env
```

Edit `.env` and add your Mistral API key:

```env
MISTRAL_API_KEY=your-mistral-api-key-here
DEBUG=True
```

### 5. Run the Application

```bash
streamlit run app.py
```

Open:

`http://localhost:8501`

### 6. Run the Evaluation Suite

```bash
pytest tests/test_evaluation.py -v
```

---

## 🔐 Environment Variables

Create a `.env` file with the following variables:

| Variable          | Description                            |
| ----------------- | -------------------------------------- |
| `MISTRAL_API_KEY` | Your Mistral AI API key                |
| `DEBUG`           | Set to `True` to enable debugging logs |

Example `.env.example`:

```env
MISTRAL_API_KEY=your-mistral-api-key-here
DEBUG=True
```

---

## 🚀 Running the Application

### Start the Streamlit UI

```bash
streamlit run app.py
```

### Run a Single Test Case for Debugging

```bash
pytest tests/test_evaluation.py -v -k "standard-return-window"
```

---

## 🧪 Evaluation Suite

The evaluation suite covers:

* **15 visible cases** from `evaluation/visible-cases.json`
* **5 custom cases** from `evaluation/custom-cases.json`

The custom cases include:

* Lowercase order ID
* Unknown order ID
* Follow-up question
* Cancelled order
* Context switch

### Categories Tested

* Retrieval
* Groundedness
* Tool use
* Privacy
* Multi-turn behaviour
* Conflict handling
* Safe abstention

### Run All Tests

```bash
pytest tests/test_evaluation.py -v
```

---

## 📊 Results

### Application and Evaluation Results

![Application Results](img/image1.png)

### Test Results

![Evaluation Test Results](img/image2.jpeg)

---

## 🐛 Bug Diary

### Bug 1: PyYAML Compilation Failed

**Reproduction:** Running:

```bash
pip install -r requirements.txt
```

on Windows.

**Root Cause:** Missing Microsoft C++ Build Tools and use of the wrong `frontmatter` package.

**Fix:**

* Installed `python-frontmatter` instead of `frontmatter`.
* Pinned `pyyaml>=6.0.1`.

**Regression Test:** Verified the correct packages using `pip list` and confirmed that all tests pass.

---

### Bug 2: Mistral Tool Format Error

**Reproduction:** Sending a message that triggered the order lookup tool.

**Root Cause:** The tool schema used lowercase type values such as `string` and `object`.

**Fix:**

* Changed schema values to uppercase types such as `STRING` and `OBJECT`.
* Added the correct `"type": "function"` wrapper.

**Regression Test:** The `valid-order-lookup` test passes.

---

### Bug 3: Handoff Misclassification

**Reproduction:** The `unsupported-country` test failed because the handoff flag was `True` when the expected value was `False`.

**Root Cause:** Handoff detection was triggered whenever the response contained phrases such as `"contact support"`, including informational answers.

**Fix:** Refined handoff detection to trigger only:

* For explicit phrases such as `"recommend human assistance"`.
* When the user requests private or restricted information.

**Regression Test:** The `unsupported-country` test passes.

---

### Bug 4: Mistral 503 Service Unavailable

**Reproduction:** Running the complete test suite occasionally resulted in `503 Service Unavailable` errors.

**Root Cause:** Mistral's free tier occasionally returned transient server errors.

**Fix:** Added a retry decorator with exponential backoff:

* Retry 1: 1 second
* Retry 2: 2 seconds
* Retry 3: 4 seconds

**Regression Test:** The `valid-order-lookup` and other tool-calling tests now pass more consistently.

---

## ⚠️ Known Limitations

* Mistral's free tier has rate limits of approximately **1 request per second**, so the test suite includes `time.sleep(1)` to remain within limits.
* The application supports **order lookup only** and cannot perform actions such as refunds, cancellations, or address changes.
* The FAISS index is rebuilt on the first run, which takes approximately **30–60 seconds**.
* The local vector store is not suitable for large-scale production workloads.

---

## 🚀 Improvements Before Production

Before deploying to production, the following improvements would be recommended:

1. Use a cloud vector database such as Pinecone, Qdrant, or Weaviate for scalability.
2. Add authentication and proper user session management.
3. Implement secure action endpoints for cancellations, refunds, and address changes.
4. Add caching for frequently asked questions.
5. Use a more robust conflict-resolution mechanism, such as a separate model or rule engine.
6. Move to a production-grade LLM with higher rate limits and improved reliability.
7. Add monitoring, logging, and observability for production debugging.
8. Add automated CI/CD testing before deployment.

---

## 🤖 AI Coding Tools Used

**Mistral AI** was used for:

* Code generation
* Debugging
* Test improvements

### Incorrect AI Suggestion Encountered

The AI initially suggested using the `frontmatter` package. However, the correct package was `python-frontmatter`.

This caused the following error:

```text
AttributeError: module 'frontmatter' has no attribute 'load'
```

The issue was resolved by installing the correct `python-frontmatter` package.

---

## 🎬 Demo Video

## 🎬 Demo Video

[▶ Click here to watch the demo video](img/demo1.webm)

### The Demo Shows

- Policy question with source citations
- Order lookup using the dedicated tool
- Multi-turn conversation: international shipping → Canada
- Abstention and human handoff for vegan materials
- Evaluation suite running with `pytest`

---

## 📄 License

This project was built as part of an **AI Engineering Internship take-home assignment**. All rights reserved.

---

## 🙏 Acknowledgements

* **Mistral AI** – LLM API
* **Sentence-Transformers** – Embeddings
* **FAISS** – Vector search
* **Streamlit** – UI framework
* **pytest** – Testing framework
