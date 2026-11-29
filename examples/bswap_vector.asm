# Исходный вектор длины 8 размещён по адресам 100..107.
load_const 100
load_const 0x0001
store
load_const 101
load_const 0x0012
store
load_const 102
load_const 0x1234
store
load_const 103
load_const 0x3FFF
store
load_const 104
load_const 0x00A5
store
load_const 105
load_const 0x0102
store
load_const 106
load_const 0x0408
store
load_const 107
load_const 0x1000
store

# Применить bswap к каждому элементу и записать его на прежнее место.
load_const 100
load_const 100
load 0
bswap
store
load_const 101
load_const 101
load 0
bswap
store
load_const 102
load_const 102
load 0
bswap
store
load_const 103
load_const 103
load 0
bswap
store
load_const 104
load_const 104
load 0
bswap
store
load_const 105
load_const 105
load 0
bswap
store
load_const 106
load_const 106
load 0
bswap
store
load_const 107
load_const 107
load 0
bswap
store
