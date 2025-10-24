# -*- coding: utf-8 -*-

import math
import re
from fractions import Fraction
from dataclasses import dataclass
from typing import List, Tuple, Union, Callable, Optional, Any

###############################################################################
# ВСПОМОГАТЕЛЬНЫЕ СЛОВАРИ ЧИСЕЛ (РУССКИЕ СЛОВА -> ЧИСЛА) ДЛЯ < 100
###############################################################################

UNITS = {
    "ноль": 0, "ноли": 0,  
    "один": 1, "одна": 1, "одно": 1,
    "два": 2, "две": 2,
    "три": 3,
    "четыре": 4,
    "пять": 5,
    "шесть": 6,
    "семь": 7,
    "восемь": 8,
    "девять": 9,
}

TEENS = {
    "десять": 10,
    "одиннадцать": 11,
    "двенадцать": 12,
    "тринадцать": 13,
    "четырнадцать": 14,
    "пятнадцать": 15,
    "шестнадцать": 16,
    "семнадцать": 17,
    "восемнадцать": 18,
    "девятнадцать": 19,
}

TENS = {
    "двадцать": 20,
    "тридцать": 30,
    "сорок": 40,
    "пятьдесят": 50,
    "шестьдесят": 60,
    "семьдесят": 70,
    "восемьдесят": 80,
    "девяносто": 90,
}

# для вывода
UNITS_WORDS_MASC = {
    0: "ноль",
    1: "один",
    2: "два",
    3: "три",
    4: "четыре",
    5: "пять",
    6: "шесть",
    7: "семь",
    8: "восемь",
    9: "девять",
}
UNITS_WORDS_FEM = {
    0: "ноль",
    1: "одна",
    2: "две",
    3: "три",
    4: "четыре",
    5: "пять",
    6: "шесть",
    7: "семь",
    8: "восемь",
    9: "девять",
}
TEENS_WORDS = {
    10: "десять",
    11: "одиннадцать",
    12: "двенадцать",
    13: "тринадцать",
    14: "четырнадцать",
    15: "пятнадцать",
    16: "шестнадцать",
    17: "семнадцать",
    18: "восемнадцать",
    19: "девятнадцать",
}
TENS_WORDS = {
    20: "двадцать",
    30: "тридцать",
    40: "сорок",
    50: "пятьдесят",
    60: "шестьдесят",
    70: "семьдесят",
    80: "восемьдесят",
    90: "девяносто",
}

###############################################################################
# ДОЛИ ДЛЯ ДЕСЯТИЧНЫХ ДРОБЕЙ (СЛОВА -> СТЕПЕНЬ 10)
###############################################################################
# ключевые слова форм множественного числа для вывода и парсинга
DEC_FRAC_FORMS = [
    (1, ["десятая", "десятых", "десятые"]),
    (2, ["сотая", "сотых", "сотые"]),
    (3, ["тысячная", "тысячных", "тысячные"]),
    (4, ["десятитысячная", "десятитысячных", "десятитысячные"]),
    (5, ["стотысячная", "стотысячных", "стотысячные"]),
    (6, ["миллионная", "миллионных", "миллионные"]),
]
FORM_TO_POWER = {}
for p, forms in DEC_FRAC_FORMS:
    for f in forms:
        FORM_TO_POWER[f] = p

###############################################################################
# СЛОВАРИ ДЛЯ ЗНАМЕНАТЕЛЕЙ ОБЫЧНЫХ ДРОБЕЙ (2..100 ПРИЛЕПИМ БАЗОВЫЕ ФОРМЫ)
###############################################################################
DENOM_FORMS = {
    2: ["вторых", "вторая", "вторую"],
    3: ["третьих", "третья", "третью"],
    4: ["четвертых", "четвертая", "четвертую"],
    5: ["пятых", "пятая", "пятую"],
    6: ["шестых", "шестая", "шестую"],
    7: ["седьмых", "седьмая", "седьмую"],
    8: ["восьмых", "восьмая", "восьмую"],
    9: ["девятых", "девятая", "девятую"],
    10: ["десятых", "десятая", "десятую"],
    11: ["одиннадцатых", "одиннадцатая", "одиннадцатую"],
    12: ["двенадцатых", "двенадцатая", "двенадцатую"],
    13: ["тринадцатых", "тринадцатая", "тринадцатую"],
    14: ["четырнадцатых", "четырнадцатая", "четырнадцатую"],
    15: ["пятнадцатых", "пятнадцатая", "пятнадцатую"],
    16: ["шестнадцатых", "шестнадцатая", "шестнадцатую"],
    17: ["семнадцатых", "семнадцатая", "семнадцатую"],
    18: ["восемнадцатых", "восемнадцатая", "восемнадцатую"],
    19: ["девятнадцатых", "девятнадцатая", "девятнадцатую"],
    20: ["двадцатых", "двадцатая", "двадцатую"],
    30: ["тридцатых", "тридцатая", "тридцатую"],
    40: ["сороковых", "сороковая", "сороковую"],
    50: ["пятидесятых", "пятидесятая", "пятидесятую"],
    60: ["шестидесятых", "шестидесятая", "шестидесятую"],
    70: ["семидесятых", "семидесятая", "семидесятую"],
    80: ["восьмидесятых", "восьмидесятая", "восьмидесятую"],
    90: ["девяностых", "девяностая", "девяностую"],
    100: ["сотых", "сотая", "сотую"],
}
# обратное отображение слов -> знаменатель
DENOM_WORD_TO_NUM = {}
for n, forms in DENOM_FORMS.items():
    for f in forms:
        DENOM_WORD_TO_NUM[f] = n

###############################################################################
# СЛУЖЕБКА: ПРЕОБРАЗОВАНИЯ ЧИСЕЛ <100 ТУДА/ОБРАТНО
###############################################################################

def parse_int_lt100(words: List[str], i: int) -> Tuple[Optional[int], int]:
    """
    Парсит слова числа < 100 начиная с позиции i.
    Возвращает (число или None, новая_позиция).
    """
    if i >= len(words):
        return None, i
    w = words[i]
    # teens
    if w in TEENS:
        return TEENS[w], i + 1
    # tens (+ unit)
    if w in TENS:
        tens = TENS[w]
        j = i + 1
        if j < len(words) and words[j] in UNITS:
            return tens + UNITS[words[j]], j + 1
        return tens, j
    # units
    if w in UNITS:
        return UNITS[w], i + 1
    return None, i

def int_to_words_lt100(n: int, fem: bool=False) -> str:
    assert 0 <= n < 100
    if n < 10:
        return (UNITS_WORDS_FEM if fem else UNITS_WORDS_MASC)[n]
    if 10 <= n < 20:
        return TEENS_WORDS[n]
    tens = (n // 10) * 10
    unit = n % 10
    if unit == 0:
        return TENS_WORDS[tens]
    return f"{TENS_WORDS[tens]} {UNITS_WORDS_FEM[unit] if fem else UNITS_WORDS_MASC[unit]}"

###############################################################################
# ОБЩИЙ ПАРСИНГ ЧИСЛА:
#  - целые <100 (с опц. унарным минусом)
#  - десятичные («и … сотых/тысячных/…») до 1e-6
#  - смешанные («a и b k-тых»)
#  - простые дроби («b k-тых», «одна шестая», «две третьих»)
###############################################################################

@dataclass
class NumberValue:
    # храним как Fraction, точно
    frac: Fraction
    # пометка, что это пришло из десятичной записи (для правил округления вывода)
    came_from_decimal: bool = False

def parse_cardinal(words: List[str], i: int) -> Tuple[Optional[int], int]:
    """Целое < 100, без знака."""
    n, j = parse_int_lt100(words, i)
    return n, j

def parse_decimal_tail(words: List[str], i: int) -> Tuple[Optional[Tuple[int,int]], int]:
    """
    Парсит конструкцию десятичной части: "<число> <формы десятых/сотых/...>"
    Возвращает (число, степень_10), позиция.
    Примеры: "тридцать одна сотая" -> (31, 2)
             "сорок три тысячных" -> (43, 3)
    """
    start = i
    value, j = parse_upto_two_digits(words, i)  # до 2 цифр для наглядности, но допустим до 6
    if value is None:
        # попробуем до шести разрядов
        value, j = parse_upto_six_digits(words, i)
        if value is None:
            return None, i
    if j < len(words) and words[j] in FORM_TO_POWER:
        p = FORM_TO_POWER[words[j]]
        return (value, p), j + 1
    return None, start

def parse_upto_two_digits(words: List[str], i: int) -> Tuple[Optional[int], int]:
    start = i
    n1, j = parse_int_lt100(words, i)
    if n1 is None:
        return None, start
    if n1 >= 100:
        return None, start
    return n1, j

def parse_upto_six_digits(words: List[str], i: int) -> Tuple[Optional[int], int]:
    """
    Разрешим «единицы» слепленные из нескольких блоков <100,
    чтобы покрыть до 6 разрядов (макс. 99 99 99).
    Это упрощение, но работает для типичных фраз: «двадцать три тысячных», etc.
    """
    start = i
    digits: List[int] = []
    j = i
    while len(digits) < 3:  # возьмем до трёх блоков <100 → до 6 цифр
        n, jj = parse_int_lt100(words, j)
        if n is None:
            break
        # превратим число <100 в строку (без лидирующих нулей в первом блоке)
        if not digits:
            s = f"{n}"
        else:
            s = f"{n:02d}"
        for ch in s:
            digits.append(int(ch))
        j = jj
    if not digits:
        return None, start
    val = 0
    for d in digits:
        val = val*10 + d
    return val, j
def parse_simple_fraction(words: List[str], i: int) -> Tuple[Optional[Fraction], int]:
    """
    «одна шестая», «две третьих», «четыре пятых», ...
    numerator: 1..99 (с учетом форм «одна/две»)
    denominator: по словарю форм
    """
    start = i
    num, j = parse_cardinal(words, i)
    if num is None or num == 0:
        return None, start
    if j < len(words) and words[j] in DENOM_WORD_TO_NUM:
        den = DENOM_WORD_TO_NUM[words[j]]
        if den == 0:
            return None, start
        return Fraction(num, den), j + 1
    return None, start

def parse_mixed_fraction(words: List[str], i: int) -> Tuple[Optional[Fraction], int]:
    """
    «a и b k-тых» (смешанное): «двадцать один и четыре пятых»
    """
    start = i
    a, j = parse_cardinal(words, i)
    if a is None:
        return None, start
    if j < len(words) and words[j] in ("и", "целых", "целая", "целое"):
        j += 1
        # либо десятичная часть  … десятых, либо простая дробь
        dec, j2 = parse_decimal_tail(words, j)
        if dec is not None:
            val, p = dec
            frac = Fraction(a) + Fraction(val, 10**p)
            return frac, j2
        # простая дробь
        fr, j3 = parse_simple_fraction(words, j)
        if fr is not None:
            return Fraction(a) + fr, j3
        # если «и» было, но дальше не дробь — откат
        return None, start
    return None, start

def parse_decimal_standalone(words: List[str], i: int) -> Tuple[Optional[Fraction], int, bool]:
    """
    Чистая десятичная без целой части: «тридцать одна сотая»
    или «ноль и тридцать одна сотая».
    Возвращает (Fraction, позиция, came_from_decimal=True/False)
    """
    start = i
    # Вариант «ноль и …»
    if i < len(words) and words[i] in ("ноль", "ноли"):
        j = i + 1
        if j < len(words) and words[j] in ("и", "целых"):
            j += 1
            dec, j2 = parse_decimal_tail(words, j)
            if dec is not None:
                val, p = dec
                return Fraction(val, 10**p), j2, True
    # Вариант «<десятичная часть>»
    dec, j2 = parse_decimal_tail(words, i)
    if dec is not None:
        val, p = dec
        return Fraction(val, 10**p), j2, True
    return None, start, False

def parse_number(words: List[str], i: int) -> Tuple[Optional[NumberValue], int]:
    """
    Объединенный парсер числа:
    - смешанное
    - обычная дробь
    - десятичная
    - целое
    """
    # смешанное
    fr, j = parse_mixed_fraction(words, i)
    if fr is not None:
        return NumberValue(frac=fr, came_from_decimal=False), j
    # десятичная (возможна «ноль и …» или просто «… сотых»)
    fr2, j2, decflag = parse_decimal_standalone(words, i)
    if fr2 is not None:
        return NumberValue(frac=fr2, came_from_decimal=decflag), j2
    # простая дробь
    fr3, j3 = parse_simple_fraction(words, i)
    if fr3 is not None:
        return NumberValue(frac=fr3, came_from_decimal=False), j3
    # целое
    n, j4 = parse_cardinal(words, i)
    if n is not None:
        return NumberValue(frac=Fraction(n), came_from_decimal=False), j4
    return None, i

###############################################################################
# ТОКЕНЫ И ЛЕКСЕР
###############################################################################

TokenType = str  # 'NUM', 'OP', 'LPAREN', 'RPAREN', 'FUNC', 'CONST'

@dataclass
class Token:
    type: TokenType
    value: Any

# Операции и их синонимы
OP_WORDS = {
    "плюс": "+",
    "минус": "-",
    "умножить": "*",
    "умножитьна": "*",
    "разделить": "/",
    "на": None,  # вспомогательное для «умножить на», «разделить на»
    "остаток": "%",
    "остатокотделения": "%",
    "по": None,  # для «по модулю» (необязательно)
    "модулю": "%",
    "в": None,  # для «в степени»
    "степени": "^",
}

FUNC_WORDS = {
    "синус": "sin",
    "косинус": "cos",
    "тангенс": "tan",
}

CONST_WORDS = {
    "пи": math.pi,
}

PAREN_OPEN = {"скобка", "скобкаоткрывается", "скобкаоткрыта", "леваяскобка"}
PAREN_CLOSE = {"закрывается", "закрыта", "праваяскобка", "скобказакрывается"}
def preprocess(text: str) -> List[str]:
    # нижний регистр и нормализация
    text = text.strip().lower()
    # склеим часто употребимые двусоставные маркеры
    text = text.replace("скобка открывается", "скобкаоткрывается")
    text = text.replace("скобка закрывается", "скобказакрывается")
    text = text.replace("умножить на", "умножитьна")
    text = text.replace("разделить на", "разделить")
    text = text.replace("остаток от деления", "остатокотделения")
    text = re.sub(r"\s+", " ", text)
    return text.split()

def lex(words: List[str]) -> List[Token]:
    tokens: List[Token] = []
    i = 0
    while i < len(words):
        w = words[i]

        # скобки
        if w in PAREN_OPEN:
            tokens.append(Token('LPAREN', '('))
            i += 1
            continue
        if w in PAREN_CLOSE:
            tokens.append(Token('RPAREN', ')'))
            i += 1
            continue

        # функции
        if w in FUNC_WORDS:
            tokens.append(Token('FUNC', FUNC_WORDS[w]))
            i += 1
            # опциональное «от»
            if i < len(words) and words[i] == "от":
                i += 1
            continue

        # константы
        if w in CONST_WORDS:
            tokens.append(Token('NUM', NumberValue(frac=Fraction(CONST_WORDS[w]), came_from_decimal=True)))
            i += 1
            continue

        # операции
        if w in OP_WORDS:
            op = OP_WORDS[w]
            if op is not None:
                tokens.append(Token('OP', op))
            i += 1
            continue

        # число/дробь/десятичная/смешанная
        num, j = parse_number(words, i)
        if num is not None:
            tokens.append(Token('NUM', num))
            i = j
            continue

        # отдельное слово «и» может быть частью числа; если дошли сюда — ошибка
        raise ValueError(f"Не могу разобрать слово «{w}» как число или операцию.")
    return tokens

###############################################################################
# ПРЕДИКАТЫ ПОСЛЕДОВАТЕЛЬНОСТИ ТОКЕНОВ И ПРИОРИТЕТЫ (SHUNTING-YARD)
###############################################################################

# Приоритеты
PRECEDENCE = {
    '^': 4,
    'u-': 5,  # унарный минус (наивысший)
    'sin': 5, 'cos': 5, 'tan': 5,
    '*': 3, '/': 3, '%': 3,
    '+': 2, '-': 2,
}

RIGHT_ASSOC = {'^', 'u-'}  # правоассоциативные

def to_rpn(tokens: List[Token]) -> List[Token]:
    output: List[Token] = []
    stack: List[Token] = []
    prev_type: Optional[str] = None

    for t in tokens:
        if t.type == 'NUM':
            output.append(t)
            prev_type = 'NUM'
        elif t.type == 'CONST':
            output.append(t)
            prev_type = 'NUM'
        elif t.type == 'FUNC':
            stack.append(t)
            prev_type = 'FUNC'
        elif t.type == 'OP':
            op = t.value
            # унарный минус, если: начало, после '(' или после другой операции/функции
            if op == '-' and (prev_type is None or prev_type in ('OP', 'LPAREN', 'FUNC')):
                # заменяем на унарный минус
                t = Token('OP', 'u-')
            while stack and stack[-1].type in ('OP', 'FUNC'):
                top = stack[-1]
                top_prec = PRECEDENCE[top.value]
                cur_prec = PRECEDENCE[t.value]
                if (top_prec > cur_prec) or (top_prec == cur_prec and t.value not in RIGHT_ASSOC):
                    output.append(stack.pop())
                else:
                    break
            stack.append(t)
            prev_type = 'OP'
        elif t.type == 'LPAREN':
            stack.append(t)
            prev_type = 'LPAREN'
        elif t.type == 'RPAREN':
            found = False
            while stack:
                x = stack.pop()
                if x.type == 'LPAREN':
                    found = True
                    break
                output.append(x)
            if not found:
                raise ValueError("Скобки несбалансированы или порядок вложенности нарушен.")
            # если за скобкой стоит функция (как f (x))
            if stack and stack[-1].type == 'FUNC':
                output.append(stack.pop())
            prev_type = 'RPAREN'
        else:
            raise ValueError("Внутренняя ошибка токена.")

    while stack:
        x = stack.pop()
        if x.type in ('LPAREN', 'RPAREN'):
            raise ValueError("Скобки несбалансированы.")
        output.append(x)
    return output

###############################################################################
# ВЫЧИСЛИТЕЛЬ RPN
###############################################################################

def frac_from_number(n: NumberValue) -> Fraction:
    return n.frac

def apply_op(op: str, b: NumberValue, a: Optional[NumberValue]=None) -> NumberValue:
    if op == 'u-':
        return NumberValue(frac= -b.frac, came_from_decimal=b.came_from_decimal)
    if a is None:
        raise ValueError("Недостаточно операндов.")
    if op == '+':
        return NumberValue(frac=a.frac + b.frac, came_from_decimal=a.came_from_decimal or b.came_from_decimal)
    if op == '-':
        return NumberValue(frac=a.frac - b.frac, came_from_decimal=a.came_from_decimal or b.came_from_decimal)
    if op == '*':
        return NumberValue(frac=a.frac * b.frac, came_from_decimal=a.came_from_decimal or b.came_from_decimal)
    if op == '/':
        if b.frac == 0:
            raise ZeroDivisionError("Деление на ноль.")
        return NumberValue(frac=a.frac / b.frac, came_from_decimal=True)
    if op == '%':
        if b.frac == 0:
            raise ZeroDivisionError("Деление на ноль (остаток от деления).")
        # остаток только для целых
        if a.frac.denominator != 1 or b.frac.denominator != 1:
            raise ValueError("Остаток от деления определен только для целых чисел.")
        return NumberValue(frac=Fraction(int(a.frac) % int(b.frac), 1), came_from_decimal=False)
    if op == '^':
        # степень: если обе рациональны и степень целая — точная
        if b.frac.denominator == 1:
            exp = int(b.frac)
            if exp >= 0:
                return NumberValue(frac=a.frac ** exp, came_from_decimal=a.came_from_decimal or b.came_from_decimal)
        # иначе — уходим в float
        aval = float(a.frac.numerator) / float(a.frac.denominator)
        bval = float(b.frac.numerator) / float(b.frac.denominator)
        return NumberValue(frac=Fraction.from_float(aval ** bval).limit_denominator(10**6), came_from_decimal=True)
    raise ValueError("Неизвестная операция.")

def apply_func(fname: str, x: NumberValue) -> NumberValue:
    xv = float(x.frac.numerator) / float(x.frac.denominator)
    if fname == 'sin':
        return NumberValue(frac=Fraction.from_float(math.sin(xv)).limit_denominator(10**6), came_from_decimal=True)
    if fname == 'cos':
        return NumberValue(frac=Fraction.from_float(math.cos(xv)).limit_denominator(10**6), came_from_decimal=True)
    if fname == 'tan':
        return NumberValue(frac=Fraction.from_float(math.tan(xv)).limit_denominator(10**6), came_from_decimal=True)
    raise ValueError("Неизвестная функция.")

def eval_rpn(rpn: List[Token]) -> NumberValue:
    st: List[NumberValue] = []
    for t in rpn:
        if t.type == 'NUM':
            st.append(t.value)
        elif t.type == 'OP':
            if t.value == 'u-':
                if not st:
                    raise ValueError("Унарный минус без операнда.")
                b = st.pop()
                st.append(apply_op('u-', b))
            else:
                if len(st) < 2:
                    raise ValueError("Неправильная последовательность чисел и операций.")
                b = st.pop()
                a = st.pop()
                st.append(apply_op(t.value, b, a))
        elif t.type == 'FUNC':
            if not st:
                raise ValueError("Функция без аргумента.")
            x = st.pop()
            st.append(apply_func(t.value, x))
        else:
            raise ValueError("Ошибка в RPN.")
    if len(st) != 1:
        raise ValueError("Неправильная последовательность чисел и операций.")
    return st[0]
###############################################################################
# ПРЕОБРАЗОВАНИЕ ЧИСЛА В СЛОВА
###############################################################################

def number_to_words_int_lt100(n: int) -> str:
    return int_to_words_lt100(n, fem=False)

def integer_to_words(n: int) -> str:
    # для задач достаточно < 10^6, но поддержим хотя бы < 1000 красиво
    if n < 0:
        return "минус " + integer_to_words(-n)
    if n < 100:
        return number_to_words_int_lt100(n)
    # 100..999
    hundreds_words = {
        100:"сто", 200:"двести", 300:"триста", 400:"четыреста",
        500:"пятьсот", 600:"шестьсот", 700:"семьсот",
        800:"восемьсот", 900:"девятьсот",
    }
    if n < 1000:
        h = (n//100)*100
        r = n%100
        if r == 0:
            return hundreds_words[h]
        return f"{hundreds_words[h]} {number_to_words_int_lt100(r)}"
    # дальше — простая форма: тысячи и т.д. (не критично для примеров)
    # сделаем обобщённо до миллионов
    thousands = n // 1000
    rest = n % 1000
    # форма для "тысяча/тысячи/тысяч"
    def thousand_form(k: int) -> str:
        last2 = k % 100
        last = k % 10
        if 11 <= last2 <= 14: return "тысяч"
        if last == 1: return "тысяча"
        if last in (2,3,4): return "тысячи"
        return "тысяч"
    if n < 1_000_000:
        th_words = integer_to_words(thousands)
        if rest == 0:
            return f"{th_words} {thousand_form(thousands)}"
        return f"{th_words} {thousand_form(thousands)} {integer_to_words(rest)}"
    # fallback
    return str(n)

def fraction_to_mixed_words(fr: Fraction) -> str:
    """
    Вывод обычной дроби (смешанной, если improper): автосокращение.
    """
    fr = Fraction(fr.numerator, fr.denominator)  # сократится автоматически
    sign = ""
    if fr < 0:
        sign = "минус "
        fr = -fr
    whole = fr.numerator // fr.denominator
    rest = fr - whole
    if rest == 0:
        return sign + integer_to_words(whole)
    # слова знаменателя
    den = fr.denominator
    num = fr.numerator - whole*den
    # подберем форму для знаменателя (общая: N-ых)
    if den in DENOM_FORMS:
        den_word = DENOM_FORMS[den][0]  # возьмем мн.род «-ых»
    else:
        # универсальная форма «<целое в словах>-ых»
        den_word = integer_to_words(den) + "ых"
    # особые формы числительного 1/2
    num_word = integer_to_words(num)
    if whole == 0:
        return f"{sign}{num_word} {den_word}"
    else:
        return f"{sign}{integer_to_words(whole)} и {num_word} {den_word}"

def decimal_fraction_words(fr: Fraction, max_power: int, show_period_up_to: int=4) -> str:
    """
    Вывод десятичной дроби словами до max_power (3 — тысячные; 6 — миллионные).
    Также обнаруживает период до show_period_up_to знаков и печатает «… и ХХ в периоде».
    Правила:
      - округление до max_power знаков после запятой
      - если дробь конечная с меньшим числом знаков, выводим соответствующую форму
      - если периодическая, печатаем непериодическую часть (до max_power в округлённом виде)
        и период (до 4 знаков) как «и <цифры> в периоде»
    """
    # знак и абсолютное значение
    sign = ""
    if fr < 0:
        sign = "минус "
        fr = -fr

    # если это целое
    if fr.denominator == 1:
        return sign + integer_to_words(fr.numerator)

    # Обнаружение периода с помощью остатков
    # Приведем к несократимой дроби a/b, b>0
    a = fr.numerator
    b = fr.denominator
    # непериодическая часть (после удаления факторов 2 и 5 из знаменателя)
    b2 = b
    while b2 % 2 == 0:
        b2 //= 2
    while b2 % 5 == 0:
        b2 //= 5
    has_period = (b2 != 1)

    # Вычислим десятичные цифры до max_power (для основного вывода)
    # Округлим до max_power знаков
    rounded = round(a / b, max_power)
    int_part = int(rounded)
    frac_part = abs(rounded - int_part)
    scaled = int(round(frac_part * (10 ** max_power)))
    # уменьшим степень, если конечная дробь с меньшим количеством знаков (например 0.20)
    # найдём реальное минимальное количество знаков для конечной части
    t_power = max_power
    while t_power > 0 and scaled % 10 == 0:
        scaled //= 10
        t_power -= 1

    # слова для целой части
    int_words = integer_to_words(int_part)

    if not has_period:
        # чисто конечная десятичная
        if t_power == 0:
            return f"{sign}{int_words}"
        frac_words = digits_to_words(scaled, t_power, feminine=True)
        frac_unit = power_to_form(t_power)
        return f"{sign}{int_words} и {frac_words} {frac_unit}"

    # ПЕРИОДИЧЕСКАЯ: найдём период (до show_period_up_to)
    # Стандартный алгоритм длинного деления: запоминаем остатки
    period_str, nonperiod_str = detect_period(a, b, limit_period=show_period_up_to, limit_total=20)

    # Обрежем/округлим непериодическую часть до max_power знаков
    # nonperiod_str — строка цифр после запятой до начала периода
    nonperiod_trim = nonperiod_str[:max_power]  # без округления, т.к. задача просит период «вплоть до 4 знаков»
    # если пусто — считаем «ноль …»
    if nonperiod_trim == "":
        nonperiod_trim = "0"

    # слова
    # переводим nonperiod_trim в число и длину степени
    non_val = int(nonperiod_trim)
    non_power = len(nonperiod_trim)
    non_words = digits_to_words(non_val, non_power, feminine=True)
    non_unit = power_to_form(non_power)

    # период как цифры словами, без единиц
    period_digits_words = " ".join([digit_to_word(int(d), feminine=True) for d in period_str]) if period_str else ""

    # форматы:
    # «ноль и двадцать сотых и ноль два в периоде» — как в примере
    # NB: если целая часть >0 и непериодическая часть нулевая (например 2.00{02}): скажем «два и ноль … и ноль два в периоде»
    return f"{sign}{int_words} и {non_words} {non_unit} и {period_digits_words} в периоде"

def detect_period(a: int, b: int, limit_period: int=4, limit_total: int=50) -> Tuple[str, str]:
    """
    Возвращает (period, nonperiod) — строки цифр после запятой.
    Ограничиваем период до limit_period (по условию).
    """
    a = abs(a)
    b = abs(b)
    rem = a % b
    seen = {}
    digits = []
    pos = 0
    while rem != 0 and pos < limit_total:
        if rem in seen:
            start = seen[rem]
            nonperiod = "".join(digits[:start])
            period = "".join(digits[start:])
            if len(period) > limit_period:
                period = period[:limit_period]
            return (period, nonperiod)
        seen[rem] = pos
        rem *= 10
        digit = rem // b
        digits.append(str(digit))
        rem = rem % b
        pos += 1
    # конечная дробь
    return ("", "".join(digits))

def digit_to_word(d: int, feminine: bool=False) -> str:
    if feminine:
        return UNITS_WORDS_FEM[d]
    else:
        return UNITS_WORDS_MASC[d]

def digits_to_words(n: int, power: int, feminine: bool=False) -> str:
    """
    Преобразует число n (0..999999) в слова, не ставя ведущих «ноль» (кроме самого нуля).
    """
    if n == 0:
        return digit_to_word(0, feminine)
    parts = []
    if n >= 1000000:
        return str(n)  # не должен возникать
    # разбиваем на сотни/десятки/единицы до 6 разрядов
    # используем общую integer_to_words, но она «мужская».
    # Для единиц женский род нужен только для 1/2 в позициях, где это важно.
    # Здесь достаточно общей формы (без «тысяч» и т.д.), так как n — просто число в дробной части.
    # Скажем через двухзначные блоки:
    s = str(n)
    res_words = []
    k = int(s)
    if k < 100:
        res_words.append(int_to_words_lt100(k, fem=feminine))
    else:
        # упрощённо: сотни + <100>
        hundreds_words = {
            100:"сто", 200:"двести", 300:"триста", 400:"четыреста",
            500:"пятьсот", 600:"шестьсот", 700:"семьсот",
            800:"восемьсот", 900:"девятьсот",
        }
        h = (k // 100) * 100
        r = k % 100
        if h:
            res_words.append(hundreds_words[h])
        if r:
            res_words.append(int_to_words_lt100(r, fem=feminine))
    return " ".join(res_words)

def power_to_form(p: int) -> str:
    for powv, forms in DEC_FRAC_FORMS:
        if powv == p:
            # мн.род «…ных»
            return forms[1]
    # fallback
    return f"{10**p}-х"

###############################################################################
# ВЕРХНЕУРОВНЕВАЯ ФУНКЦИЯ ФОРМАТА РЕЗУЛЬТАТА ПО ПРАВИЛАМ ЗАДАЧ
###############################################################################

def format_result(nv: NumberValue, prefer_max_power: int=6) -> str:
    """
    Правила:
      - если пришло из тригонометрии/степеней/деления десятичных — выводим десятичную до thousandths (3) для базового
        но по условию расширения 1 — до millionths (6) + период до 4 знаков.
      - если рациональ, красивая смешанная дробь (и автосокращение), НО:
        при наличии десятичного контекста — можно вывести десятичную.
    Так как в задании требуется «сделать всё», используем:
      • Для чисто рациональных без функций — смешанная дробь (автосокращение).
      • Для деления/десятичных/функций — десятичный вывод до 6 знаков + период (если есть).
    """
    fr = nv.frac
    # Если это «простая» рациональ и не пришло из десятичной/деления/функций:
    if not nv.came_from_decimal and fr.denominator != 1:
        return fraction_to_mixed_words(fr)

    # иначе — десятичный вывод до миллионных + период
    return decimal_fraction_words(fr, max_power=6, show_period_up_to=4)

###############################################################################
# КОМБИНАТОРИКА: перестановки/размещения/сочетания
###############################################################################

def n_fact(n: int) -> int:
    if n < 0:
        raise ValueError("Факториал определен только для неотрицательных.")
    return math.factorial(n)

def placements(n: int, k: int) -> int:
    if not (0 <= k <= n):
        raise ValueError("Параметры размещений должны удовлетворять 0 <= k <= n.")
    return math.factorial(n) // math.factorial(n - k)

def combinations(n: int, k: int) -> int:
    if not (0 <= k <= n):
        raise ValueError("Параметры сочетаний должны удовлетворять 0 <= k <= n.")
    return math.comb(n, k)

def try_parse_combinatorics(words: List[str]) -> Optional[NumberValue]:
    """
    Поддержка:
      - «перестановок из n»
      - «размещений из n по k»
      - «сочетаний из n по k»
    """
    # Попытаемся найти конструкции целиком (вся строка)
    s = " ".join(words)
    # перестановки
    m = re.fullmatch(r"перестановок из (.+)", s)
    if m:
        n_val = parse_only_integer(m.group(1))
        return NumberValue(frac=Fraction(n_fact(n_val)))
    m = re.fullmatch(r"размещений из (.+) по (.+)", s)
    if m:
        n_val = parse_only_integer(m.group(1))
        k_val = parse_only_integer(m.group(2))
        return NumberValue(frac=Fraction(placements(n_val, k_val)))
    m = re.fullmatch(r"сочетаний из (.+) по (.+)", s)
    if m:
        n_val = parse_only_integer(m.group(1))
        k_val = parse_only_integer(m.group(2))
        return NumberValue(frac=Fraction(combinations(n_val, k_val)))
    return None

def parse_only_integer(fragment: str) -> int:
    ws = preprocess(fragment)
    num, j = parse_number(ws, 0)
    if num is None or j != len(ws) or num.frac.denominator != 1:
        raise ValueError("Ожидалось целое число в комбинаторной операции.")
    return int(num.frac)

###############################################################################
# ОСНОВНАЯ ФУНКЦИЯ calc
###############################################################################

def calc(text: str) -> str:
    """
    Главная функция текстового калькулятора.
    """
    try:
        words = preprocess(text)

        # сначала — чистая комбинаторика (если вся фраза ей соответствует)
        comb = try_parse_combinatorics(words)
        if comb is not None:
            return format_result(comb)

        tokens = lex(words)
        # синтаксическая диагностика простейшего вида:
        if len(tokens) == 0:
            raise ValueError("Пустое выражение.")
        # построим RPN
        rpn = to_rpn(tokens)
        # вычислим
        result = eval_rpn(rpn)
        # отформатируем результат
        return format_result(result, prefer_max_power=6)
    except ZeroDivisionError as e:
        return f"Ошибка: деление на ноль."
    except ValueError as e:
        return f"Ошибка: {str(e)}"

###############################################################################
# ПРИМЕРЫ И БЫСТРЫЕ ТЕСТЫ (можно удалить или оставить)
###############################################################################
if __name__ == "__main__":
    examples = [
        ("двадцать пять плюс тринадцать", "тридцать восемь"),
        ("пять плюс два умножить на три минус один", "десять"),
        ("скобка открывается пять плюс два скобка закрывается умножить на три минус один", "двадцать"),
        ("пять минус минус один", "шесть"),
        ("один и четыре пятых плюс шесть седьмых", "два и двадцать три тридцать пятых"),
        ("одна шестая умножить на две третьих", "одна девятая"),
        ("сорок один и тридцать одна сотая разделить на семнадцать", None),  # будет десятичная с округлением/периодом
        ("девятнадцать и восемьдесят две сотых разделить на девяносто девять", "ноль и двадцать сотых и ноль два в периоде"),
        ("два в степени четыре", "шестнадцать"),
        ("синус от пи разделить на четыре", None),
        ("размещений из трех по два", "шесть"),
        ("перестановок из пять", "сто двадцать"),
        ("остаток от деления девять на четыре", "один"),
    ]
    for q, exp in examples:
        print(q, "->", calc(q))

    n = input()
    while n != '':
        print(calc(n))
        n = input()



























#ГОЛ