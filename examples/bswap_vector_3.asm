# Третий исходный вектор длины 8 размещён по адресам 300..307.
load_const 300
load_const 0x1357
store
load_const 301
load_const 0x2468
store
load_const 302
load_const 0x0ACE
store
load_const 303
load_const 0x00FF
store
load_const 304
load_const 0x0100
store
load_const 305
load_const 0x3A5C
store
load_const 306
load_const 0x0123
store
load_const 307
load_const 0x2F10
store

# Выполнить bswap и записать каждый результат на прежнее место.
load_const 300
load_const 300
load 0
bswap
store
load_const 301
load_const 301
load 0
bswap
store
load_const 302
load_const 302
load 0
bswap
store
load_const 303
load_const 303
load 0
bswap
store
load_const 304
load_const 304
load 0
bswap
store
load_const 305
load_const 305
load 0
bswap
store
load_const 306
load_const 306
load 0
bswap
store
load_const 307
load_const 307
load 0
bswap
store
