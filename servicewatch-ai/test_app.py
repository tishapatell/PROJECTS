from app import Event, retrieve
def test_empty():
    assert retrieve({"logs":[]}) == {"context":[]}
def test_event():
    assert Event(service="api",latency=10,message="ok").error is False
