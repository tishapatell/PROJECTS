from views import validate
def test_pass():
    assert validate(dict(device="demo",frequency=2400,rssi=-60,snr=30))["passed"]
def test_fail():
    assert not validate(dict(device="demo",frequency=2400,rssi=-90,snr=10))["passed"]
