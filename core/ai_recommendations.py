"""AI Recommendations and Structured Pydantic Models for StudyPilot AI."""
from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field, ValidationError as PydanticValidationError
from core.ai_client import GeminiClient, GeminiAPIError
import logging

logger = logging.getLogger(__name__)

class TopicPriorityExplanation(BaseModel):
    topic_name: str = Field(description="Name of the topic")
    subject_name: str = Field(description="Associated subject name")
    priority_reason: str = Field(description="Reason why this topic received this scheduling priority")
    suggested_approach: str = Field(description="Recommended study technique for mastering this topic")

class StudyStrategy(BaseModel):
    title: str = Field(description="Strategy name (e.g., Active Recall, Pomodoro Interval)")
    description: str = Field(description="Brief explanation of the technique")
    action_item: str = Field(description="Concrete step the student can take today")

class WorkloadAssessment(BaseModel):
    overall_intensity: str = Field(description="Assessment of intensity: Moderate, Heavy, or High-Risk")
    summary: str = Field(description="Concise analysis of current student study load")
    risk_factors: List[str] = Field(default_factory=list, description="Potential bottlenecks or overload risks")
    revision_strategy: str = Field(description="Recommended approach for pre-exam revision")

class AIStudyPlanFeedback(BaseModel):
    summary: str = Field(description="High-level evaluation of the student's study plan")
    workload_assessment: WorkloadAssessment
    topic_prioritizations: List[TopicPriorityExplanation]
    study_strategies: List[StudyStrategy]
    timetable_improvements: List[str]

class AIRecommendationService:
    """Orchestrates AI recommendation generation with schema validation and offline heuristic fallback."""

    def __init__(self, gemini_client: Optional[GeminiClient] = None):
        self.client = gemini_client

    def generate_recommendations(
        self,
        student_profile: Dict[str, Any],
        subjects: List[Dict[str, Any]],
        topics: List[Dict[str, Any]],
        exams: List[Dict[str, Any]],
        plan_summary: Dict[str, Any]
    ) -> AIStudyPlanFeedback:
        """Generates validated structured study recommendations using Gemini or offline heuristic fallback."""
        if self.client and self.client.is_configured:
            try:
                return self._generate_with_gemini(student_profile, subjects, topics, exams, plan_summary)
            except GeminiAPIError as e:
                logger.warning("Gemini API call failed (%s); falling back to intelligent heuristic recommendations.", e)
            except Exception as e:
                logger.warning("Unexpected error during AI generation (%s); falling back to heuristics.", e)

        # Fallback heuristic engine
        return self._generate_heuristic_recommendations(student_profile, subjects, topics, exams, plan_summary)

    def _generate_with_gemini(
        self,
        student_profile: Dict[str, Any],
        subjects: List[Dict[str, Any]],
        topics: List[Dict[str, Any]],
        exams: List[Dict[str, Any]],
        plan_summary: Dict[str, Any]
    ) -> AIStudyPlanFeedback:
        """Calls Gemini API with structured prompt and parses into Pydantic model."""
        prompt = f"""
You are an expert academic advisor for StudyPilot AI. Analyze the following student schedule and workload, then return structured recommendations.
NOTE: Do NOT create or alter specific dates or times; the scheduling engine has already mathematically determined the timetable slots. Your role is educational strategy, cognitive load management, and prioritization advice.

STUDENT PROFILE:
- Name: {student_profile.get('name', 'Student')}
- Academic Level: {student_profile.get('academic_level', 'General')}

SUBJECTS & EXAMINATIONS:
{json_compact(subjects)}

UPCOMING EXAMS:
{json_compact(exams)}

SAMPLE TOPICS (Difficulty & Durations):
{json_compact(topics[:15])}

STUDY PLAN METRICS:
- Total Scheduled Hours: {plan_summary.get('total_scheduled_hours', 0)}h
- Total Topics: {plan_summary.get('total_topics_count', 0)}
- Scheduled Topics: {plan_summary.get('scheduled_topics_count', 0)}
- Unscheduled Topics: {plan_summary.get('unscheduled_topics_count', 0)}
- Scheduling Warnings: {plan_summary.get('warnings', [])}

RESPONSE REQUIREMENTS:
Return a JSON object conforming exactly to this structure:
{{
  "summary": "Concise 2-3 sentence overview of the student's study position.",
  "workload_assessment": {{
    "overall_intensity": "Moderate | Heavy | High-Risk",
    "summary": "Analysis of the workload balance and daily demand.",
    "risk_factors": ["Risk 1", "Risk 2"],
    "revision_strategy": "Guidance on how to approach the scheduled revision sessions."
  }},
  "topic_prioritizations": [
    {{
      "topic_name": "Topic Name",
      "subject_name": "Subject Name",
      "priority_reason": "Why this was scheduled early (e.g. proximity of exam, high difficulty).",
      "suggested_approach": "Effective pedagogical method (e.g. practice problems, mind mapping, active recall)."
    }}
  ],
  "study_strategies": [
    {{
      "title": "Strategy Name",
      "description": "Explanation of technique.",
      "action_item": "Concrete daily action."
    }}
  ],
  "timetable_improvements": [
    "Practical suggestion to improve retention or reduce burnout."
  ]
}}
"""
        raw_json = self.client.generate_json_response(
            prompt=prompt,
            system_instruction="You are a warm, highly analytical academic mentor specializing in cognitive science and study optimization."
        )

        try:
            return AIStudyPlanFeedback.model_validate(raw_json)
        except PydanticValidationError as pe:
            logger.error("Gemini response failed Pydantic validation: %s", pe)
            return self._generate_heuristic_recommendations(student_profile, subjects, topics, exams, plan_summary)

    def _generate_heuristic_recommendations(
        self,
        student_profile: Dict[str, Any],
        subjects: List[Dict[str, Any]],
        topics: List[Dict[str, Any]],
        exams: List[Dict[str, Any]],
        plan_summary: Dict[str, Any]
    ) -> AIStudyPlanFeedback:
        """Rule-based intelligent recommendations guaranteeing reliable insights even without an external API key."""
        unscheduled = plan_summary.get("unscheduled_topics_count", 0)
        scheduled_hours = plan_summary.get("total_scheduled_hours", 0)

        # Determine intensity
        if unscheduled > 0 or scheduled_hours > 30:
            intensity = "High-Risk"
            workload_summary = f"High workload detected with {scheduled_hours}h scheduled and {unscheduled} unallocated topic(s). Time constraints are tight before upcoming exam deadlines."
            risk_factors = [
                f"{unscheduled} topic(s) currently exceed available study capacity before deadlines.",
                "Potential cognitive fatigue if study sessions are back-to-back."
            ]
        elif scheduled_hours > 15:
            intensity = "Heavy"
            workload_summary = f"Substantial study commitment of {scheduled_hours}h scheduled across active subjects. Steady daily pacing is necessary to avoid cramming."
            risk_factors = [
                "Consecutive heavy study days require strict adherence to break intervals.",
                "Upcoming examinations in the next 1-2 weeks will require dedicated revision."
            ]
        else:
            intensity = "Moderate"
            workload_summary = f"Well-balanced study distribution with {scheduled_hours}h scheduled across {plan_summary.get('scheduled_topics_count', 0)} topics."
            risk_factors = [
                "Maintain consistent daily habits to avoid falling behind."
            ]

        # Prioritization explanations for top topics
        prioritizations = []
        for t in topics[:4]:
            diff = t.get("difficulty", "Medium")
            sub_name = t.get("subject_name", "Subject")
            if diff in ["Hard", "Very Hard"]:
                reason = f"Ranked high in schedule due to '{diff}' difficulty level and exam urgency."
                approach = "Use the Feynman Technique: teach the concept in simple words, identify gaps, and solve practice problems."
            else:
                reason = "Scheduled systematically to build foundational mastery before progressing to advanced chapters."
                approach = "Apply Active Recall with flashcards and self-quizzing rather than passive re-reading."

            prioritizations.append(
                TopicPriorityExplanation(
                    topic_name=t.get("name", "Topic"),
                    subject_name=sub_name,
                    priority_reason=reason,
                    suggested_approach=approach
                )
            )

        # Standard evidence-based strategies
        strategies = [
            StudyStrategy(
                title="Spaced Repetition & Active Recall",
                description="Test yourself 24 hours after initial topic completion to solidify neural pathways.",
                action_item="Spend the first 5 minutes of each new study session summarizing yesterday's topic without looking at notes."
            ),
            StudyStrategy(
                title="Interleaved Subject Practice",
                description="Alternating between different subjects prevents cognitive saturation and improves retention.",
                action_item="Follow the scheduled topic shifts and avoid doing more than two consecutive hours on a single subject."
            ),
            StudyStrategy(
                title="Structured Break Recovery",
                description="Brief breaks (10-20 min) allow the brain's default mode network to consolidate memory.",
                action_item="Step away completely from screens during breaks—hydrate and do light physical stretching."
            )
        ]

        improvements = [
            "Protect the final 48 hours before each exam exclusively for mock questions and high-yield revision.",
            "If sessions feel overwhelming, reduce single topic duration to 45 minutes with 10-minute breaks.",
        ]
        if unscheduled > 0:
            improvements.append(
                f"Increase weekend or Friday study availability by 1-2 hours to fit the {unscheduled} unallocated topic(s)."
            )

        return AIStudyPlanFeedback(
            summary=f"Plan generated for {student_profile.get('name', 'Student')}: Paced across {plan_summary.get('scheduled_topics_count', 0)} topics with focus on upcoming exam deadlines.",
            workload_assessment=WorkloadAssessment(
                overall_intensity=intensity,
                summary=workload_summary,
                risk_factors=risk_factors,
                revision_strategy="Use pre-exam revision slots for timed past paper simulations and flashcard drills."
            ),
            topic_prioritizations=prioritizations,
            study_strategies=strategies,
            timetable_improvements=improvements
        )

def json_compact(obj: Any) -> str:
    """Helper to dump readable compact string for prompt injection."""
    import json
    return json.dumps(obj, default=str)
