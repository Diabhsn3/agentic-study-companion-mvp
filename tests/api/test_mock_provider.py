from app.services.mock_exam import generate_mock_exam


def test_mock_provider_generates_exam():
    style = {
        "language": "EN",
        "topics_weight": [{"topic": "supervised learning", "weight": 0.5}],
    }
    exam = generate_mock_exam(style, ["supervised learning"], {"num_questions": 2, "mix": "mixed", "time_minutes": 60, "total_points": 100})
    assert "sections" in exam
    assert exam["sections"][0]["questions"]
