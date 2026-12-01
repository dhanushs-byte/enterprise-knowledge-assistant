from knowledge_assistant.retrieval import reciprocal_rank_fusion

def test_rrf_prefers_item_ranked_high_in_both_lists():
    result = reciprocal_rank_fusion(["a", "b"], ["a", "c"])
    assert result[0] == "a"

def test_rrf_handles_empty_lists():
    assert reciprocal_rank_fusion([], []) == []
