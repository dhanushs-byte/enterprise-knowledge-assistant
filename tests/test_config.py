import pytest
from knowledge_assistant.config import Settings

def test_valid_config():
    s = Settings(top_k=5, candidate_k=50)
    s.validate()

def test_invalid_top_k_config():
    s = Settings(top_k=10, candidate_k=5)
    with pytest.raises(ValueError):
        s.validate()
