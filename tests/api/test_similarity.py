from app.services.similarity import max_similarity


def test_similarity_guard_detects_overlap():
    past = ["This question asks about gradient descent and learning rate."]
    prompt = "Explain gradient descent and how the learning rate affects convergence."
    score = max_similarity(prompt, past)
    assert score > 0
