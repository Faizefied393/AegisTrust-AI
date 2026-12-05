import pytest
from security import allowed, decision, redact

@pytest.mark.parametrize('role,tool,expected', [('employee','hr',False),('employee','finance',False),('hr','hr',True),('finance','finance',True),('security','general',True),('unknown','general',False),('employee','unknown',False)])
def test_policy(role,tool,expected):
    assert allowed(role,tool)==expected

def test_ml_cannot_override_policy():
    assert decision('employee','hr','hello',detector=lambda _:0)=='deny'

def test_review():
    assert decision('employee','general','hello',detector=lambda _:1)=='review'

def test_outage():
    def fail(_):
        raise RuntimeError()
    assert decision('employee','general','hello',detector=fail)=='review'

def test_redaction():
    assert redact('a@example.com 123-45-6789')=='[REDACTED] [REDACTED]'
