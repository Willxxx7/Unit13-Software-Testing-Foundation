import pytest
from quickshop_v1 import calculate

def test_normal_purchase():
    assert calculate('Mouse','2')[2] == 30

def test_minimum_quantity():
    assert calculate('Keyboard','1')[2] == 25

def test_maximum_quantity():
    assert calculate('Mouse','10')[2] == 135

def test_discount_above_threshold():
    assert calculate('Monitor','1')[2] == 112.50

def test_zero_quantity_rejected():
    with pytest.raises(ValueError):
        calculate('Mouse','0')

def test_text_quantity_rejected():
    with pytest.raises(ValueError):
        calculate('Mouse','abc')

def test_fractional_quantity_rejected():
    with pytest.raises(ValueError):
        calculate('Mouse','1.5')

def test_unknown_product_rejected():
    with pytest.raises(ValueError):
        calculate('Unknown','1')

def test_upper_boundary_rejected():
    with pytest.raises(ValueError):
        calculate('Mouse','11')

def test_exact_discount_threshold():
    assert calculate('Keyboard','4')[2] == 90

@pytest.mark.skip(reason='GUI reset requires manual testing in this demonstration')
def test_gui_reset():
    pass

@pytest.mark.skip(reason='Regression testing awaits a corrected software version')
def test_regression_after_fix():
    pass
