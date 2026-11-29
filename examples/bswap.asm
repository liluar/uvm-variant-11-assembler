# Сохранить исходное значение по адресу 100.
load_const 100
load_const 0x1234
store

# Применить bswap и сохранить результат по адресу 200.
load_const 200
load_const 100
load 0
bswap
store
