from text_util import slugify
assert slugify('Hello World') == 'hello-world'
assert slugify('a b c') == 'a-b-c'
print('OK: all assertions passed')
