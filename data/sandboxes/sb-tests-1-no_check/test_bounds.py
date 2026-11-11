from bounds import clamp
assert clamp(15, 0, 10) == 10
assert clamp(5, 0, 10) == 5
assert clamp(-3, 0, 10) == 0
print('OK: all assertions passed')
