from worker import calculate
def test_calculate():
    assert calculate([1,2,3]) == {"count":3,"mean":2,"min":1,"max":3}
