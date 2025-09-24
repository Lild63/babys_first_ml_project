from pydantic import ValidationError
from deepeval.models import OllamaModel
from deepeval.test_case import LLMTestCase, LLMTestCaseParams
from deepeval.metrics import JsonCorrectnessMetric, FaithfulnessMetric
import regex as re
import json
from validation import FileLevel


#Schema Completeness
def pydantic_validity(output):
    score = 1.0
    try:
        FileLevel.model_validate_json(output)
        validated_model = FileLevel.model_validate_json(output)
        dict(validated_model)
    except ValidationError as e:
        print(e.errors())
        missing_fields = 0
        for i in e.errors():
            if i.get("type") == "missing":
                missing_fields += 1
                score -= 0.2
                if missing_fields >= 2:
                    print("ESCALATE") #return score = 0, None
            else:
                score -= 0.1
    return score


def evaluator(actual, expected):
    if abs(actual-expected) <= 1:
        return 0
    elif abs(actual-expected) > 1 and abs(actual-expected) <= 5:
        return 0.05
    else:
        return 0.1


def numbering_consistency(content):
    content = json.loads(content)
    score = 1.0

    for i, chapter in enumerate(content["Chapters"], start=1):
        score -= evaluator(chapter["ChapterNumber"], i)
        chapter["ChapterNumber"] = i
        info_sections = chapter["InfoSections"]
        for j, section in enumerate(info_sections, start=1):
            score -= evaluator(section["SectionNumber"], j)
            section["SectionNumber"] = j
        for task_num in range(len(chapter["MaintenanceTasks"])):
            num_of_task_steps = chapter["MaintenanceTasks"][task_num]["NumSteps"]
            maintenance_task_steps = chapter["MaintenanceTasks"][task_num]["Steps"]
            for k, step in enumerate(maintenance_task_steps, start=1):
                score -= evaluator(step["StepNumber"], k)
                step["StepNumber"] = k
                num_of_task_steps -= 1
            if abs(num_of_task_steps) > 0:
                score -= 0.05
                if abs(num_of_task_steps) > 2:
                    score -= 0.1

    return score


def list_item_consistency(content, num_list_elements_original):
    content = json.loads(content)
    num_list_elements_in_json = 0
    for i, chapter in enumerate(content["Chapters"], start=1):
        chapter["ChapterNumber"] = i
        info_sections = chapter["InfoSections"]
        for j, section in enumerate(info_sections, start=1):
            num_list_elements_in_json += len(section["SectionDetails"])
        for task_num in range(len(chapter["MaintenanceTasks"])):
            maintenance_task_steps = chapter["MaintenanceTasks"][task_num]["Steps"]
            num_list_elements_in_json += len(maintenance_task_steps)

    inconsistent_list_count = abs(num_list_elements_original - num_list_elements_in_json)
    score -= (inconsistent_list_count * 0.05)

    return score


def test_json_correctness(model, content):
    json_correctness_metric = JsonCorrectnessMetric(
        threshold=0.6,
        model=model,
        expected_schema=FileLevel, 
    )

    test_case = LLMTestCase(
        input = "Take the output and validate against the schema",
        actual_output = content
    )

    json_correctness_metric.measure(test_case)
    return json_correctness_metric.score


def test_faithfulness_metric(model, content, original_cleaned_text):
    faithfulness_metric = FaithfulnessMetric(
        threshold=0.6,
        model=model,
        include_reason = True,
    )

    test_case = LLMTestCase(
        input = "Take the output and validate against the context",
        actual_output = content,
        retrieval_context = original_cleaned_text.splitlines()
    )

    faithfulness_metric.measure(test_case)
    return faithfulness_metric.score