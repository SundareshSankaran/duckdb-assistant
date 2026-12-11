# duckdb-assistant: Generate & Execute DuckDB SQL

This repository provides a Python class and associated methods to generate and execute DuckDB SQL. 

[DuckDB](https://duckdb.org) is an open-source, low-footprint, in-process query processing engine which can access several data stores and structures like Parquet, CSV, JSON as well as data in conventional Relational Database Management Systems (RDBMS). This package uses the [`duckdb`](https://pypi.org/project/duckdb/) Python package along with methods to call a Large Language Model (LLM) from Google Gemini to generate code in a convenient and conversational manner. 

A wiki of this repo has been generated using DeepWiki and is available here: [![Ask DeepWiki](https://deepwiki.com/badge.svg)](https://deepwiki.com/SundareshSankaran/duckdb-assistant)

Refer this [document](https://github.com/SundareshSankaran/duckdb-assistant/blob/main/docs/VISION.md) for more details on how this project will evolve.


## Installation

### Local installation
1. Clone this repository
2. To install locally in editable mode, refer [here](https://github.com/SundareshSankaran/duckdb-assistant/blob/main/build/local_install_quick_start.md)

### From PyPi
Run the following command for a pip installation of the package from PyPi.

```shell

pip install --upgrade duckdb-assistant

```

## Usage - quick example

To initialise the DuckDBAssistant class:

```python
from duckdb_assistant import DuckDBAssistant

dda = DuckDBAssistant()
```

Then, to generate a query in natural language,

```python
duckdb_query = dda.generate("Create an empty customer table.")
print(duckdb_query)
```
**Result:**

```bash
>>> duckdb_query = dda.generate("Create an empty customer table.")
>>> print(duckdb_query)
CREATE TABLE IF NOT EXISTS customer (
    customer_id INTEGER PRIMARY KEY,
    first_name VARCHAR,
    last_name VARCHAR,
    email VARCHAR,
    phone VARCHAR,
    address VARCHAR,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

Then, you execute the generated query either through a DuckDB connection or through the inbuilt duckdb Python connection object as follows:

```python
dda.dd.execute(duckdb_query)

```

which is another way of running

```python
import duckdb as dd
dd.execute(duckdb_query)
```

Or, you can choose to call the execute and sql methods available with the class that directly call duckdb's execute and sql methods after generation.

```python

dda.execute("Create an empty customer table.")

dda.sql("Print Hello World through SQL")

```

**Result:**

```bash
>>> dda.execute("Create an empty customer table.")
<_duckdb.DuckDBPyConnection object at 0x10c194af0>
>>> 
>>> dda.sql("Print Hello World through SQL")
┌───────────────┐
│ 'Hello World' │
│    varchar    │
├───────────────┤
│ Hello World   │
└───────────────┘

>>> 
```

## Documentation
Refer this [page](https://github.com/SundareshSankaran/duckdb-assistant/tree/main/docs/DOCUMENTATION.md) for a list of all available methods and attributes.

## Generative AI usage
Core functions (described in [Documentation](https://github.com/SundareshSankaran/duckdb-assistant/tree/main/docs/DOCUMENTATION.md)) can use Google Gemini and OpenAI models. The default candidate list includes Gemini (`gemini-3.8-flash`) and OpenAI (`gpt-6-luna`) only when the corresponding API key is configured. If both keys are present, Gemini is tried first. Set `FALLBACK_MODELS` to explicitly choose and order candidates; models without their provider's API key are excluded.

**IMPORTANT**: All outputs returned from Generative AI tools such as LLMs should be carefully reviewed prior to actual use.  Quality of Generative AI outputs are determined by the Large Language Model in use and may be incorrect. Always review the same.

Add the API keys for the providers you want to use to a `.env` file. Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/welcome), and an OpenAI API key from your OpenAI account.

```
GEMINI_API_KEY = <your_key>
OPENAI_API_KEY = <your_key>
```

An example env file ([sample.env](https://github.com/SundareshSankaran/duckdb-assistant/blob/main/sample.env)) is provided for this purpose. Rename this to `.env` and use. `FALLBACK_MODELS` accepts a comma-separated model list, such as `gemini-3.7-flash,gpt-6-luna`.

## Retrieval Augmented Generation (RAG)
This package uses Retrieval Augmented Generation (RAG) based on DuckDB documentation to provide context that can assist the LLM in generating SQL.  This is controlled through a `use_rag` parameter in the `generate` method which can be turned off if desired. RAG tends to be useful when dealing with complex SQL generation.

To facilitate RAG, a `search` method and a `sync_docs` method are also provided in the package.  The `search` method helps you search against local, i.e. documentation-based knowledge without having to use an LLM.  The `sync_docs` method can be run at periodic intervals to ensure current documentation from the DuckDB project reflects in a local vector database.  The `DOC_REPO_URL` and `DOC_FOLDER_PATH` parameters in your `.env` can also be modified to point to other (for e.g. customised) documents you wish to use in RAG. `DOC_REPO_URL` points to the GitHub (or other web) URL you want to use and `DOC_FOLDER_PATH` refers to the folder path within the repo identified by `DOC_REPO_URL`.

## Convenience: tasks.json
This repository contains a `tasks.json` meant for use in Visual Studio Code which helps clean up temporary files and stands up a virtual environment for quick development and exploration.  Remove this file if you do not want to have Visual Studio Code run the tasks in `tasks.json`.

## Change Log
* Version: 0.8.0 (10DEC2026)
  - LLM Router expanded to include OpenAI
* Version: 0.7.1 (09OCT2026)
  - Maintain supported LLMs
* Version: 0.7.0 (15SEP2026)
  - Model management and configuration methods


Refer  [`CHANGELOG.md`](https://github.com/SundareshSankaran/duckdb-assistant/blob/main/docs/CHANGELOG.md) for other changes.

## Contact
* [Sundaresh Sankaran](mailto:sundaresh.sankaran@gmail.com)
