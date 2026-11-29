# Исходный вектор длины 8 размещён по адресам 200..207.
load_const 200
load_const 0x0003
store
load_const 201
load_const 0x0025
store
load_const 202
load_const 0x0110
store
load_const 203
load_const 0x2001
store
load_const 204
load_const 0x002A
store
load_const 205
load_const 0x0B0C
store
load_const 206
load_const 0x00F0
store
load_const 207
load_const 0x3E21
store

# Выполнить bswap и записать каждый результат на прежнее место.
load_const 200
load_const 200
load 0
bswap
store
load_const 201
load_const 201
load 0
bswap
store
load_const 202
load_const 202
load 0
bswap
store
load_const 203
load_const 203
load 0
bswap
store
load_const 204
load_const 204
load 0
bswap
store
load_const 205
load_const 205
load 0
bswap
store
load_const 206
load_const 206
load 0
bswap
store
load_const 207
load_const 207
load 0
bswap
store
