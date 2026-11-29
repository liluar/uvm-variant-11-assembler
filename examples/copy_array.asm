# Инициализировать исходный массив по адресам 100..102.
load_const 100
load_const 11
store
load_const 101
load_const 22
store
load_const 102
load_const 33
store

# Скопировать значения по адресам 200..202.
load_const 200
load_const 100
load 0
store
load_const 201
load_const 101
load 0
store
load_const 202
load_const 102
load 0
store
