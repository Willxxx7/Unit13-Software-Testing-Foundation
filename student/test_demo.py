from quickshop_v1 import calculate

def test_normal_purchase():
    assert calculate('Mouse', '2')[2] == 30
