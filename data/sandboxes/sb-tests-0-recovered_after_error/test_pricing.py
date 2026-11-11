from pricing import apply_discount
assert apply_discount(200, 25) == 150
assert apply_discount(80, 0) == 80
print('OK: all assertions passed')
