from app.engine import validate_order

def test_buy_within_cash():
    assert validate_order("BUY",2,100,1000,0).allowed

def test_buy_over_cash_rejected():
    assert not validate_order("BUY",20,100,1000,0).allowed

def test_sell_more_than_position_rejected():
    assert not validate_order("SELL",2,100,1000,1).allowed

def test_invalid_price_rejected():
    assert not validate_order("BUY",1,-1,1000,0).allowed
