def get_all_elements(p, n):
    "Генепация всех p^n элементов поля"
    elements = []
    for i in range(p**n):
        poly = []
        temp = i
        for _ in range(n):
            poly.append(temp % p)
            temp //= p
        elements.append(poly[::-1])
    return elements

def poly_add(poly1, poly2, p):
    "Сложение по модулю p"
    return [(a + b) % p for a, b in zip(poly1, poly2)]

def poly_sub(poly1, poly2, p):
    "Вычитание по модулю p"
    return [(a - b) % p for a, b in zip(poly1, poly2)]

def poly_mul(poly1, poly2, p, mod_poly):
    "Умножение по модулю p и неприводимого многочлена mod_poly"
    n = len(poly1)
    res = [0] * (2 * n - 1)
    for i in range(n):
        for j in range(n):
            res[i + j] = (res[i + j] + poly1[i] * poly2[j]) % p
    
    while len(res) >= len(mod_poly):
        if res[0] == 0:
            res.pop(0)
            continue
        factor = res[0]
        for i in range(len(mod_poly)):
            res[i] = (res[i] - factor * mod_poly[i]) % p
        res.pop(0)
    
    return [0] * (n - len(res)) + res

def is_irreducible(poly, p):
    "Проверка на неприводимость (поиск корней)"
    deg = len(poly) - 1
    for x in range(p):
        val = 0
        for i, c in enumerate(poly):
            val = (val + c * (x**(deg - i))) % p
        if val == 0: return False
    return True

def find_irreducible(p, n):
    "Поиск подходящего многочлена степени n"
    for i in range(p**n, p**(n+1)):
        poly = []
        temp = i
        for _ in range(n + 1):
            poly.append(temp % p)
            temp //= p
        poly = poly[::-1]
        if is_irreducible(poly, p): return poly
    return None

def find_inverse(alpha, p, n, mod_poly):
    "Поиск обратного элемента alpha^-1"
    one = [0] * (n - 1) + [1]
    for cand in get_all_elements(p, n):
        if any(cand) and poly_mul(alpha, cand, p, mod_poly) == one:
            return cand
    return None

def find_generators(p, n, mod_poly):
    "Поиск образующих мультипликативной группы"
    all_el = get_all_elements(p, n)
    order = p**n - 1
    one = [0] * (n - 1) + [1]
    gens = []
    for g in all_el:
        if not any(g) or g == one: continue
        curr, count = g, 1
        while count <= order:
            if curr == one: break
            curr = poly_mul(curr, g, p, mod_poly)
            count += 1
        if count == order: gens.append(g)
    return gens

def get_int_input(prompt):
    "Проверка на ввод целого числа"
    while True:
        try:
            return int(input(prompt))
        except ValueError:
            print("Ошибка: введите целое число.")

def get_poly_input(prompt, n, p):
    "Проверка ввода многочлена на заданную длину"
    while True:
        try:
            line = input(prompt).split()
            if len(line) != n:
                print(f"Ошибка: нужно ввести ровно {n} чисел через пробел.")
                continue
            return [int(x) % p for x in line]
        except ValueError:
            print("Ошибка: вводите только целые числа через пробел.")

def main():
    print("Практическая работа 3: Поля Галуа и аффинный шифр")
    p = get_int_input("Введите простое число p: ")
    n = get_int_input("Введите степень n: ")
    
    mod_poly = find_irreducible(p, n)
    if not mod_poly:
        print("Не удалось найти неприводимый многочлен для таких p и n")
        return
    
    print(f"\nПоле построено. Неприводимый многочлен: {mod_poly}")
    elements = get_all_elements(p, n)
    print(f"Всего элементов в поле: {len(elements)}")
    
    gens = find_generators(p, n, mod_poly)
    if gens:
        print(f"Найдено образующих: {len(gens)}. Выбран первый: {gens[0]}")
    
    print("\nНастройка аффинного шифра")
    while True:
        alpha = get_poly_input(f"Введите ключ alpha (не нулевой, {n} коэфф.): ", n, p)
        if any(alpha): break
        print("Ошибка: alpha не может быть нулевым элементом!")
    
    beta = get_poly_input(f"Введите ключ beta ({n} коэфф.): ", n, p)
    
    text = input("\nВведите текст для зашифрования (желательно на английском, т.к. поле 2^8 не достаточно для кириллицы): ")
    
    # Шифрование
    mod_value = p **n

    cipher = []
    for char in text:
        # Используем встроенный оператор ** через сохраненную переменную
        idx = ord(char) % mod_value
        x = elements[idx]

        # Основные вычисления
        ax = poly_mul(alpha, x, p, mod_poly)
        y = poly_add(ax, beta, p)

        cipher.append(tuple(y))
    
    print(f"Зашифрованные данные (координаты): {cipher}")
    
    # Расшифрование
    inv_alpha = find_inverse(alpha, p, n, mod_poly)
    decrypted_text = ""
    for y in cipher:
        y_minus_beta = poly_sub(list(y), beta, p)
        x = poly_mul(inv_alpha, y_minus_beta, p, mod_poly)
        idx_back = elements.index(list(x))
        decrypted_text += chr(idx_back)
        
    print(f"Расшифрованный текст: {decrypted_text}")
    
    if text == decrypted_text:
        print("\nТЕСТ ПРОЙДЕН: Текст успешно восстановлен!")
    else:
        print("\nПРЕДУПРЕЖДЕНИЕ: Текст не совпал. Это ожидаемо, если p^n < кодов символов.")

if __name__ == "__main__":
    main()