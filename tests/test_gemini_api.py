import importlib.util
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

llm_api_path = (
    Path(__file__).parents[1] / "src" / "duckdb_assistant" / "llm_api.py"
)
spec = importlib.util.spec_from_file_location("llm_api", llm_api_path)
llm_api = importlib.util.module_from_spec(spec)
spec.loader.exec_module(llm_api)


class GenerateDuckDBQueryTests(unittest.TestCase):
    def test_retries_from_first_model_after_all_models_fail(self):
        response = types.SimpleNamespace(text="```sql\nSELECT 1;\n```")
        generate_content = Mock(
            side_effect=[RuntimeError("unavailable"), RuntimeError("unavailable"), response]
        )
        client = types.SimpleNamespace(
            models=types.SimpleNamespace(generate_content=generate_content)
        )
        genai = types.ModuleType("google.genai")
        genai.Client = Mock(return_value=client)
        genai.errors = types.ModuleType("google.genai.errors")
        google = types.ModuleType("google")
        google.genai = genai
        dotenv = types.ModuleType("dotenv")
        dotenv.load_dotenv = Mock()

        with (
            patch.dict(
                sys.modules,
                {
                    "google": google,
                    "google.genai": genai,
                    "google.genai.errors": genai.errors,
                    "dotenv": dotenv,
                },
            ),
            patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"}),
            patch("time.sleep"),
            patch("random.uniform", return_value=1),
        ):
            result = llm_api.generate_duckdb_query(
                system_prompt="system",
                user_prompt="user",
                explain_results=False,
                model_list=["gemini-a", "gemini-b"],
            )

        attempted_models = [
            call.kwargs["model"] for call in generate_content.call_args_list
        ]
        self.assertEqual(attempted_models, ["gemini-a", "gemini-b", "gemini-a"])
        self.assertEqual(result["query"], "SELECT 1;")

    def test_rejects_empty_model_list(self):
        with self.assertRaisesRegex(ValueError, "at least one model"):
            llm_api.generate_duckdb_query("", "", False, [])

    def test_routes_openai_model_when_openai_key_is_available(self):
        response = types.SimpleNamespace(
            choices=[
                types.SimpleNamespace(
                    message=types.SimpleNamespace(content="```sql\nSELECT 2;\n```")
                )
            ]
        )
        create = Mock(return_value=response)
        client = types.SimpleNamespace(
            chat=types.SimpleNamespace(
                completions=types.SimpleNamespace(create=create)
            )
        )
        openai = types.ModuleType("openai")
        openai.OpenAI = Mock(return_value=client)
        dotenv = types.ModuleType("dotenv")
        dotenv.load_dotenv = Mock()

        with (
            patch.dict(sys.modules, {"openai": openai, "dotenv": dotenv}),
            patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"}, clear=True),
        ):
            result = llm_api.generate_duckdb_query(
                "system", "user", False, ["gpt-6-luna"]
            )

        openai.OpenAI.assert_called_once_with(api_key="test-key")
        create.assert_called_once()
        self.assertEqual(result["query"], "SELECT 2;")

    def test_filters_models_without_provider_keys(self):
        self.assertEqual(
            llm_api.filter_available_models(
                ["gemini-model", "gpt-model"], None, "test-key"
            ),
            ["gpt-model"],
        )


if __name__ == "__main__":
    unittest.main()
