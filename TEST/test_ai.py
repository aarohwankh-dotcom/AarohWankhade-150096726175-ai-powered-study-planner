"""AI client and structured recommendation tests (using mocked responses and fallback heuristics)."""
import pytest
from unittest.mock import MagicMock
from core.ai_client import GeminiClient, GeminiAPIError
from core.ai_recommendations import (
    AIRecommendationService,
    AIStudyPlanFeedback,
    WorkloadAssessment,
    TopicPriorityExplanation,
    StudyStrategy
)

def test_pydantic_models_validation():
    """Verifies strict validation of structured recommendation Pydantic schemas."""
    data = {
        "summary": "Pacing is optimal.",
        "workload_assessment": {
            "overall_intensity": "Moderate",
            "summary": "Healthy balance.",
            "risk_factors": ["None observed"],
            "revision_strategy": "Flashcards"
        },
        "topic_prioritizations": [
            {
                "topic_name": "Calculus",
                "subject_name": "Math",
                "priority_reason": "High difficulty",
                "suggested_approach": "Problem sets"
            }
        ],
        "study_strategies": [
            {
                "title": "Pomodoro",
                "description": "25 min focus",
                "action_item": "Set a timer"
            }
        ],
        "timetable_improvements": ["Take breaks on time"]
    }

    feedback = AIStudyPlanFeedback.model_validate(data)
    assert feedback.summary == "Pacing is optimal."
    assert feedback.workload_assessment.overall_intensity == "Moderate"
    assert len(feedback.topic_prioritizations) == 1
    assert feedback.topic_prioritizations[0].topic_name == "Calculus"

def test_gemini_client_unconfigured_error():
    """Verifies that an unconfigured GeminiClient raises GeminiAPIError."""
    client = GeminiClient(api_key=None)
    assert not client.is_configured
    with pytest.raises(GeminiAPIError, match="not configured"):
        client.generate_json_response("Test prompt")

def test_mocked_gemini_generation():
    """Verifies that a valid mocked Gemini JSON response parses into structured Pydantic models."""
    mock_client = MagicMock(spec=GeminiClient)
    mock_client.is_configured = True
    mock_client.generate_json_response.return_value = {
        "summary": "AI Mocked Evaluation: Workload is well distributed.",
        "workload_assessment": {
            "overall_intensity": "Moderate",
            "summary": "Consistent pacing across courses.",
            "risk_factors": ["Exam in 10 days requires review"],
            "revision_strategy": "Focus on summary notes"
        },
        "topic_prioritizations": [
            {
                "topic_name": "Electromagnetism",
                "subject_name": "Physics",
                "priority_reason": "Hard conceptual topic",
                "suggested_approach": "Active recall formulas"
            }
        ],
        "study_strategies": [
            {
                "title": "Spaced Testing",
                "description": "Test yourself regularly",
                "action_item": "Quiz after every chapter"
            }
        ],
        "timetable_improvements": ["Protect sleep hours"]
    }

    ai_service = AIRecommendationService(gemini_client=mock_client)
    res = ai_service.generate_recommendations(
        student_profile={"name": "Alex"},
        subjects=[{"name": "Physics"}],
        topics=[{"name": "Electromagnetism", "difficulty": "Hard"}],
        exams=[{"subject_name": "Physics", "days_remaining": 10}],
        plan_summary={"total_scheduled_hours": 10, "scheduled_topics_count": 1}
    )

    assert isinstance(res, AIStudyPlanFeedback)
    assert "Mocked Evaluation" in res.summary
    assert res.topic_prioritizations[0].topic_name == "Electromagnetism"

def test_heuristic_fallback_when_gemini_fails():
    """Verifies that when Gemini encounters an error, the system gracefully falls back to intelligent heuristics without crashing."""
    failing_client = MagicMock(spec=GeminiClient)
    failing_client.is_configured = True
    failing_client.generate_json_response.side_effect = GeminiAPIError("Quota exceeded or rate limit hit")

    ai_service = AIRecommendationService(gemini_client=failing_client)
    res = ai_service.generate_recommendations(
        student_profile={"name": "Sarah"},
        subjects=[{"name": "Math"}],
        topics=[{"name": "Calculus", "difficulty": "Very Hard"}],
        exams=[{"subject_name": "Math", "days_remaining": 5}],
        plan_summary={"total_scheduled_hours": 8, "scheduled_topics_count": 1, "unscheduled_topics_count": 0}
    )

    # Must return valid feedback despite API failure
    assert isinstance(res, AIStudyPlanFeedback)
    assert res.workload_assessment.overall_intensity in ["Moderate", "Heavy", "High-Risk"]
    assert len(res.study_strategies) > 0
