import json
import os
import re
import urllib.request

import ollama

from backend.app.api.energy import (
    compare_energy_scenarios,
    get_energy_summary,
)


MODEL_NAME = "qwen3:4b"
OPENROUTER_MODEL = "openrouter/free"
OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL_OPTIONS = {
    "temperature": 0.1,
    "num_predict": 500,
}

FALLBACK_MESSAGE = (
    "I retrieved the energy data, but I could not generate "
    "a reliable explanation. Please try again."
)

SCENARIO_IDS = {"S001", "S002", "S003"}

COMPARISON_KEYWORDS = [
    "compare",
    "comparison",
    "all three",
    "three scenarios",
    "highest",
    "lowest",
    "best scenario",
    "compare scenarios",
    "which scenario",
    "scenario comparison",
]

PERFORMANCE_KEYWORDS = [
    "performance",
    "performing",
    "how effective",
    "energy efficiency",
    "renewable energy effectiveness",
]

ANSWER_FORMAT = {
    "type": "object",
    "properties": {
        "answer": {
            "type": "string"
        }
    },
    "required": ["answer"],
}


def call_ai_model(messages: list) -> str:
    """
    Use OpenRouter in cloud deployments.
    Use local Ollama when no OpenRouter API key is configured.
    """

    api_key = os.getenv("OPENROUTER_API_KEY")

    if api_key:
        payload = {
            "model": OPENROUTER_MODEL,
            "messages": messages,
            "temperature": MODEL_OPTIONS["temperature"],
            "max_tokens": MODEL_OPTIONS["num_predict"],
        }

        request = urllib.request.Request(
            OPENROUTER_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": (
                    "https://campus-energy-intelligence-kappa.vercel.app"
                ),
                "X-Title": "Campus Energy Intelligence",
            },
            method="POST",
        )

        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                result = json.loads(response.read().decode("utf-8"))

        except Exception as error:
            print(
                f"OpenRouter API error: {type(error).__name__}: {error}",
                flush=True,
            )
            raise

        content = result["choices"][0]["message"]["content"]

        if isinstance(content, list):
            content = "".join(
                item.get("text", "")
                for item in content
                if isinstance(item, dict)
            )

        return content or ""

    response = ollama.chat(
        model=MODEL_NAME,
        messages=messages,
        think=False,
        format=ANSWER_FORMAT,
        options=MODEL_OPTIONS,
    )

    return response.message.content or ""



def classify_question(user_message: str) -> dict:
    """
    Identify the question type and retrieve the
    corresponding data using existing Python functions.
    """

    message = user_message.lower()

    # Identify scenario IDs mentioned in the question.
    mentioned_ids = list(dict.fromkeys(
        item.upper()
        for item in re.findall(
            r"\bS\d{3}\b",
            user_message,
            re.IGNORECASE,
        )
    ))

    # Reject scenario IDs that do not exist.
    unknown_ids = [
        scenario_id
        for scenario_id in mentioned_ids
        if scenario_id not in SCENARIO_IDS
    ]

    if unknown_ids:
        return {
            "question_type": "invalid_scenario",
            "data": {
                "invalid_ids": unknown_ids,
            },
        }

    # Retrieve data for questions involving two scenarios.
    if len(mentioned_ids) == 2:
        comparison_data = compare_energy_scenarios()
        scenarios = comparison_data.get("scenarios", [])

        selected_scenarios = [
            scenario
            for scenario in scenarios
            if scenario.get("scenario_id") in mentioned_ids
        ]

        is_difference_question = any(
            phrase in message
            for phrase in [
                "how much more",
                "how much less",
                "difference",
                "compared with",
                "compared to",
            ]
        )

        if is_difference_question:
            return {
                "question_type": "scenario_difference",
                "data": {
                    "scenarios": selected_scenarios,
                },
            }

        return {
            "question_type": "scenario_comparison",
            "data": {
                "scenarios": selected_scenarios,
            },
        }

    # Handle questions about all scenarios.
    is_comparison = any(
        keyword in message
        for keyword in COMPARISON_KEYWORDS
    )

    if is_comparison:
        return {
            "question_type": "comparison",
            "data": compare_energy_scenarios(),
        }

    # Handle questions about one specific scenario.
    if len(mentioned_ids) == 1:
        return {
            "question_type": "scenario_summary",
            "data": get_energy_summary(
                scenario_id=mentioned_ids[0]
            ),
        }

    # Handle general renewable energy performance questions.
    is_performance_question = any(
        keyword in message
        for keyword in PERFORMANCE_KEYWORDS
    )

    if is_performance_question:
        return {
            "question_type": "energy_performance",
            "data": get_energy_summary(),
        }

    return {
        "question_type": "general",
        "data": None,
    }


def clean_response(answer: str) -> str:
    """
    Remove reasoning tags and extract the final answer
    from nested JSON responses.
    """

    if not answer:
        return ""

    answer = answer.strip()

    if "</think>" in answer:
        answer = answer.rsplit("</think>", 1)[-1].strip()

    answer = re.sub(
        r"<think>.*?</think>",
        "",
        answer,
        flags=re.DOTALL,
    )

    answer = answer.replace("<think>", "").strip()

    for _ in range(3):
        try:
            parsed = json.loads(answer)

        except (json.JSONDecodeError, TypeError):
            break

        if isinstance(parsed, dict):
            answer = parsed.get("answer", "")
        elif isinstance(parsed, str):
            answer = parsed
        else:
            break

        if not isinstance(answer, str):
            return ""

        answer = answer.strip()

        if not answer:
            return ""

    answer = answer.replace(r"\|", "|")

    return answer.strip()


def create_comparison_fallback(data: dict) -> str:
    """
    Generate a reliable comparison table directly from Python data.
    """

    scenarios = data.get("scenarios", [])

    if not scenarios:
        return FALLBACK_MESSAGE

    lines = [
        "## Solar Scenario Comparison",
        "",
        "| Scenario | Annual Solar Generation (kWh) | Annual Grid Imports (kWh) | Solar Coverage (%) |",
        "|---|---:|---:|---:|",
    ]

    for scenario in scenarios:
        scenario_id = scenario.get("scenario_id", "Unknown")

        generation = float(
            scenario.get("annual_solar_generation_kwh", 0)
        )

        grid_import = float(
            scenario.get("annual_grid_import_kwh", 0)
        )

        coverage = float(
            scenario.get("solar_coverage_pct", 0)
        )

        lines.append(
            f"| {scenario_id} "
            f"| {generation:,.2f} "
            f"| {grid_import:,.2f} "
            f"| {coverage:.2f}% |"
        )

    best_scenario = max(
        scenarios,
        key=lambda item: float(
            item.get("solar_coverage_pct", 0)
        ),
    )

    lowest_import_scenario = min(
        scenarios,
        key=lambda item: float(
            item.get("annual_grid_import_kwh", 0)
        ),
    )

    lines.extend([
        "",
        (
            f"**Highest solar coverage:** "
            f"{best_scenario['scenario_id']} "
            f"({float(best_scenario['solar_coverage_pct']):.2f}%)."
        ),
        (
            f"**Lowest grid imports:** "
            f"{lowest_import_scenario['scenario_id']} "
            f"({float(lowest_import_scenario['annual_grid_import_kwh']):,.2f} kWh)."
        ),
        "",
        "These results represent a hypothetical campus simulation.",
    ])

    return "\n".join(lines)


def create_selected_comparison(data: dict) -> str:
    """
    Generate a comparison table for selected scenarios only.
    """

    scenarios = data.get("scenarios", [])

    if len(scenarios) != 2:
        return FALLBACK_MESSAGE

    lines = [
        "## Solar Scenario Comparison",
        "",
        "| Scenario | Annual Solar Generation (kWh) | Annual Grid Imports (kWh) | Solar Coverage (%) |",
        "|---|---:|---:|---:|",
    ]

    for scenario in scenarios:
        lines.append(
            f"| {scenario['scenario_id']} "
            f"| {float(scenario['annual_solar_generation_kwh']):,.2f} "
            f"| {float(scenario['annual_grid_import_kwh']):,.2f} "
            f"| {float(scenario['solar_coverage_pct']):.2f}% |"
        )

    lines.extend([
        "",
        "These results represent a hypothetical campus simulation.",
    ])

    return "\n".join(lines)


def create_scenario_difference(data: dict) -> str:
    """
    Calculate the difference in annual solar generation
    between two selected scenarios using Python.
    """

    scenarios = data.get("scenarios", [])

    if len(scenarios) != 2:
        return FALLBACK_MESSAGE

    first, second = scenarios

    first_id = first["scenario_id"]
    second_id = second["scenario_id"]

    first_generation = float(
        first["annual_solar_generation_kwh"]
    )

    second_generation = float(
        second["annual_solar_generation_kwh"]
    )

    difference = abs(second_generation - first_generation)

    higher_scenario = (
        second_id if second_generation > first_generation
        else first_id
    )

    return (
        "## Solar Generation Difference\n\n"
        f"{higher_scenario} generates "
        f"{difference:,.2f} kWh/year more solar energy "
        f"than the other scenario.\n\n"
        f"- {first_id}: {first_generation:,.2f} kWh/year\n"
        f"- {second_id}: {second_generation:,.2f} kWh/year\n\n"
        "These results represent a hypothetical campus simulation."
    )



def create_summary_fallback(data: dict) -> str:
    """
    Generate a deterministic response for an individual scenario.
    """

    scenario_id = data.get("scenario_id", "Unknown")

    demand = float(data.get("annual_demand_kwh", 0))
    generation = float(
        data.get("annual_solar_generation_kwh", 0)
    )
    grid_import = float(
        data.get("annual_grid_import_kwh", 0)
    )
    coverage = float(data.get("solar_coverage_pct", 0))

    return (
        f"{scenario_id} Annual Energy Summary:\n"
        f"Annual demand: {demand:,.0f} kWh.\n"
        f"Annual solar generation: {generation:,.0f} kWh.\n"
        f"Annual grid imports: {grid_import:,.0f} kWh.\n"
        f"Solar coverage: {coverage:.2f}%.\n"
        "These results represent a hypothetical campus simulation."
    )


def create_performance_fallback(data: dict) -> str:
    """
    Generate a deterministic renewable energy performance
    assessment using the retrieved Python data.
    """

    scenario_id = data.get("scenario_id", "Unknown")

    coverage = float(data.get("solar_coverage_pct", 0))
    generation = float(
        data.get("annual_solar_generation_kwh", 0)
    )
    grid_import = float(
        data.get("annual_grid_import_kwh", 0)
    )
    demand = float(data.get("annual_demand_kwh", 0))

    return (
        f"## Renewable Energy Performance Assessment\n\n"
        f"The {scenario_id} simulation reports solar coverage "
        f"of {coverage:.2f}%. This means that solar generation "
        f"used directly and energy discharged from battery storage "
        f"supply {coverage:.2f}% of the modeled annual electricity "
        f"demand.\n\n"
        f"Annual solar generation is {generation:,.0f} kWh, "
        f"while grid electricity imports are "
        f"{grid_import:,.0f} kWh. The results indicate that "
        f"the campus continues to rely substantially on grid "
        f"electricity.\n\n"
        f"Expanding solar capacity, evaluating battery storage, "
        f"and improving energy efficiency could provide "
        f"opportunities to increase renewable energy coverage.\n\n"
        f"These results come from a hypothetical campus simulation, "
        f"not actual university operations. A complete assessment "
        f"would also require cost, emissions, reliability, and "
        f"performance benchmark information."
    )


def generate_ai_answer(
    user_message: str,
    question_type: str,
    data: dict,
) -> str:
    """
    Ask the configured AI model to explain retrieved energy data.
    The model does not select tools or calculate metrics.
    """

    if question_type == "comparison":
        system_prompt = """
You are the AI energy management assistant for
Campus Energy Intelligence.

You receive energy simulation data calculated by Python.

Your task is to compare all scenarios in the supplied data.

Requirements:
- Include every scenario in the comparison.
- Present each scenario's annual solar generation,
  annual grid imports, and solar coverage.
- Identify the scenario with the highest solar coverage.
- Identify the scenario with the lowest grid imports.
- Explain the differences using only the supplied data.
- Never invent, estimate, or modify numerical values.
- Copy every numerical value exactly as provided in the JSON data.
- Never recalculate, round, or approximate numerical values.
- Use proper spacing between all words and after punctuation. Never concatenate adjacent words.
- Preserve all decimal places and units exactly as supplied.
- Never perform additional numerical calculations.
- Distinguish solar generation from grid imports.
- State that the dataset represents a hypothetical
  campus simulation.
- Use clear headings or bullet points.
- Keep the response concise and professional.
- Do not include internal reasoning.
- Return only a JSON object with an "answer" field.
- The answer field may contain Markdown formatting.
"""

    elif question_type == "energy_performance":
        system_prompt = """
You are the AI energy management assistant for
Campus Energy Intelligence.

You receive annual energy performance data calculated
by Python for a hypothetical university campus.

Your task is to assess the campus's renewable energy
performance based on the supplied simulation data.

Requirements:
- Answer whether the renewable energy performance
  appears strong, moderate, or limited.
- Support your assessment using the supplied
  solar coverage percentage.
- Explain what the solar coverage percentage means
  for the campus's electricity demand.
- Discuss the relationship between solar generation
  and grid electricity imports.
- Identify potential opportunities to improve
  renewable energy coverage.
- Do not invent targets, benchmarks, or numerical values.
- Do not claim that the results represent the actual
  University of Waterloo or any real campus.
- Explain that this is a hypothetical simulation.
- Acknowledge that a complete assessment would also
  require information such as costs, emissions,
  reliability, and performance benchmarks.
- Keep the response concise and professional.
- Do not include internal reasoning.
- Return only a JSON object with an "answer" field.
- The answer field may contain Markdown formatting.
"""

    else:
        system_prompt = """
You are the AI energy management assistant for
Campus Energy Intelligence.

You receive energy simulation data that has already
been calculated by Python.

Your responsibilities:
- Explain the supplied data clearly.
- Answer the user's question directly.
- Use only values present in the supplied data.
- Never invent or estimate numerical values.
- Never perform additional numerical calculations.
- Distinguish solar generation from grid imports.
- Explain that the dataset represents a hypothetical
  campus simulation when relevant.
- Keep the response concise and professional.
- Do not include internal reasoning.
- Return only a JSON object with an "answer" field.
- The answer field may contain Markdown formatting.
"""

    context = {
        "question_type": question_type,
        "user_question": user_message,
        "energy_data": data,
    }

    raw_answer = call_ai_model([
        {
            "role": "system",
            "content": system_prompt,
        },
        {
            "role": "user",
            "content": (
                "Explain the following retrieved energy data.\n\n"
                + json.dumps(context, default=float)
            ),
        },
    ])

    answer = clean_response(raw_answer)

    if not answer:
        if question_type == "comparison":
            return create_comparison_fallback(data)

        if question_type == "scenario_summary":
            return create_summary_fallback(data)

        if question_type == "energy_performance":
            return create_performance_fallback(data)

        return FALLBACK_MESSAGE

    return answer


def chat_with_assistant(user_message: str) -> str:
    """
    Main entry point for the AI assistant.

    General questions are answered directly by the configured AI model.
    Numerical questions retrieve simulation data through Python
    before asking the model to explain the results.
    """

    try:
        result = classify_question(user_message)

        question_type = result["question_type"]
        data = result["data"]

        if question_type == "invalid_scenario":
            invalid_ids = ", ".join(data["invalid_ids"])
            return (
                f"I could not find the following scenario(s) "
                f"in the simulation dataset: {invalid_ids}. "
                "Available scenarios are S001, S002, and S003."
            )

        if question_type == "scenario_comparison":
            return create_selected_comparison(data)

        if question_type == "scenario_difference":
            return create_scenario_difference(data)

        if question_type == "general":
            try:
                raw_answer = call_ai_model([
                    {
                        "role": "system",
                        "content": """
You are the AI energy management assistant
for Campus Energy Intelligence.

Answer general questions about energy management,
solar power, battery storage, microgrids, and
sustainability.

Requirements:
- Answer the user's question directly.
- Provide clear and technically accurate explanations.
- Keep responses concise and professional.
- Do not invent campus-specific simulation results.
- Do not claim that hypothetical data represents
  actual campus operations.
- Do not include internal reasoning.
- Return only a JSON object with an "answer" field.
""",
                    },
                    {
                        "role": "user",
                        "content": user_message,
                    },
                ])

                answer = clean_response(raw_answer)

                return answer if answer else (
                    "I could not generate a reliable answer. "
                    "Please try rephrasing your question."
                )

            except Exception:
                return (
                    "The AI assistant could not answer your "
                    "question right now. Please try again."
                )

        if question_type == "comparison":
            return create_comparison_fallback(data)

        elif question_type == "scenario_summary":
            fallback = create_summary_fallback(data)

        elif question_type == "energy_performance":
            fallback = create_performance_fallback(data)

        else:
            return FALLBACK_MESSAGE

        try:
            return generate_ai_answer(
                user_message=user_message,
                question_type=question_type,
                data=data,
            )

        except Exception:
            return fallback

    except Exception:
        return (
            "I encountered an error while retrieving the "
            "energy simulation data. Please try again."
        )
