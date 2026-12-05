from fastapi.testclient import TestClient
import api

client = TestClient(api.app)

def test_invalid_token(monkeypatch):
    monkeypatch.setenv('TOKEN_EMPLOYEE','test-employee')
    assert client.post('/execute',json={'text':'summary','tool':'general'}).status_code == 401

def test_role_denial(monkeypatch,tmp_path):
    monkeypatch.setenv('TOKEN_EMPLOYEE','test-employee')
    monkeypatch.setenv('AUDIT_DB',str(tmp_path/'audit.db'))
    response=client.post('/execute',headers={'X-Lab-Token':'test-employee'},json={'text':'summary','tool':'hr'})
    assert response.json()['decision']=='deny'
    assert response.json()['output'] is None

def test_audit_requires_security(monkeypatch):
    monkeypatch.setenv('TOKEN_EMPLOYEE','test-employee')
    assert client.get('/events',headers={'X-Lab-Token':'test-employee'}).status_code==403
