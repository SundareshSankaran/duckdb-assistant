# LLM Router - Outline

The following outlines the approach towards using a Large Language Model (LLM) router that cycles through available Gemini and OpenAI models to execute tasks requested in a prompt.

## Defining Candidate Models

The `model_list` attribute for every `DuckDBAssistant` contains candidate models. If `FALLBACK_MODELS` is set, its comma-separated entries specify the candidates and their order; otherwise available defaults are Gemini then OpenAI. A model is included only when the corresponding `GEMINI_API_KEY` or `OPENAI_API_KEY` is configured. The list can subsequently be added to, replaced, or pruned.


```mermaid
graph 

  subgraph Environment

     A[/ FALLBACK_MODELS or provider API keys /]
     
     subgraph DuckDBAssistant
        B([Initialise])
        C[self.model_list]
        D[["self.add_models(`model_list: list`)"]]
        E[["self.set_model_list(`model_list: list`)"]]
        F[["self.remove_models(`model_list: list`)"]]

     end

  end

      B --> C
      A -.-> C
      D --> C
      E --> C
      F --> C

```

## Prompt Execution

The user experience from the time of initialising an instance of a `DuckDBAssistant` and then using the instance to generate SQL is depicted below.

```mermaid

sequenceDiagram
    actor User
    participant Init as DuckDBAssistant
    participant model_list as model_list
    participant FB as EnvVar_FALLBACK_MODELS
    participant Keys as Provider API keys

    participant Generate as generate()
    participant IntGenerate as Internal generate method

    User ->> Init: initialises with environment settings
    Init --> model_list: attribute

    alt FALLBACK_MODELS is set
        FB -->> model_list: explicit candidates, filtered by API keys
    else FALLBACK_MODELS is unset
        Keys -->> model_list: available Gemini then OpenAI defaults
    end

    User ->> Init: prompt
    Init ->> Generate: prompt
    model_list ->> Generate: model list
    Generate ->> IntGenerate: prompt, model list

    Note over IntGenerate: cycles through model list
    Note over IntGenerate: calls model in model list until response
    IntGenerate ->> Generate: response
    Generate ->> User: response

```

## Internal Generate Method - Execution

The process followed in the internal generate method (`generate_duckdb_query()`) is depicted below. The `model_list` is a container of candidate models. If a candidate model fails (either due to availability issues emanating from a spike in demand or other reasons), a random 1–3 second delay is enforced before trying the next model. When the end of the list is reached, attempts continue from the beginning until a model succeeds. The list must contain at least one model.

```mermaid

flowchart TD
    Start([Start]) --> A
    A[Receive system prompt + user prompt] --> B[LLM Router]
    B --> C[Select next model from model_list]
    C --> D[Call the provider API for the selected model]

    D --> E{Request succeeds?}
    E -- Yes --> F[Capture response]
    E -- No --> G[Log error]
    G --> H[Wait random 1–3 seconds]
    H --> C

    F --> K[Extract SQL from fenced code block]
    K --> L[Return query + response text]

```